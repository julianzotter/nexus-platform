"""Include the existing evaluation harness in the root CI test collection."""
from pathlib import Path
import subprocess
import sys


def test_evaluation_harness():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "evaluation/harness/tests"],
        cwd=root, capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
