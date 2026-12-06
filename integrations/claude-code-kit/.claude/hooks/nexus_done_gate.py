#!/usr/bin/env python3
"""NEXUS done-gate: Claude Code Stop hook (talk step 03, exit code 2 = back to Claude).

Exit 0: nothing changed in Python/ledger, or all checks pass -> Claude may stop.
Exit 2: a check failed -> stderr is fed back to Claude, which must fix it first.
Guard: if Claude is already continuing because of this hook (stop_hook_active), exit 0
after reporting, so a persistent failure cannot loop forever.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
KNOWN_SHALLOW_FAILS = ("tests/test_data_dashboard.py",)  # need full git history
KIT_PATHS = (".claude/", "CLAUDE.md", "_ALT/")  # installed kit files are not work to check


def run(cmd: list[str], timeout: int = 150) -> tuple[int, str]:
    """Run a command in the repo root; return (exit code, tail of output)."""
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, f"{cmd[0]}: {exc}"
    return p.returncode, (p.stdout + p.stderr)[-1500:]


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
        cmd = [sys.executable, "-m", "pytest", "-q", "-x", "tests"]
        cmd += [f"--deselect={t}" for t in KNOWN_SHALLOW_FAILS if is_shallow()]
        code, out = run(cmd)
        if code != 0:
            errors.append(f"pytest failed:\n{out}")
    if any("report-ledger" in f or f.startswith("WORK/REPORTS/") for f in files):
        code, out = run([sys.executable, "tools/report_ledger.py", "check"], 30)
        if code != 0:
            errors.append(f"report ledger check failed:\n{out}")
    return errors


def is_shallow() -> bool:
    _, out = run(["git", "rev-parse", "--is-shallow-repository"], 10)
    return out.strip() == "true"


def main() -> int:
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
