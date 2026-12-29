"""Secret-scan gate contract: valid YAML, pinned and checksum-verified, redacted, full history."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github/workflows/secret-scan.yml"


def test_workflow_is_valid_and_pinned() -> None:
    data = yaml.safe_load(WF.read_text(encoding="utf-8"))
    env = data["env"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", env["GITLEAKS_VERSION"])
    assert re.fullmatch(r"[0-9a-f]{64}", env["GITLEAKS_SHA256"])
    steps = data["jobs"]["gitleaks"]["steps"]
    assert steps[0]["with"]["fetch-depth"] == 0
    runs = "\n".join(step.get("run", "") for step in steps)
    assert "sha256sum -c" in runs
    assert runs.count("--redact") == 2 and runs.count("--exit-code 1") == 2
    assert data["permissions"] == {"contents": "read"}


def test_ignore_entries_are_justified_fingerprints() -> None:
    lines = (ROOT / ".gitleaksignore").read_text(encoding="utf-8").splitlines()
    entries = [line for line in lines if line and not line.startswith("#")]
    assert entries, "baseline must be explicit"
    for line in entries:
        assert re.fullmatch(r"([0-9a-f]{40}:)?[^:\s]+:[a-z0-9-]+:\d+", line), line
