#!/usr/bin/env python3
"""NEXUS done-gate: Claude Code Stop hook (talk step 03, exit code 2 = back to Claude).

Exit 0: nothing changed in Python/ledger, or all checks pass -> Claude may stop.
Exit 2: a check failed -> stderr is fed back to Claude, which must fix it first.
Guard: if Claude is already continuing because of this hook (stop_hook_active), exit 0
after reporting, so a persistent failure cannot loop forever.
Baseline: `python .claude/hooks/nexus_done_gate.py --record-baseline` (run once on a clean
main) writes tests that already fail on this machine to .claude/nexus_known_failures.txt;
they are deselected, so the hook blocks only on new failures.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
KNOWN_SHALLOW_FAILS = ("tests/test_data_dashboard.py",)  # need full git history
KIT_PATHS = (".claude/", "CLAUDE.md", "_ALT/")  # installed kit files are not work to check
BASELINE = ROOT / ".claude" / "nexus_known_failures.txt"
# Own pytest temp folder per run, directly in %TEMP% (never nested). Likely cause on Windows, Python 3.12.4+:
# pytest creates basetemp with mode 0o700 = restrictive ACL, and such a folder from an earlier run
# refuses new subfolders later (WinError 5). A fresh top-level folder per run avoids both lock cases.
BASETEMP = Path(tempfile.gettempdir()) / f"nexus-done-gate-{os.getpid()}-{int(time.time())}"
PYTEST = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--basetemp={BASETEMP}"]


def run(cmd: list[str], timeout: int = 150, tail: int = 1500) -> tuple[int, str]:
    """Run a command in the repo root; return (exit code, tail of output)."""
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, f"{cmd[0]}: {exc}"
    return p.returncode, (p.stdout + p.stderr)[-tail:]


def changed_files() -> list[str]:
    """Tracked changes plus untracked files versus HEAD."""
    _, diff = run(["git", "diff", "--name-only", "HEAD"], 30)
    _, new = run(["git", "ls-files", "--others", "--exclude-standard"], 30)
    files = [f.strip() for f in (diff + "\n" + new).splitlines() if f.strip()]
    return [f for f in files if not f.startswith(KIT_PATHS)]


def checks(files: list[str]) -> list[str]:
    """Return failure messages; empty list = done."""
    errors: list[str] = []
    if any(f.endswith(".py") for f in files):
        cmd = PYTEST + ["-x", "tests"]
        cmd += [f"--deselect={t}" for t in KNOWN_SHALLOW_FAILS if is_shallow()]
        cmd += [f"--deselect={t}" for t in known_failures()]
        code, out = run(cmd)
        if code != 0:
            errors.append(f"pytest failed:\n{out}")
    if any("report-ledger" in f or f.startswith("WORK/REPORTS/") for f in files):
        code, out = run([sys.executable, "tools/report_ledger.py", "check"], 30)
        if code != 0:
            errors.append(f"report ledger check failed:\n{out}")
    return errors


def known_failures() -> list[str]:
    """Node ids listed in the machine-local baseline file (comments and blanks skipped)."""
    if not BASELINE.exists():
        return []
    lines = BASELINE.read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.startswith("#")]


def record_baseline() -> int:
    """Run the full suite once (live output) and store failing/erroring node ids as known failures."""
    proc = subprocess.Popen(PYTEST + ["-rfE", "tests"], cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    lines: list[str] = []
    for line in proc.stdout or []:
        print(line, end="", flush=True)
        lines.append(line.rstrip("\n"))
    proc.wait()
    failed = sorted({ln.split(" ", 1)[1].split(" - ")[0].strip()
                     for ln in lines if ln.startswith(("FAILED ", "ERROR "))})
    _, head = run(["git", "rev-parse", "--short", "HEAD"], 10)
    BASELINE.parent.mkdir(parents=True, exist_ok=True)
    header = f"# NEXUS known failures on this machine, HEAD {head.strip()}; one pytest node id per line\n"
    BASELINE.write_text(header + "".join(f"{f}\n" for f in failed), encoding="utf-8")
    print(f"baseline: {len(failed)} known failures -> {BASELINE}")
    return 0


def is_shallow() -> bool:
    _, out = run(["git", "rev-parse", "--is-shallow-repository"], 10)
    return out.strip() == "true"


def main() -> int:
    if "--record-baseline" in sys.argv[1:]:
        return record_baseline()
    try:
        event = json.load(sys.stdin)
    except (ValueError, OSError):
        event = {}
    errors = checks(changed_files())
    if not errors:
        return 0
    msg = "NEXUS done-gate: not done yet.\n" + "\n\n".join(errors)
    print(msg, file=sys.stderr)
    return 0 if event.get("stop_hook_active") else 2


if __name__ == "__main__":
    sys.exit(main())
