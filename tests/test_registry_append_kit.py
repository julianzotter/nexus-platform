"""Tests for skills/nexus-registry-append-kit/apply_registry_append.py (dry-run, apply, idempotence, gates)."""
import importlib.util
import json
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "kit", Path(__file__).resolve().parents[1] / "skills/nexus-registry-append-kit/apply_registry_append.py")
kit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(kit)


def row(i: str, h: str, **kw) -> dict:
    return {"artifact_id": f"gdrive:{i}", "content_sha256": h * 64, "name": f"{i}.md", "owner": "ID06", **kw}


def write(p: Path, rows: list[dict]) -> Path:
    p.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return p


@pytest.fixture()
def files(tmp_path):
    reg = write(tmp_path / "file-registry.jsonl", [row("A", "a", registration_status="REGISTERED")])
    cand = write(tmp_path / "cand.jsonl", [row("A", "a"), row("B", "b"), row("B", "b"),
                                           row("@PENDING", "c"), {"artifact_id": "gdrive:D"}])
    return reg, cand


def test_dry_run_writes_nothing(files, capsys):
    reg, cand = files
    before = reg.read_bytes()
    assert kit.main([str(reg), str(cand), "--kit", "T"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["counts"] == {"NEW": 1, "PRESENT": 2, "REJECTED": 2}
    assert reg.read_bytes() == before and len(list(reg.parent.iterdir())) == 2


def test_apply_then_idempotent(files, capsys):
    reg, cand = files
    before = reg.read_bytes()
    kit.main([str(reg), str(cand), "--kit", "T", "--apply"])
    out = json.loads(capsys.readouterr().out)
    assert out["appended"] == 1 and out["lines_after"] == 2
    assert reg.read_bytes().startswith(before)
    snap = reg.parent / out["snapshot"]
    assert snap.read_bytes() == before
    last = json.loads(reg.read_text(encoding="utf-8").splitlines()[-1])
    assert last["registration_status"] == "REGISTERED" and last["registered_at"]
    kit.main([str(reg), str(cand), "--kit", "T", "--apply"])
    assert json.loads(capsys.readouterr().out)["counts"]["NEW"] == 0


def test_corrupt_registry_blocks(files):
    reg, cand = files
    with reg.open("a", encoding="utf-8") as fh:
        fh.write("not json\n")
    with pytest.raises(SystemExit) as exc:
        kit.main([str(reg), str(cand), "--kit", "T", "--apply"])
    assert exc.value.code == 12
