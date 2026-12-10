"""Validate source-check JSONL rows against the nexus-source-check hard gates.

Usage: python tools/source_check_validate.py knowledge/source-checks/<file>.jsonl
Exit 0 = all rows valid, 1 = findings (printed as JSON lines, always UTF-8 - also on a cp1252 console).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED = ("fact_id", "claim", "status", "atoms", "checked_by", "checked_at")
STATUSES = {"VER", "KORR", "CHK", "BLK"}
RE_LEVEL = re.compile(r"P([1-5])")
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def best_level(atoms: list[dict[str, Any]]) -> int:
    """Lowest P-level (= strongest source) among atoms with url + retrieved date; 9 if none."""
    levels = [int(m.group(1)) for a in atoms
              if a.get("url") and RE_DATE.match(str(a.get("retrieved", "")))
              and (m := RE_LEVEL.search(str(a.get("source_level", ""))))]
    return min(levels, default=9)


def check_row(row: dict[str, Any]) -> list[str]:
    errs = [f"missing:{k}" for k in REQUIRED if k not in row]
    if errs:
        return errs
    st, lvl = row["status"], best_level(row["atoms"])
    if st not in STATUSES:
        errs.append(f"bad_status:{st}")
    if st == "VER" and lvl > 2:
        errs.append(f"VER_needs_P1_P2:best=P{lvl}")
    if st == "KORR" and lvl > 3:
        errs.append(f"KORR_needs_P1_P3:best=P{lvl} -> CHK")
    if st == "KORR" and not row.get("corrected_claim"):
        errs.append("KORR_without_corrected_claim")
    for a in row["atoms"]:
        if len(str(a.get("quote", "")).split()) >= 25:
            errs.append(f"quote_too_long:{a.get('atom')}")
    return errs


def _utf8_stdio() -> None:
    """Non-ASCII fact ids/claims must not crash on cp1252 (crash = exit 1 = indistinguishable from findings)."""
    for stream in (sys.stdout, sys.stderr):
        if (reconf := getattr(stream, "reconfigure", None)) is not None:
            reconf(encoding="utf-8", errors="strict")


def main(argv: list[str]) -> int:
    _utf8_stdio()
    bad = 0
    for i, line in enumerate(Path(argv[1]).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        errs = check_row(row)
        if errs:
            bad += 1
            print(json.dumps({"line": i, "fact_id": row.get("fact_id"), "errors": errs}, ensure_ascii=False))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
