"""Tests for tools/source_check_validate.py (nexus-source-check hard gates)."""
from __future__ import annotations

import json
from pathlib import Path

from tools.source_check_validate import check_row, main

ROOT = Path(__file__).resolve().parents[1]


def _row(status: str, level: str, **kw: object) -> dict:
    atom = {"atom": "a", "source_level": level, "url": "https://example.org", "quote": "kurz", "retrieved": "2026-12-10"}
    return {"fact_id": "F", "claim": "c", "status": status, "atoms": [atom], "checked_by": "ID06",
            "checked_at": "2026-12-10", **kw}


def test_v01_ver_needs_p2() -> None:
    assert check_row(_row("VER", "P2")) == []
    assert any(e.startswith("VER_needs") for e in check_row(_row("VER", "P4")))


def test_v02_korr_rules() -> None:
    assert check_row(_row("KORR", "P3", corrected_claim="x")) == []
    assert "KORR_without_corrected_claim" in check_row(_row("KORR", "P3"))
    assert any(e.startswith("KORR_needs") for e in check_row(_row("KORR", "P4", corrected_claim="x")))


def test_v03_missing_url_is_no_source() -> None:
    r = _row("VER", "P1")
    r["atoms"][0]["url"] = ""
    assert any(e.startswith("VER_needs") for e in check_row(r))


def test_v04_committed_milestones_valid(tmp_path: Path) -> None:
    assert main(["x", str(ROOT / "knowledge/source-checks/26_12_10_2029_milestones.jsonl")]) == 0
    bad = tmp_path / "b.jsonl"
    bad.write_text(json.dumps(_row("VER", "P5")) + "\n", encoding="utf-8")
    assert main(["x", str(bad)]) == 1
