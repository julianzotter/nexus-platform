#!/usr/bin/env python3
"""Lint work orders for a binary, executable `done:` definition (concept 0272 #2, RUN-3).

A work order (WO) passes when its YAML frontmatter has `done:` as a non-empty list and every
entry is a mapping with a non-empty `check` (observable criterion) and `command` (how to verify).

Report-only by default (_AGBS §7: validators report, they do not block); `--strict` exits 1 on
any FAIL. `--changed-since REF` limits the run to WO files added or modified since a git ref.

Usage:
  python tools/wo_done_lint.py                      # scan work-orders/ and WORK/
  python tools/wo_done_lint.py --json out.json      # also write the JSON report
  python tools/wo_done_lint.py --strict FILE...     # gate given files
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIRS = ("work-orders", "WORK")
WO_NAME = re.compile(r"(^|[_\-])(WO|WORKORDER|WORK-ORDER)([_\-.]|$)", re.IGNORECASE)


def is_work_order(path: Path, meta: dict[str, Any] | None) -> bool:
    """A file is a WO by file name token or by a frontmatter name starting with 'WO-'."""
    if WO_NAME.search(path.name):
        return True
    name = str((meta or {}).get("name") or "")
    return name.upper().startswith("WO-")


def read_frontmatter(text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Return (mapping, error). Frontmatter = leading '---' block; error text when unparsable."""
    lines = text.lstrip("﻿").replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        return None, "NO_FRONTMATTER"
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None, "NO_FRONTMATTER"
    try:
        meta = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as exc:
        return None, "YAML_ERROR: " + str(exc).splitlines()[0]
    if not isinstance(meta, dict):
        return None, "NO_FRONTMATTER"
    return meta, None


def check_done(meta: dict[str, Any]) -> list[str]:
    """Return the list of problems with meta['done']; empty list = PASS."""
    if "done" not in meta:
        return ["NO_DONE"]
    done = meta["done"]
    if not isinstance(done, list) or not done:
        return ["DONE_EMPTY_OR_NOT_LIST"]
    problems: list[str] = []
    for index, item in enumerate(done, start=1):
        if not isinstance(item, dict):
            problems.append(f"DONE_ITEM_{index}_NOT_MAPPING")
            continue
        for key in ("check", "command"):
            value = item.get(key)
            if not isinstance(value, str) or not value.strip():
                problems.append(f"DONE_ITEM_{index}_MISSING_{key.upper()}")
    return problems


def lint_file(path: Path) -> dict[str, Any] | None:
    """Lint one Markdown file; None when the file is not a work order."""
    text = path.read_text(encoding="utf-8", errors="replace")
    meta, error = read_frontmatter(text)
    if not is_work_order(path, meta):
        return None
    problems = [error] if error else check_done(meta or {})
    try:
        shown = path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        shown = path.as_posix()
    return {"path": shown, "status": "FAIL" if problems else "PASS", "problems": problems}


def discover(dirs: tuple[str, ...] = DEFAULT_DIRS) -> list[Path]:
    """All Markdown files below the given repository directories, sorted for determinism."""
    found: list[Path] = []
    for name in dirs:
        base = ROOT / name
        if base.is_dir():
            # WORK/REPORTS holds status reports about WOs, not WOs (report naming rule, AGENTS.md §4).
            found.extend(p for p in base.rglob("*.md") if p.is_file() and "REPORTS" not in p.relative_to(base).parts)
    return sorted(found)


def changed_since(ref: str) -> list[Path]:
    """Markdown files added or modified since `ref` (git diff ref...HEAD)."""
    out = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=AM", f"{ref}...HEAD", "--", "*.md"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    return sorted(ROOT / line for line in out.splitlines() if line.strip() and (ROOT / line).is_file())


def build_report(paths: list[Path]) -> dict[str, Any]:
    """Lint all paths, keep only work orders, count PASS/FAIL."""
    results = [r for r in (lint_file(p) for p in paths) if r is not None]
    passed = sum(1 for r in results if r["status"] == "PASS")
    return {"tool": "wo_done_lint", "version": "1.0.0", "work_orders": len(results),
            "pass": passed, "fail": len(results) - passed, "results": results}


def to_markdown(report: dict[str, Any]) -> str:
    """Compact Markdown summary for logs and the CI step summary."""
    lines = [f"## WO `done:` lint · {report['work_orders']} WO · PASS {report['pass']} · FAIL {report['fail']}",
             "", "| Status | File | Problems |", "|---|---|---|"]
    for r in report["results"]:
        lines.append(f"| {r['status']} | `{r['path']}` | {', '.join(r['problems']) or '–'} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="*", type=Path, help="files to lint (default: scan work-orders/ and WORK/)")
    parser.add_argument("--changed-since", metavar="REF", help="only WO files added/modified since git REF")
    parser.add_argument("--json", type=Path, help="write the JSON report to this path")
    parser.add_argument("--strict", action="store_true", help="exit 1 when any WO fails")
    args = parser.parse_args(argv)
    if args.files:
        paths = sorted(p.resolve() for p in args.files)
    elif args.changed_since:
        paths = changed_since(args.changed_since)
    else:
        paths = discover()
    report = build_report(paths)
    if args.json:
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    sys.stdout.write(to_markdown(report))
    return 1 if args.strict and report["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
