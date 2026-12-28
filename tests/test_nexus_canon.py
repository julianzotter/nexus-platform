"""Golden-Slice-Tests fuer tools/nexus_canon.py (stdlib + pytest)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import nexus_canon as nc  # noqa: E402


@pytest.fixture(autouse=True)
def _toc_drive_id(monkeypatch):
    """v1.0.4: Tests nutzen eine Fixture-ID; die echte TOC-ID steht nicht im Repo."""
    monkeypatch.setattr(nc, "TOC_DRIVE_ID", "TEST_TOC_DRIVE_ID")


@pytest.fixture()
def ssot(tmp_path: Path) -> dict[str, Path]:
    root = tmp_path / "LLM-LOCAL-SSOT"
    for e in nc.DEFAULT_CANON:
        p = root / e["path"]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"# {e['key']}\ninhalt\n", encoding="utf-8")
    return {"root": root, "toc": root / nc.TOC_REL, "log": root / "LOG" / "l.jsonl",
            "cp": tmp_path / "nexus_canon.json"}


def run(s: dict[str, Path], *args: str) -> int:
    return nc.main([*args, "--root", str(s["root"]), "--log", str(s["log"]), "--canon", str(s["cp"])])


def test_first_run_blocked_without_reference(ssot):
    assert run(ssot, "check") == 2                       # HASH_REFERENCE_MISSING -> fail closed
    st = nc.evaluate(ssot["root"], nc.DEFAULT_CANON[0])
    assert st.status == "HASH_REFERENCE_MISSING" and not st.active


def test_freeze_not_active_until_release(ssot):
    assert run(ssot, "freeze") == 0
    assert run(ssot, "check") == 2                       # NOT_RELEASED
    assert run(ssot, "release", "--by", "ID06") == 2    # nur ID01
    assert run(ssot, "release", "--by", "ID01") == 0
    assert run(ssot, "check") == 0                       # alle ACTIVE


def test_hash_mismatch_deactivates(ssot):
    run(ssot, "freeze"); run(ssot, "release", "--by", "ID01")
    (ssot["root"] / "WORK/_AGBS.md").write_text("geaendert\n", encoding="utf-8")
    assert run(ssot, "check") == 2
    st = nc.evaluate(ssot["root"], nc.read_canon(ssot["cp"])[0])
    assert st.status == "HASH_MISMATCH"


def test_toc_in_place_keeps_file_identity_and_archives(ssot):
    run(ssot, "write-toc")
    ino = ssot["toc"].stat().st_ino
    assert run(ssot, "write-toc") == 0
    assert ssot["toc"].stat().st_ino == ino               # gleiche Datei -> gleiche Drive-ID
    assert list((ssot["toc"].parent / "_ALT").glob("*_TOC_STEUERDATEIEN.md"))
    last = json.loads(ssot["log"].read_text().splitlines()[-1])
    assert last["id_check"] == "STABLE" and last["mode"] == "IN_PLACE"


def test_tamper_detected(ssot):
    run(ssot, "write-toc")
    assert nc.tamper_state(ssot["toc"], ssot["log"]) == "OK"
    with ssot["toc"].open("a", encoding="utf-8") as f:
        f.write("fremde Zeile\n")
    assert nc.tamper_state(ssot["toc"], ssot["log"]) == "TOC_TAMPERED"


def test_cleanup_dry_run_then_rename_only(ssot):
    base = ssot["root"].parent
    dup = base / "copy1" / "_AGBS.md"; dup.parent.mkdir(); dup.write_bytes((ssot["root"] / "WORK/_AGBS.md").read_bytes())
    old = base / "copy2" / "_FRONTMATTER.md"; old.parent.mkdir(); old.write_text("alt\n")
    arch = base / "_ALT" / "_AGBS.md"; arch.parent.mkdir(); arch.write_text("archiv\n")
    run(ssot, "cleanup")
    assert dup.exists() and old.exists()                  # Dry-Run aendert nichts
    run(ssot, "cleanup", "--apply")
    assert (base / "copy1" / "_DUPLICATE__AGBS.md").exists()
    assert (base / "copy2" / "_SUPERSEDED__FRONTMATTER.md").exists()
    assert arch.exists()                                  # Archiv unberuehrt
    assert (ssot["root"] / "WORK/_AGBS.md").exists()      # Kanon unberuehrt
    files = sorted(p.name for p in base.rglob("*.md"))
    assert len(files) == 7                                # 4 Kanon + 3 Kopien: nichts geloescht


def test_cleanup_skips_git_worktrees(ssot):
    repo = ssot["root"].parent / "nexus-platform"
    (repo / ".git").mkdir(parents=True)
    f = repo / "governance" / "_AGBS.md"; f.parent.mkdir(); f.write_text("spiegel\n")
    run(ssot, "cleanup", "--apply")
    assert f.exists()


def test_cleanup_skips_duplicates_folder(ssot):
    d = ssot["root"].parent / "_DUPLICATES_26_11_16" / "_AGBS.md"
    d.parent.mkdir(); d.write_text("alt\n")
    run(ssot, "cleanup", "--apply")
    assert d.exists()


def test_v102_alt_names_unique_same_second(ssot):
    run(ssot, "write-toc"); run(ssot, "write-toc"); run(ssot, "write-toc")
    assert len(list((ssot["toc"].parent / "_ALT").glob("*_TOC_STEUERDATEIEN.md"))) == 2


def test_v102_startlast_includes_toc(ssot):
    run(ssot, "write-toc")
    txt = ssot["toc"].read_text(encoding="utf-8")
    agbs_tok = nc.count_tokens((ssot["root"] / "WORK/_AGBS.md").read_bytes())
    import re
    start = int(re.search(r"Startlast TOC\+ALWAYS ~(\d+)", txt).group(1))
    assert start > agbs_tok


def test_v103_fallback_is_upper_bound(monkeypatch):
    table = "".join(f"| {i * 1.2345:.4f} | {i * 7.77:.2f} |\n" for i in range(500)).encode()
    exact = nc.count_tokens(table)
    monkeypatch.setattr(nc, "_ENC", None)
    assert nc.count_tokens(table) >= exact


def test_v103_toc_states_token_rule(ssot):
    run(ssot, "write-toc")
    txt = ssot["toc"].read_text(encoding="utf-8")
    assert "Token-Regel (ID01 2026-12-16)" in txt and "bytes/3.3" not in txt


def test_write_toc_blocked_without_toc_drive_id(monkeypatch, ssot):
    """v1.0.4: ohne NEXUS_TOC_DRIVE_ID keine TOC schreiben (oeffentliches Repo kennt die ID nicht)."""
    monkeypatch.setattr(nc, "TOC_DRIVE_ID", "UNSET_NEXUS_TOC_DRIVE_ID")
    assert run(ssot, "freeze") == 0
    before = ssot["toc"].read_bytes() if ssot["toc"].exists() else None
    assert run(ssot, "write-toc") == 2
    assert (ssot["toc"].read_bytes() if ssot["toc"].exists() else None) == before
