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


@pytest.fixture(autouse=True)
def lockdir(tmp_path_factory, monkeypatch):
    d = tmp_path_factory.mktemp("locks")
    monkeypatch.setenv("NEXUS_LOCK_DIR", str(d))
    return d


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


def test_apply_releases_lock(files, lockdir, capsys):
    reg, cand = files
    kit.main([str(reg), str(cand), "--kit", "T", "--apply"])
    assert json.loads(capsys.readouterr().out)["lock"].startswith(str(lockdir))
    assert list(lockdir.iterdir()) == []


def test_lock_released_after_failure(files, lockdir):
    reg, cand = files
    with reg.open("a", encoding="utf-8") as fh:
        fh.write("not json\n")
    with pytest.raises(SystemExit):
        kit.main([str(reg), str(cand), "--kit", "T", "--apply"])
    assert list(lockdir.iterdir()) == []


def test_foreign_lock_blocks_with_exit_14_and_stays(files, lockdir):
    reg, cand = files
    before = reg.read_bytes()
    held, token = kit.acquire_lock(reg, "OTHER")
    with pytest.raises(SystemExit) as exc:
        kit.main([str(reg), str(cand), "--kit", "T", "--apply", "--lock-timeout", "0.3"])
    assert exc.value.code == 14
    assert reg.read_bytes() == before and held.is_dir()
    assert kit.read_holder(held)["token"] == token
    kit.release_lock(held, token)
    assert not held.exists()


def test_dry_run_needs_no_lock(files, capsys):
    reg, cand = files
    held, token = kit.acquire_lock(reg, "OTHER")
    assert kit.main([str(reg), str(cand), "--kit", "T"]) == 0
    kit.release_lock(held, token)


def test_stale_lock_with_dead_pid_is_quarantined_not_deleted(files, lockdir, monkeypatch, capsys):
    reg, cand = files
    held, _ = kit.acquire_lock(reg, "DEAD")
    meta = kit.read_holder(held)
    meta.update(pid=999999, acquired_utc="2026-01-01T00:00:00Z")
    (held / "lock.json").write_text(json.dumps(meta), encoding="utf-8")
    monkeypatch.setattr(kit, "pid_alive", lambda pid: False)
    assert kit.main([str(reg), str(cand), "--kit", "T", "--apply", "--lock-timeout", "1"]) == 0
    stale = [d for d in lockdir.iterdir() if d.name.startswith("stale_")]
    assert len(stale) == 1 and json.loads((stale[0] / "lock.json").read_text())["pid"] == 999999


def test_old_lock_with_live_pid_is_not_taken(files, monkeypatch):
    reg, cand = files
    held, token = kit.acquire_lock(reg, "LIVE")
    meta = kit.read_holder(held)
    meta["acquired_utc"] = "2026-01-01T00:00:00Z"
    (held / "lock.json").write_text(json.dumps(meta), encoding="utf-8")
    monkeypatch.setattr(kit, "pid_alive", lambda pid: True)
    with pytest.raises(SystemExit) as exc:
        kit.main([str(reg), str(cand), "--kit", "T", "--apply", "--lock-timeout", "0.3"])
    assert exc.value.code == 14 and held.is_dir()


def test_parallel_processes_serialise(tmp_path, lockdir):
    """Negative test: while one process holds the lock, a second process exits 14."""
    import subprocess, sys, time
    script = Path(SPEC.origin)
    reg = write(tmp_path / "file-registry.jsonl", [row("A", "a")])
    cand = write(tmp_path / "cand.jsonl", [row("B", "b")])
    env = dict(__import__("os").environ, NEXUS_LOCK_DIR=str(lockdir))
    holder = subprocess.Popen([sys.executable, "-c",
        "import importlib.util,sys,time;s=importlib.util.spec_from_file_location('k',sys.argv[1]);"
        "k=importlib.util.module_from_spec(s);s.loader.exec_module(k);"
        "p,t=k.acquire_lock(__import__('pathlib').Path(sys.argv[2]),'HOLD');print('held',flush=True);"
        "time.sleep(3);k.release_lock(p,t)", str(script), str(reg)], stdout=subprocess.PIPE, env=env, text=True)
    assert holder.stdout.readline().strip() == "held"
    second = subprocess.run([sys.executable, str(script), str(reg), str(cand), "--kit", "T", "--apply",
                             "--lock-timeout", "0.5"], capture_output=True, text=True, env=env)
    assert second.returncode == 14 and "REGISTRY_LOCKED" in second.stderr
    holder.wait(10)
    third = subprocess.run([sys.executable, str(script), str(reg), str(cand), "--kit", "T", "--apply"],
                           capture_output=True, text=True, env=env)
    assert third.returncode == 0 and len(reg.read_text().splitlines()) == 2


def test_concurrent_appends_all_land_once(tmp_path, lockdir):
    """Four parallel --apply runs: every row appended exactly once, registry stays valid JSONL."""
    import subprocess, sys
    script = Path(SPEC.origin)
    reg = write(tmp_path / "file-registry.jsonl", [row("A", "a")])
    env = dict(__import__("os").environ, NEXUS_LOCK_DIR=str(lockdir))
    procs = []
    for i, h in enumerate("bcde"):
        cand = write(tmp_path / f"c{i}.jsonl", [row(f"N{i}", h)])
        procs.append(subprocess.Popen([sys.executable, str(script), str(reg), str(cand), "--kit", f"P{i}",
                                       "--apply"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env))
    assert all(p.wait(60) == 0 for p in procs)
    rows = [json.loads(l) for l in reg.read_text(encoding="utf-8").splitlines()]
    assert sorted(r["artifact_id"] for r in rows) == ["gdrive:A"] + [f"gdrive:N{i}" for i in range(4)]
    assert list(lockdir.iterdir()) == []
