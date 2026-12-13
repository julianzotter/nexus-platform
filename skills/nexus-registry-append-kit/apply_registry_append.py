#!/usr/bin/env python3
"""Generic NEXUS registry-append kit (ID06, generalised from kit 0282, 2026-12-13).

Usage:
  python apply_registry_append.py <file-registry.jsonl> <candidates.jsonl> --kit <TAG>            # dry-run (default)
  python apply_registry_append.py <file-registry.jsonl> <candidates.jsonl> --kit <TAG> --apply    # snapshot + append

Rules: append-only, idempotent by (artifact_id, content_sha256), refuses '@PENDING' ids,
every existing line must parse as JSON (else exit 12), snapshot before any write,
byte-prefix readback after write (else restore snapshot, exit 13). Exit 0 = ok.
--apply holds an exclusive local lock folder (atomic mkdir reglock_<hash>, %LOCALAPPDATA%\\NEXUS\\Locks or NEXUS_LOCK_DIR)
from reading the registry until the readback; waits up to --lock-timeout (30 s), then exit 14
REGISTRY_LOCKED. A lock older than 5 min whose PID is gone on this host is moved to *.stale_<UTC>.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import shutil
import socket
import time
import uuid
import sys
from datetime import datetime, timezone
from pathlib import Path

REQUIRED = ("artifact_id", "content_sha256", "name", "owner")
ACQUIRE_TIMEOUT_S = 30.0   # poll with backoff, then exit 14
STALE_AFTER_S = 300.0      # stale only if older than this AND the holder PID is gone on this host


def lock_dir() -> Path:
    """Local lock folder (not the Drive mount): NEXUS_LOCK_DIR or %LOCALAPPDATA%\\NEXUS\\Locks."""
    base = os.environ.get("NEXUS_LOCK_DIR") or os.path.join(
        os.environ.get("LOCALAPPDATA") or os.path.expanduser("~/.local/state"), "NEXUS", "Locks")
    return Path(base)


def lock_path(reg: Path) -> Path:
    """Lock folder `reglock_<16 hex>`; key = SHA-256 of the lower-cased full path (same as the .ps1)."""
    key = hashlib.sha256(os.path.abspath(reg).lower().encode("utf-8")).hexdigest()[:16]
    return lock_dir() / f"reglock_{key}"


def pid_alive(pid: int) -> bool:
    """True if the PID runs on this host. Never sends a signal on Windows."""
    if os.name == "nt":
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
        if not handle:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(handle)
        return code.value == 259  # STILL_ACTIVE
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def read_holder(path: Path) -> dict:
    try:
        return json.loads((path / "lock.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"unreadable": True}


def lock_age(path: Path, holder: dict) -> float:
    try:
        acquired = datetime.strptime(holder["acquired_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        return time.time() - acquired.timestamp()
    except (KeyError, TypeError, ValueError):
        return time.time() - path.stat().st_mtime


def quarantine_if_stale(path: Path) -> str | None:
    """Move (never delete) a stale lock to stale_<UTC>_<rand>; stale = older than 5 min AND PID gone."""
    holder = read_holder(path)
    try:
        age = lock_age(path, holder)
    except FileNotFoundError:
        return None
    pid = holder.get("pid")
    dead = holder.get("unreadable") or (isinstance(pid, int) and holder.get("host") in
                                        (socket.gethostname(), os.environ.get("COMPUTERNAME")) and not pid_alive(pid))
    if age <= STALE_AFTER_S or not dead:
        return None
    target = path.with_name(f"stale_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}_{uuid.uuid4().hex[:6]}")
    try:
        os.rename(path, target)  # atomic; a concurrent taker makes this fail harmlessly
    except OSError:
        return None
    print(json.dumps({"warning": "STALE_LOCK_QUARANTINED", "moved_to": target.name, "holder": holder}),
          file=sys.stderr)
    return target.name


def acquire_lock(reg: Path, kit: str, timeout: float = ACQUIRE_TIMEOUT_S) -> tuple[Path, str]:
    """Atomic mkdir lock with backoff; SystemExit(14) REGISTRY_LOCKED after timeout."""
    path, token = lock_path(reg), uuid.uuid4().hex
    path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + timeout
    while True:
        try:
            os.mkdir(path)
            break
        except FileExistsError:
            if quarantine_if_stale(path):
                continue
            if time.monotonic() >= deadline:
                holder = {k: v for k, v in read_holder(path).items() if k != "token"}
                print(json.dumps({"error": "REGISTRY_LOCKED", "lock": str(path), "holder": holder},
                                 ensure_ascii=False), file=sys.stderr)
                raise SystemExit(14) from None
            time.sleep(0.15 + random.random() * 0.1)
    info = {"pid": os.getpid(), "host": os.environ.get("COMPUTERNAME") or socket.gethostname(),
            "agent_id": "ID06", "run_id": f"kit_{kit}", "target": os.path.abspath(reg), "token": token,
            "acquired_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    (path / "lock.json").write_text(json.dumps(info), encoding="utf-8")
    return path, token


def release_lock(path: Path, token: str) -> None:
    """Remove the lock only if it still carries our token."""
    if read_holder(path).get("token") == token:
        (path / "lock.json").unlink()
        path.rmdir()
    else:
        print(f"LOCK_RELEASE_SKIPPED: {path}", file=sys.stderr)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_keys(reg: Path) -> set[tuple[str, str]]:
    """All (artifact_id, content_sha256) pairs; SystemExit(12) on a non-JSON line."""
    keys: set[tuple[str, str]] = set()
    for n, line in enumerate(reg.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            print(f"REGISTRY_LINE_NOT_JSON line {n}: {exc}", file=sys.stderr)
            raise SystemExit(12) from None
        keys.add((row.get("artifact_id"), row.get("content_sha256")))
    return keys


def plan(reg: Path, cand: Path) -> list[tuple[str, dict]]:
    """Classify each candidate as NEW, PRESENT or REJECTED (missing field / @PENDING)."""
    have, out = load_keys(reg), []
    for line in cand.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if any(not row.get(k) for k in REQUIRED) or "@PENDING" in row["artifact_id"]:
            out.append(("REJECTED", row))
        elif (row["artifact_id"], row["content_sha256"]) in have:
            out.append(("PRESENT", row))
        else:
            out.append(("NEW", row))
            have.add((row["artifact_id"], row["content_sha256"]))
    return out


def apply(reg: Path, rows: list[dict], kit: str) -> dict:
    """Snapshot, append, verify prefix bytes; restore snapshot on mismatch."""
    before, size = sha(reg), reg.stat().st_size
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    snap = reg.with_name(f"{reg.stem}.snapshot-before-ID06-APPEND-{kit}-{stamp}.jsonl")
    shutil.copy2(reg, snap)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with reg.open("a", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            row.update(registration_status="REGISTERED", registered_at=now)
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    if hashlib.sha256(reg.read_bytes()[:size]).hexdigest() != before or sha(snap) != before:
        shutil.copy2(snap, reg)
        print("READBACK_PREFIX_MISMATCH: snapshot restored", file=sys.stderr)
        raise SystemExit(13)
    return {"snapshot": snap.name, "sha_before": before, "sha_after": sha(reg), "appended": len(rows)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("registry", type=Path)
    ap.add_argument("candidates", type=Path)
    ap.add_argument("--kit", required=True, help="kit tag, e.g. 0282 or 1215")
    ap.add_argument("--apply", action="store_true", help="write (default: dry-run only)")
    ap.add_argument("--lock-timeout", type=float, default=ACQUIRE_TIMEOUT_S, help="seconds to wait for the lock")
    a = ap.parse_args(argv)
    held = acquire_lock(a.registry, a.kit, a.lock_timeout) if a.apply else None
    try:
        report = run(a)
        report["lock"] = str(held[0]) if held else None
    finally:
        if held:
            release_lock(*held)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


def run(a: argparse.Namespace) -> dict:
    """Plan, optionally apply; caller holds the lock for --apply."""
    result = plan(a.registry, a.candidates)
    lines = sum(1 for x in a.registry.read_text(encoding="utf-8").splitlines() if x.strip())
    report = {"kit": a.kit, "mode": "APPLY" if a.apply else "DRY_RUN", "lines_before": lines,
              "counts": {s: sum(1 for t, _ in result if t == s) for s in ("NEW", "PRESENT", "REJECTED")},
              "items": [{"status": t, "artifact_id": r.get("artifact_id"), "name": r.get("name")} for t, r in result]}
    new = [r for t, r in result if t == "NEW"]
    if a.apply and new:
        report.update(apply(a.registry, new, a.kit))
    report["lines_after"] = sum(1 for x in a.registry.read_text(encoding="utf-8").splitlines() if x.strip())
    return report


if __name__ == "__main__":
    sys.exit(main())
