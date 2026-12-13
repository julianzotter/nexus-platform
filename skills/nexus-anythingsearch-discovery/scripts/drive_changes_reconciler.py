"""Google Drive Changes API poller with append-only tombstone ledger.

Safety:
- Does not delete local files or mutate Drive.
- `removed=true` means removed from this user's change feed/scope, not necessarily
  permanently deleted. A follow-up files.get may be unavailable.
- `trashed=true` is a reversible trash state.
- Every change is recorded before advancing the durable page-token checkpoint.
- Replays are idempotent by change_id + file_id.
Python 3.10+; googleapiclient is optional until live mode is invoked.
"""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, os, tempfile
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Optional

FIELDS = "nextPageToken,newStartPageToken,changes(fileId,removed,time,file(id,name,mimeType,modifiedTime,md5Checksum,size,parents,trashed,webViewLink))"

def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()

def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name+".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try: os.unlink(tmp_name)
        except OSError: pass
        raise

def append_jsonl_once(path: Path, record: dict, seen: set[str]) -> bool:
    key = f"{record.get('change_id','')}:{record.get('file_id','')}"
    if key in seen:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, sort_keys=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")
        f.flush(); os.fsync(f.fileno())
    seen.add(key)
    return True

def load_seen(path: Path) -> set[str]:
    seen=set()
    if not path.exists(): return seen
    with path.open("r",encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            try:
                r=json.loads(line)
                seen.add(f"{r.get('change_id','')}:{r.get('file_id','')}")
            except json.JSONDecodeError:
                raise RuntimeError(f"Corrupt append-only ledger line in {path}")
    return seen

def classify_change(change: dict) -> str:
    f=change.get("file") or {}
    if f.get("trashed") is True: return "TRASHED"
    if change.get("removed") is True: return "REMOVED_FROM_SCOPE"
    if not f: return "METADATA_UNAVAILABLE"
    return "UPSERT_CANDIDATE"

def normalize_change(change: dict) -> dict:
    f=change.get("file") or {}
    file_id = str(change.get("fileId") or f.get("id") or "")
    # Drive v3 Change does not expose a stable changeId field in the standard
    # changes.list resource. Build a deterministic event identity from its
    # observable fields so replay of the same page remains idempotent.
    identity = {
        "file_id": file_id,
        "time": change.get("time"),
        "removed": bool(change.get("removed",False)),
        "file_modified_time": f.get("modifiedTime"),
        "md5_checksum": f.get("md5Checksum"),
        "trashed": f.get("trashed"),
        "mime_type": f.get("mimeType"),
    }
    event_id = hashlib.sha256(json.dumps(identity,sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()
    return {
        "observed_at": utc_now(),
        "change_id": event_id,
        "file_id": file_id,
        "change_time": change.get("time"),
        "status": classify_change(change),
        "removed": bool(change.get("removed",False)),
        "file": f,
        "action_required": (
            "REVIEW_SCOPE_OR_DELETION; DO_NOT_DELETE_LOCAL_COPY"
            if change.get("removed") else
            "REVIEW_TRASH_STATE; DO_NOT_DELETE_LOCAL_COPY"
            if f.get("trashed") else
            "FETCH_METADATA_AND_RECONCILE"
        )
    }

def poll_changes(
    list_changes: Callable[[str], dict],
    get_start_token: Callable[[], str],
    state_path: Path,
    ledger_path: Path,
) -> dict:
    """Poll all available pages. list_changes(page_token) returns a Drive API page."""
    state = json.loads(state_path.read_text("utf-8")) if state_path.exists() else {}
    token = state.get("page_token")
    if not token:
        token = str(get_start_token())
        if not token: raise RuntimeError("Drive API returned empty start page token")
        atomic_json(state_path, {"page_token":token,"initialized_at":utc_now(),"schema":"nexus.drive_changes.v1"})
        return {"status":"INITIALIZED","changes_written":0,"page_token":token}

    seen=load_seen(ledger_path)
    written=0; pages=0; final_token=None
    while True:
        page=list_changes(token)
        pages += 1
        for change in page.get("changes",[]):
            rec=normalize_change(change)
            if not rec["change_id"] or not rec["file_id"]:
                raise RuntimeError("Drive change missing changeId/fileId; refusing checkpoint advance")
            if append_jsonl_once(ledger_path,rec,seen): written += 1
        next_token=page.get("nextPageToken")
        if next_token:
            token=str(next_token)
            continue
        final_token=page.get("newStartPageToken")
        if not final_token:
            # API can return nextPageToken while paging, then newStartPageToken at end.
            raise RuntimeError("Final Drive changes page omitted newStartPageToken; checkpoint unchanged")
        break
    atomic_json(state_path, {
        "page_token":str(final_token),
        "updated_at":utc_now(),
        "schema":"nexus.drive_changes.v1",
        "last_poll":{"pages":pages,"changes_written":written}
    })
    return {"status":"POLL_COMPLETE","pages":pages,"changes_written":written,"page_token":str(final_token)}

def build_service():
    try:
        from googleapiclient.discovery import build
        import google.auth
    except ImportError as exc:
        raise RuntimeError("Install google-api-python-client and google-auth for live polling") from exc
    credentials, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/drive.metadata.readonly"])
    return build("drive","v3",credentials=credentials,cache_discovery=False)

def main() -> int:
    p=argparse.ArgumentParser()
    p.add_argument("--state",type=Path,default=Path.home()/ "AppData/Local/NEXUS/Discovery/drive_changes_state.json")
    p.add_argument("--ledger",type=Path,default=Path.home()/ "AppData/Local/NEXUS/Discovery/drive_changes.jsonl")
    p.add_argument("--initialize",action="store_true",help="Create initial page token only")
    a=p.parse_args()
    svc=build_service()
    def start():
        return svc.changes().getStartPageToken(supportsAllDrives=True).execute()["startPageToken"]
    if a.initialize:
        token=start()
        atomic_json(a.state,{"page_token":token,"initialized_at":utc_now(),"schema":"nexus.drive_changes.v1"})
        print(json.dumps({"status":"INITIALIZED","page_token":token}))
        return 0
    def list_page(token):
        return svc.changes().list(
            pageToken=token, pageSize=1000, spaces="drive",
            includeItemsFromAllDrives=True, supportsAllDrives=True,
            fields=FIELDS
        ).execute()
    print(json.dumps(poll_changes(list_page,start,a.state,a.ledger),indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
