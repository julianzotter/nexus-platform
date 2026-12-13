import json
from pathlib import Path
from typing import Any, Dict, List, Tuple
from .ssot_db import NexusSSOTDatabase, sha256_text

def load_jsonl_entries(jsonl_path: Path) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    if not jsonl_path.exists():
        return entries
    for idx, line in enumerate(jsonl_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        obj["_line_no"] = idx
        obj["_line_sha256"] = sha256_text(line)
        entries.append(obj)
    return entries

def extract_id_and_hash(entry: Dict[str, Any]) -> Tuple[str, str, str]:
    art_id = str(
        entry.get("artifact_id")
        or entry.get("id")
        or entry.get("doc_id")
        or f"LINE-{entry.get('_line_no', 0):06d}"
    )
    name = str(
        entry.get("canonical_name")
        or entry.get("name")
        or entry.get("title")
        or entry.get("path")
        or art_id
    )
    digest = str(entry.get("sha256_raw") or entry.get("sha256") or entry.get("_line_sha256"))
    return art_id, name, digest

def reconcile_registries(
    db: NexusSSOTDatabase,
    primary_jsonl: Path,
    secondary_jsonl: Path | None = None,
    event_source: str = "file-registry.jsonl",
) -> Dict[str, Any]:
    primary_entries = load_jsonl_entries(primary_jsonl)
    secondary_entries = load_jsonl_entries(secondary_jsonl) if secondary_jsonl else []

    by_id: Dict[str, Tuple[str, Dict[str, Any]]] = {}
    conflicts: List[Dict[str, Any]] = []
    linked = 0

    for src_label, items in ((event_source, primary_entries), ("FILE-REGISTRYX.JSONL", secondary_entries)):
        for item in items:
            art_id, name, digest = extract_id_and_hash(item)
            drive_id = item.get("drive_file_id") or item.get("file_id")
            local_path = item.get("local_path") or item.get("path")
            status = "SHADOW_CANDIDATE"

            if art_id in by_id:
                prev_src, prev_item = by_id[art_id]
                _, _, prev_digest = extract_id_and_hash(prev_item)
                if prev_digest != digest:
                    status = "CONFLICT_MANUAL_ID01"
                    conflicts.append({
                        "artifact_id": art_id,
                        "first_source": prev_src,
                        "second_source": src_label,
                        "first_sha256": prev_digest,
                        "second_sha256": digest,
                    })
                else:
                    status = "VERIFIED_MATCH"
            else:
                by_id[art_id] = (src_label, item)

            db.upsert_artifact({
                "artifact_id": art_id,
                "canonical_name": name,
                "artifact_type": item.get("artifact_type", "registry_item"),
                "version_label": item.get("version_label") or item.get("version"),
                "source_system": src_label,
                "local_path": local_path,
                "drive_file_id": drive_id,
                "drive_path": item.get("drive_path"),
                "github_path": item.get("github_path"),
                "size_bytes": item.get("size_bytes") or item.get("size"),
                "mtime_utc": item.get("mtime_utc") or item.get("modified"),
                "sha256_raw": item.get("sha256_raw") or item.get("sha256"),
                "registry_status": status,
            })

            db.conn.execute(
                """
                INSERT INTO registry_events (event_id, artifact_id, event_source, event_type, payload_sha256, observed_at_utc, raw_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(item.get("event_id") or f"{src_label}:{item.get('_line_no')}"),
                    art_id,
                    src_label,
                    str(item.get("event_type") or "REGISTRY_INGEST"),
                    digest,
                    str(item.get("observed_at_utc") or "2026-12-13T00:00:00Z"),
                    json.dumps(item, ensure_ascii=False),
                ),
            )

    # Vernetzung ueber sha256_raw und drive_file_id (nicht Namensgleichheit allein)
    rows = db.conn.execute("SELECT artifact_id, sha256_raw, drive_file_id FROM artifacts").fetchall()
    by_sha: Dict[str, List[str]] = {}
    by_drive: Dict[str, List[str]] = {}
    for r in rows:
        if r["sha256_raw"]:
            by_sha.setdefault(r["sha256_raw"], []).append(r["artifact_id"])
        if r["drive_file_id"]:
            by_drive.setdefault(r["drive_file_id"], []).append(r["artifact_id"])

    for grp in list(by_sha.values()) + list(by_drive.values()):
        if len(grp) > 1:
            base_id = grp[0]
            for other_id in grp[1:]:
                db.link_knowledge(base_id, other_id, "MIRRORS", "ID_OR_SHA256_MATCH", "Linked by sha256_raw or drive_file_id")
                linked += 1

    db.conn.commit()
    return {
        "primary_count": len(primary_entries),
        "secondary_count": len(secondary_entries),
        "unique_artifact_ids": len(by_id),
        "conflicts_count": len(conflicts),
        "conflicts": conflicts,
        "knowledge_links_created": linked,
    }
