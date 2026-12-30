#!/usr/bin/env python3
"""NEXUS report ID ledger: registry/report-ledger.jsonl (single source for artifact numbers ###).

Rule (_AGBS.md, AGENTS.md item 4): YY_MM_DD_HHMM_ID##_THEMA_###; the number comes only from
this ledger, never from file names. Numbers are global, 4 digits, unique, never reused.

Usage:
  python tools/report_ledger.py check               # CI: schema, uniqueness, paths, unregistered numbers
  python tools/report_ledger.py check --names F     # also check file names listed in F (one per line,
                                                    #   e.g. a WORK folder listing) for numbers outside the ledger
  python tools/report_ledger.py next                # print next free number (read-only)
  python tools/report_ledger.py allocate --id ID06 --thema STATUSREPORT_X --path <repo path> [--by ID01] [--offline]
      fetches all branch and PR heads first (R3: numbers on open PRs are seen), then appends one
      ALLOCATED entry and prints the number; the caller then names the file with it. Without network
      the call fails closed; --offline allocates anyway and records that in the entry's source.
      Residual risk: a parallel allocation not yet pushed stays invisible, so push the ledger line
      right after allocating.
  python tools/report_ledger.py retire --nr 0283 --id ID06 --thema X --path <name outside repo> --why TEXT [--by ID06]
      appends one RETIRED entry that blocks a number already used outside the ledger (never reused).

Entries with status IMPORTED record numbers found in file names before the ledger existed
(2026-11-27, ID01 decision in the control-panel thread); they reserve the number, they do not
assign one.
"""
from __future__ import annotations

import contextlib
import fcntl
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "registry" / "report-ledger.jsonl"
MATRIX = ROOT / "registry" / "roles" / "role_capability_matrix.json"
KEYS = ["nr", "id", "thema", "path", "status", "registered_at", "registered_by", "source"]
STATUSES = {"IMPORTED", "ALLOCATED", "RETIRED"}
NUMBERED = re.compile(r"^\d\d_\d\d_\d\d_\d{4}_(ID\d\d)_(.+)_(\d{4})$")


def load(path: Path = LEDGER) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def role_ids(*, assignable: bool = False) -> set[str]:
    """Retain historical IDs for prior records. New entries require current roles."""
    rows = json.loads(MATRIX.read_text(encoding="utf-8"))["roles"]
    return {r["id"] for r in rows if not assignable or r["status"] in {"ACTIVE", "OPTIONAL"}}


@contextlib.contextmanager
def ledger_lock(path: Path = LEDGER):
    """Exclusive lock around read-next-append; a second writer in the same tree waits.

    2026-12-11 finding: two sessions allocated in the same working tree within seconds."""
    with open(path.with_suffix(".lock"), "w") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def remote_numbers() -> set[int]:
    """Numbers allocated in the ledger of any remote ref (branches, fetched PR heads).

    Allocation on a feature branch is otherwise invisible to other branches; unmerged PRs then
    reuse the same numbers (2026-12-10 finding: PR 221/223/230 vs main 0280-0283).
    Fetch PR heads first: git fetch origin '+refs/pull/*/head:refs/remotes/pr/*'."""
    refs = subprocess.run(["git", "for-each-ref", "--format=%(refname)", "refs/remotes"], cwd=ROOT,
                          capture_output=True, text=True).stdout.split()
    found: set[int] = set()
    for ref in refs:
        blob = subprocess.run(["git", "show", f"{ref}:registry/report-ledger.jsonl"], cwd=ROOT,
                              capture_output=True, text=True)
        found |= {int(m) for m in re.findall(r'"nr": "(\d{4})"', blob.stdout)}
    return found


FETCH_REFSPECS = ["+refs/heads/*:refs/remotes/origin/*", "+refs/pull/*/head:refs/remotes/pr/*"]


def refresh_remote_refs(timeout: int = 90) -> tuple[bool, str]:
    """Fetch every branch and PR head so remote_numbers() sees numbers on unmerged PRs (R3)."""
    try:
        res = subprocess.run(["git", "fetch", "--quiet", "--no-tags", "origin", *FETCH_REFSPECS],
                             cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, type(exc).__name__
    # Never echo git stderr verbatim beyond its first line (may contain remote URLs).
    return res.returncode == 0, (res.stderr.strip().splitlines() or ["ok"])[0][:200]


def next_number(entries: list[dict], extra: set[int] = frozenset()) -> str:
    return f"{max([int(e['nr']) for e in entries] + list(extra), default=0) + 1:04d}"


def numbered_files() -> dict[str, str]:
    """Repo paths whose names carry a 4-digit artifact number -> number."""
    out = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    found = {}
    for p in out:
        m = NUMBERED.match(re.sub(r"\.[A-Za-z0-9]+$", "", p.rsplit("/", 1)[-1]))
        if m:
            found[p] = m.group(3)
    return found


def external_errors(entries: list[dict], names: list[str]) -> list[str]:
    """Numbers carried by file names outside the repository (e.g. Drive WORK) but not owned by them.

    A number is fine when its ledger entry has the same file name; RETIRED entries block reuse
    and are reported only when the name differs from the recorded one."""
    by_nr = {e["nr"]: e for e in entries if "nr" in e}
    errs = []
    for name in sorted({n.strip() for n in names if n.strip()}):
        m = NUMBERED.match(re.sub(r"\.[A-Za-z0-9]+$", "", name))
        if not m:
            continue
        e = by_nr.get(m.group(3))
        if e is None:
            errs.append(f"unregistered number {m.group(3)}: {name}")
        elif e["path"].rsplit("/", 1)[-1] != name:
            errs.append(f"number {m.group(3)} belongs to {e['path']}, also used by {name}")
    return errs


def entry_errors(i: int, e: dict, ids: set[str]) -> list[str]:
    errs = []
    if list(e) != KEYS:
        errs.append(f"line {i}: keys must be {KEYS}")
        return errs
    if not re.fullmatch(r"\d{4}", e["nr"]):
        errs.append(f"line {i}: nr {e['nr']!r} is not 4 digits")
    if e["id"] not in ids:
        errs.append(f"line {i}: role {e['id']} not in role_capability_matrix.json")
    if e["status"] not in STATUSES:
        errs.append(f"line {i}: status {e['status']!r}")
    if e["status"] != "RETIRED" and not (ROOT / e["path"]).exists():
        errs.append(f"line {i}: path missing {e['path']}")
    return errs


def check(entries: list[dict]) -> list[str]:
    ids, errs, seen = role_ids(), [], {}
    for i, e in enumerate(entries, 1):
        errs += entry_errors(i, e, ids)
        if e.get("nr") in seen:
            errs.append(f"line {i}: nr {e['nr']} already used on line {seen[e['nr']]}")
        seen.setdefault(e.get("nr"), i)
    by_nr = {e["nr"]: e for e in entries if "nr" in e}
    for path, nr in numbered_files().items():
        e = by_nr.get(nr)
        if e is None:
            errs.append(f"unregistered number {nr}: {path}")
        elif e["path"] != path:
            errs.append(f"number {nr} belongs to {e['path']}, also used by {path}")
    return errs


def allocate(role: str, thema: str, path: str, by: str,
             source: str = "report_ledger.py allocate") -> dict:
    current = role_ids(assignable=True)
    for field, actor in (("id", role), ("registered_by", by)):
        if actor not in current:
            raise SystemExit(f"unknown or inactive {field}: {actor}")
    with ledger_lock():
        entries = load(LEDGER)
        e = dict(zip(KEYS, [next_number(entries, remote_numbers()), role, thema, path, "ALLOCATED",
                            datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), by, source]))
        with LEDGER.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    return e


def retire(nr: str, role: str, thema: str, path: str, by: str, why: str) -> dict:
    with ledger_lock():
        return _retire(nr, role, thema, path, by, why)


def _retire(nr: str, role: str, thema: str, path: str, by: str, why: str) -> dict:
    entries = load(LEDGER)
    if not re.fullmatch(r"\d{4}", nr) or any(e["nr"] == nr for e in entries):
        raise SystemExit(f"nr {nr} invalid or already in ledger")
    if by not in role_ids(assignable=True) or role not in role_ids():
        raise SystemExit(f"unknown role {role} or writer {by}")
    e = dict(zip(KEYS, [nr, role, thema, path, "RETIRED",
                        datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), by, f"report_ledger.py retire: {why}"]))
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    return e


def arg(argv: list[str], name: str, default: str | None = None) -> str:
    if name in argv:
        return argv[argv.index(name) + 1]
    if default is None:
        raise SystemExit(f"missing {name}")
    return default


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "check"
    if cmd == "next":
        print(next_number(load(), remote_numbers()))
        return 0
    if cmd == "allocate":
        source = "report_ledger.py allocate"
        if "--offline" in argv:
            source += " --offline (open PRs not refreshed)"
        else:
            ok, detail = refresh_remote_refs()
            if not ok:
                print(f"allocate blocked: cannot refresh branch/PR heads ({detail}); "
                      "retry with network or pass --offline", file=sys.stderr)
                return 2
            source += " (branch+PR heads refreshed)"
        print(allocate(arg(argv, "--id"), arg(argv, "--thema"), arg(argv, "--path"),
                       arg(argv, "--by", "ID01"), source)["nr"])
        return 0
    if cmd == "retire":
        print(retire(arg(argv, "--nr"), arg(argv, "--id"), arg(argv, "--thema"), arg(argv, "--path"),
                     arg(argv, "--by", "ID06"), arg(argv, "--why"))["nr"])
        return 0
    errs = check(load())
    if "--names" in argv:
        names = Path(arg(argv, "--names")).read_text(encoding="utf-8").splitlines()
        errs += external_errors(load(), names)
    print("\n".join(errs) if errs else f"report-ledger: {len(load())} entries, OK")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
