"""Runs the self-contained unittest suite of tools/nexus_source_registry in repository CI (PR #234)."""
import subprocess
import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "tools" / "nexus_source_registry"


def test_nexus_source_registry_suite() -> None:
    res = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                         cwd=MODULE, capture_output=True, text=True, timeout=300)
    assert res.returncode == 0, res.stdout[-4000:] + res.stderr[-4000:]
    assert "OK" in res.stderr
