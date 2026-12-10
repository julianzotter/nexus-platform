"""Tests for tools/report_ledger.py and registry/report-ledger.jsonl."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("report_ledger", ROOT / "tools" / "report_ledger.py")
rl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rl)


def entry(nr: str, role: str = "ID06", path: str = "AGENTS.md", status: str = "ALLOCATED") -> dict:
    return dict(zip(rl.KEYS, [nr, role, "T", path, status, "2026-11-27T00:00:00Z", "ID01", "test"]))


def test_committed_ledger_is_valid() -> None:
    assert rl.check(rl.load()) == []


def test_every_numbered_file_is_registered() -> None:
    nrs = {e["nr"] for e in rl.load()}
    assert set(rl.numbered_files().values()) <= nrs


def test_next_number_is_max_plus_one() -> None:
    assert rl.next_number([]) == "0001"
    assert rl.next_number([entry("0009"), entry("0210")]) == "0211"


def test_entry_errors() -> None:
    ids = rl.role_ids()
    assert rl.entry_errors(1, entry("0001"), ids) == []
    assert rl.entry_errors(1, entry("01"), ids)
    assert rl.entry_errors(1, entry("0001", role="ID93"), ids)
    assert rl.entry_errors(1, entry("0001", path="does/not/exist.md"), ids)
    assert rl.entry_errors(1, entry("0001", path="gone.md", status="RETIRED"), ids) == []
    assert rl.entry_errors(1, entry("0001", status="GUESSED"), ids)


def test_duplicate_numbers_fail() -> None:
    errs = rl.check(rl.load() + [entry("0001")])
    assert any("already used" in e for e in errs)


def test_rename_map_points_to_existing_files() -> None:
    import json
    doc = json.loads((ROOT / "registry" / "report-renames-2026-11-27.json").read_text(encoding="utf-8"))
    nrs = {e["path"]: e["nr"] for e in rl.load()}
    for r in doc["renames"]:
        assert (ROOT / r["new"]).exists(), r["new"]
        assert not (ROOT / r["old"]).exists(), r["old"]
        assert r["new"] in nrs, r["new"]


def test_allocation_separates_legacy_from_current_roles() -> None:
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    with TemporaryDirectory() as root, patch.object(rl, "LEDGER", Path(root) / "test.jsonl"):
        for actor in ("ID09", "ID10"):
            assert not rl.entry_errors(1, entry("0001", role=actor), rl.role_ids())
        for actor in ("ID09", "ID10", "ID21", "ID93"):
            for role, by in [(actor, "ID06"), ("ID06", actor)]:
                try:
                    rl.allocate(role, "TEST", "AGENTS.md", by)
                except SystemExit as exc:
                    assert actor in str(exc)
                else:
                    raise AssertionError((role, by))
        assert not rl.LEDGER.exists()
        allowed = [f"ID{n:02}" for n in range(1, 21) if n not in (9, 10)]
        for actor in allowed:
            rl.allocate(actor, "TEST", "AGENTS.md", "ID06")
        assert [e["id"] for e in rl.load(rl.LEDGER)] == allowed
