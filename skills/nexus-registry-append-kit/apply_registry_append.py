#!/usr/bin/env python3
"""Generic NEXUS registry-append kit (ID06, generalised from kit 0282, 2026-12-13).

Usage:
  python apply_registry_append.py <file-registry.jsonl> <candidates.jsonl> --kit <TAG>            # dry-run (default)
  python apply_registry_append.py <file-registry.jsonl> <candidates.jsonl> --kit <TAG> --apply    # snapshot + append

Rules: append-only, idempotent by (artifact_id, content_sha256), refuses '@PENDING' ids,
every existing line must parse as JSON (else exit 12), snapshot before any write,
byte-prefix readback after write (else restore snapshot, exit 13). Exit 0 = ok.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

REQUIRED = ("artifact_id", "content_sha256", "name", "owner")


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
    a = ap.parse_args(argv)
    result = plan(a.registry, a.candidates)
    lines = sum(1 for x in a.registry.read_text(encoding="utf-8").splitlines() if x.strip())
    report = {"kit": a.kit, "mode": "APPLY" if a.apply else "DRY_RUN", "lines_before": lines,
              "counts": {s: sum(1 for t, _ in result if t == s) for s in ("NEW", "PRESENT", "REJECTED")},
              "items": [{"status": t, "artifact_id": r.get("artifact_id"), "name": r.get("name")} for t, r in result]}
    new = [r for t, r in result if t == "NEW"]
    if a.apply and new:
        report.update(apply(a.registry, new, a.kit))
    report["lines_after"] = sum(1 for x in a.registry.read_text(encoding="utf-8").splitlines() if x.strip())
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
