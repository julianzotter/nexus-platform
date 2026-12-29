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


def test_external_names_detect_unregistered_and_colliding_numbers() -> None:
    entries = [
        {"nr": "0281", "path": "WORK/REPORTS/26_12_10_2106_ID06_A_0281.md", "status": "ALLOCATED"},
        {"nr": "0283", "path": "WORK/26_12_07_1122_ID06_B_0283.md", "status": "RETIRED"},
    ]
    names = [
        "26_12_10_2106_ID06_A_0281.md",   # owner of 0281: ok
        "26_12_07_0030_ID06_C_0281.md",   # collision with 0281
        "26_12_07_1122_ID06_B_0283.md",   # RETIRED owner: ok
        "26_12_07_1950_ID06_D_0283.md",   # collision with RETIRED 0283
        "26_12_07_2016_ID06_E_0299.md",   # not in ledger
        "Folder.md",                      # no number: ignored
    ]
    errs = rl.external_errors(entries, names)
    assert errs == [
        "number 0281 belongs to WORK/REPORTS/26_12_10_2106_ID06_A_0281.md, also used by 26_12_07_0030_ID06_C_0281.md",
        "number 0283 belongs to WORK/26_12_07_1122_ID06_B_0283.md, also used by 26_12_07_1950_ID06_D_0283.md",
        "unregistered number 0299: 26_12_07_2016_ID06_E_0299.md",
    ]


def test_next_number_includes_numbers_reserved_on_other_refs() -> None:
    entries = [{"nr": "0282"}]
    assert rl.next_number(entries) == "0283"
    assert rl.next_number(entries, {283, 281}) == "0284"


def test_ledger_lock_is_exclusive(tmp_path) -> None:
    import fcntl
    ledger = tmp_path / "report-ledger.jsonl"
    ledger.write_text("", encoding="utf-8")
    with rl.ledger_lock(ledger):
        with open(ledger.with_suffix(".lock"), "w") as fh:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
            except BlockingIOError:
                acquired = False
    assert acquired is False



def test_r3_allocate_refreshes_pr_heads_and_sees_their_numbers() -> None:
    """R3: a number reserved on an open PR head must not be reallocated (2026-12-07 collision)."""
    from types import SimpleNamespace
    from unittest.mock import patch

    calls: list[list[str]] = []

    def fake_run(cmd, **_kw):
        calls.append(cmd)
        out = ""
        if cmd[:2] == ["git", "for-each-ref"]:
            out = "refs/remotes/origin/main\nrefs/remotes/pr/223\n"
        elif cmd[:2] == ["git", "show"] and cmd[2].startswith("refs/remotes/pr/223:"):
            out = '{"nr": "0282"}\n'
        return SimpleNamespace(returncode=0, stdout=out, stderr="")

    with patch.object(rl.subprocess, "run", side_effect=fake_run):
        ok, _ = rl.refresh_remote_refs()
        assert ok
        assert calls[0][:3] == ["git", "fetch", "--quiet"]
        assert "+refs/pull/*/head:refs/remotes/pr/*" in calls[0]
        assert rl.next_number([{"nr": "0281"}], rl.remote_numbers()) == "0283"
    with patch.object(rl, "refresh_remote_refs", return_value=(True, "ok")), \
            patch.object(rl, "allocate", return_value={"nr": "0283"}) as alloc:
        assert rl.main(["allocate", "--id", "ID06", "--thema", "T", "--path", "AGENTS.md", "--by", "ID06"]) == 0
        assert alloc.call_args.args[-1].endswith("(branch+PR heads refreshed)")


def test_r3_allocate_fails_closed_without_network_unless_offline() -> None:
    from unittest.mock import patch

    with patch.object(rl, "refresh_remote_refs", return_value=(False, "TimeoutExpired")), \
            patch.object(rl, "allocate", return_value={"nr": "0999"}) as alloc:
        assert rl.main(["allocate", "--id", "ID06", "--thema", "T", "--path", "AGENTS.md"]) == 2
        alloc.assert_not_called()
        assert rl.main(["allocate", "--id", "ID06", "--thema", "T", "--path", "AGENTS.md", "--offline"]) == 0
        assert "--offline" in alloc.call_args.args[-1]
