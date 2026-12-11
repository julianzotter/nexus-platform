"""Regression tests nexus_l1 v0.2.1 (WO-OIB-UTF8-20261210): table context, multi-page tables,
source anchors, UTF-8 output under a cp1252 console / redirection, gate +/- and real exit codes.

Synthetic inputs only - no norm text."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from tools.nexus_l1.common import Block
from tools.nexus_l1.gate import Package, check_claim
from tools.nexus_l1.pipeline import ingest
from tools.nexus_l1.preparse import preparse
from tools.nexus_l1.structured import block_coverage, is_successor, structure

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/public/nexus_l1/sample_norm_synthetic.md"
DOC = "SAMPLE-EC5"

DEMO = "1 Geltungsbereich\n\n2 Bauteile\n\nTabelle 1 Beispiele\n\n1 Decke A\n\n2 Wand B\n\n3 Nachweise\n"
DEMO_SUB = ("1 Geltungsbereich\n\n2 Bauteile\n\n2.1 Decken\n\n2.2 Wände\n\nTabelle 1 Beispiele\n\n"
            "1 Decke A\n\n2 Wand B\n\n3 Nachweise\n")


def _parse(tmp_path: Path, text: str, name: str = "demo.txt"):
    src = tmp_path / name
    src.write_text(text, encoding="utf-8")
    blocks = preparse(src)
    return blocks, structure(blocks, "DEMO")


def _blocks(rows: list[tuple[int, str]]) -> list[Block]:
    return [Block(i, page, i + 1, text).finalize() for i, (page, text) in enumerate(rows)]


# --- T1 table rows never replace or fake real headings -------------------------------------

def test_r01_table_rows_keep_real_headings(tmp_path: Path) -> None:
    blocks, clauses = _parse(tmp_path, DEMO)
    by_id = {c.clause_id: c for c in clauses}
    # ID01 2026-12-11: row-granular tables (ID03 semantics); each numbered row is its own evidence span.
    assert [c.clause_id for c in clauses] == ["DEMO#1", "DEMO#2", "DEMO#2:tab(1)", "DEMO#2:tab(1):part1",
                                             "DEMO#2:tab(1):part2", "DEMO#3"]
    assert by_id["DEMO#1"].text == "1 Geltungsbereich" and by_id["DEMO#2"].text == "2 Bauteile"
    assert by_id["DEMO#2:tab(1)"].text == "Tabelle 1 Beispiele"
    assert [by_id[f"DEMO#2:tab(1):part{i}"].text for i in (1, 2)] == ["1 Decke A", "2 Wand B"]
    assert by_id["DEMO#3"].kind == "heading"                       # first heading after the table
    assert block_coverage(blocks, clauses) == {"blocks": 6, "toc_skipped": 0, "missing": 0, "duplicated": 0}


def test_r02_no_fake_sections_with_subsections(tmp_path: Path) -> None:
    blocks, clauses = _parse(tmp_path, DEMO_SUB)
    assert [c.clause_id for c in clauses] == ["DEMO#1", "DEMO#2", "DEMO#2.1", "DEMO#2.2", "DEMO#2.2:tab(1)",
                                             "DEMO#2.2:tab(1):part1", "DEMO#2.2:tab(1):part2", "DEMO#3"]
    assert block_coverage(blocks, clauses)["missing"] == 0


@pytest.mark.parametrize("cur,cand,ok", [
    ("2", "3", True), ("2", "2.1", True), ("2.2", "2.3", True), ("2.2", "3", True), ("2.2", "2.2.1", True),
    ("2", "1", False), ("2", "2", False), ("2.2", "2.1", False), ("2.2", "5", False), ("2", "2.2", False),
    ("B.1", "B.2", True), ("B.2", "C", True), ("0", "1", True),
])
def test_r03_successor_rule(cur: str, cand: str, ok: bool) -> None:
    assert is_successor(cur, cand) is ok


def test_r04_numbered_paragraphs_and_prose_end_table() -> None:
    blocks = _blocks([(1, "3 Bauteile"), (1, "Tabelle 2 Werte"), (1, "1 Decke 0,60"),
                      (1, "(1) Für Decken gilt Tabelle 2."), (1, "4 Nachweise"),
                      (1, "Tabelle 3 Klassen"), (1, "A 1"),
                      (1, ("Dieser Absatz ist normaler Fließtext und keine Tabellenzeile, weil er deutlich länger "
                           "ist als eine Zeile einer Tabelle und ganze Sätze mit Verben und Begründungen enthält."))])
    clauses = structure(blocks, "D")
    assert {c.clause_id: c.kind for c in clauses} == {
        "D#3": "heading", "D#3:tab(2)": "table", "D#3:tab(2):part1": "table", "D#3(1)": "paragraph",
        "D#4": "heading", "D#4:tab(3)": "table"}                    # prose merges into section 4
    tab3 = next(c for c in clauses if c.clause_id == "D#4:tab(3)")
    assert "Fließtext" not in tab3.text                              # prose left the table
    assert block_coverage(blocks, clauses)["missing"] == 0


# --- T2 multi-page tables and source anchors -----------------------------------------------

def test_r05_multipage_table_and_anchor() -> None:
    blocks = _blocks([(3, "5 Brandschutz"), (3, "Tabelle 4 Feuerwiderstand"), (3, "Bauteil Klasse"),
                      (3, "1 Decke REI 60"), (4, "Tabelle 4 (Fortsetzung)"), (4, "Bauteil Klasse"),
                      (4, "2 Wand REI 90"), (4, "6 Schallschutz")])
    clauses = structure(blocks, "OIBX")
    tab = next(c for c in clauses if c.kind == "table")
    assert tab.clause_id == "OIBX#5:tab(4)"
    assert tab.anchor["page"] == 3 and tab.anchor["page_end"] == 4
    assert len(tab.block_hashes) == 4                                # caption + header, both pages kept
    rows = [c for c in clauses if c.clause_id.startswith("OIBX#5:tab(4):part")]
    assert [(r.text, r.anchor["page"]) for r in rows] == [("1 Decke REI 60", 3), ("2 Wand REI 90", 4)]
    assert [c.clause_id for c in clauses][-1] == "OIBX#6"
    assert block_coverage(blocks, clauses) == {"blocks": 8, "toc_skipped": 0, "missing": 0, "duplicated": 0}


def test_r06_duplicate_heading_keeps_blocks() -> None:
    blocks = _blocks([(1, "4 Anforderungen"), (2, "4 Anforderungen"), (2, "(1) Es gilt.")])
    clauses = structure(blocks, "D")
    assert block_coverage(blocks, clauses)["missing"] == 0
    assert next(c for c in clauses if c.clause_id == "D#4").anchor["page"] == 2


def test_r07_fixture_coverage_and_manifest(tmp_path: Path) -> None:
    p = Package(ingest(FIX, DOC, tmp_path / "pk", classification="internal"))
    cov = p.manifest["coverage"]
    assert cov["missing"] == 0 and cov["duplicated"] == 0 and cov["blocks"] > 10
    for c in p.clauses.values():
        assert c["anchor"]["page"] >= 1 and c["anchor"]["line"] >= 1 and c["block_hashes"]


# --- T3 UTF-8 under cp1252 console / redirection, real exit codes ---------------------------

def _run(args: list[str], tmp: Path) -> subprocess.CompletedProcess[bytes]:
    env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0", PYTHONPATH=str(ROOT))
    return subprocess.run([sys.executable, "-m", "tools.nexus_l1.cli", *args], cwd=tmp,
                          env=env, capture_output=True, timeout=60, check=False)


@pytest.fixture()
def uni_pkg(tmp_path: Path) -> Path:
    d = tmp_path / "Prüfung_γ_Ordner"                                 # unicode path
    d.mkdir()
    return ingest(FIX, DOC, d / "pk", classification="internal", informative_annexes=("B",))


def test_r08_cp1252_stdout_is_utf8_and_exit_0(tmp_path: Path, uni_pkg: Path) -> None:
    r = _run(["query", str(uni_pkg), "Teilsicherheitsbeiwert γM"], tmp_path)
    assert r.returncode == 0, r.stderr.decode("utf-8", "replace")
    hits = json.loads(r.stdout.decode("utf-8"))                       # strict UTF-8 decode
    assert any("γ" in h["text"] for h in hits)


def test_r09_json_out_file_utf8_no_bom(tmp_path: Path, uni_pkg: Path) -> None:
    out = uni_pkg.parent / "ergebnis_γ.json"
    r = _run(["check", str(uni_pkg), "Für Brettschichtholz darf γM = 1,25 angesetzt werden.",
              "--cite", "SAMPLE-EC5#2.4(2)", "--json-out", str(out)], tmp_path)
    assert r.returncode == 0 and r.stdout == b""
    raw = out.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf") and json.loads(raw.decode("utf-8"))["status"] == "PASS"


@pytest.mark.parametrize("claim,cite,code,reason", [
    ("Für Brettschichtholz darf γM = 1,25 angesetzt werden.", ["SAMPLE-EC5#2.4(2)"], 0, None),
    ("γM = 1,25", [], 2, "G1_NO_SOURCE"),
    ("γM = 1,25", ["SAMPLE-EC5#9.9(9)"], 2, "G2_UNKNOWN_CLAUSE"),
    ("Für Brettschichtholz darf γM = 1,40 angesetzt werden.", ["SAMPLE-EC5#2.4(2)"], 2, "G4_NUMBER_NOT_IN_SOURCE"),
])
def test_r10_gate_positive_negative_exit_codes(tmp_path: Path, uni_pkg: Path, claim: str,
                                               cite: list[str], code: int, reason: str | None) -> None:
    args = ["check", str(uni_pkg), claim] + [x for c in cite for x in ("--cite", c)]
    r = _run(args, tmp_path)
    assert r.returncode == code, r.stderr.decode("utf-8", "replace")
    d = json.loads(r.stdout.decode("utf-8"))
    assert (d["status"] == "PASS") is (code == 0)
    if reason:
        assert any(x.startswith(reason) for x in d["reasons"])


def test_r11_gate_policy_negative(uni_pkg: Path) -> None:
    d = check_claim(Package(uni_pkg), "γM = 1,25", ["SAMPLE-EC5#2.4(2)"], target="third_party")
    assert d.status == "BLOCK" and "G5_POLICY_DENY:third_party" in d.reasons


def test_r12_error_exit_codes_unaltered(tmp_path: Path) -> None:
    bad = tmp_path / "quelle_ä.docx"
    bad.write_bytes(b"x")
    r = _run(["ingest", str(bad), "--doc-id", "X", "--out", str(tmp_path / "o")], tmp_path)
    assert r.returncode == 12 and "FORMAT" in r.stderr.decode("utf-8")
    dec = tmp_path / "entscheid.json"
    dec.write_text(json.dumps({"source": {"sha256": "0" * 64}}), encoding="utf-8")
    r = _run(["ingest", str(FIX), "--doc-id", "X", "--out", str(tmp_path / "o"), "--decision", str(dec)], tmp_path)
    assert r.returncode == 11 and "GOVERNANCE" in r.stderr.decode("utf-8")
    junk = tmp_path / "garbled.md"
    junk.write_text("\f".join([" ".join(f"x{i}q zr{i}k" for i in range(40))] * 4), encoding="utf-8")
    r = _run(["ingest", str(junk), "--doc-id", "G", "--out", str(tmp_path / "o"),
              "--classification", "internal"], tmp_path)
    assert r.returncode == 13 and "QUALITY" in r.stderr.decode("utf-8")


def test_r13_source_check_validator_cp1252(tmp_path: Path) -> None:
    row = {"fact_id": "F-Größe-γ", "claim": "Prüfwert", "status": "VER", "atoms": [],
           "checked_by": "ID06", "checked_at": "2026-12-10"}
    src = tmp_path / "prüfung.jsonl"
    src.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0", PYTHONPATH=str(ROOT))
    r = subprocess.run([sys.executable, str(ROOT / "tools/source_check_validate.py"), str(src)],
                       env=env, capture_output=True, timeout=60, check=False)
    assert r.returncode == 1 and r.stderr == b""                    # finding, not a crash
    assert json.loads(r.stdout.decode("utf-8"))["fact_id"] == "F-Größe-γ"


# --- T4 EC5-OCR preparation (synthetic PDF, skipped without Tesseract/Poppler) --------------

def test_r14_ocr_path_synthetic_pdf(tmp_path: Path) -> None:
    import shutil
    if not (shutil.which("tesseract") and shutil.which("pdftoppm")):
        pytest.skip("tesseract/pdftoppm not installed")
    canvas = pytest.importorskip("reportlab.pdfgen.canvas")
    pdf = tmp_path / "scan.pdf"
    c = canvas.Canvas(str(pdf))
    c.setFont("Helvetica", 14)
    for i, line in enumerate(["6.1.2 Biegefestigkeit", "(1) Der Bemessungswert muss mit kmod bestimmt werden."]):
        c.drawString(72, 750 - 30 * i, line)
    c.save()
    p = Package(ingest(pdf, "OCR-T", tmp_path / "o", classification="public", ocr=True))
    assert p.manifest["config"]["ocr"]["engine"] == "tesseract"
    assert "OCR-T#6.1.2(1)" in p.clauses


def test_r15_ocr_unavailable_exit_13(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from tools.nexus_l1 import ocr
    from tools.nexus_l1.cli import main
    monkeypatch.setattr(ocr.shutil, "which", lambda _name: None)
    pdf = tmp_path / "x.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    assert main(["ingest", str(pdf), "--doc-id", "X", "--out", str(tmp_path / "o"), "--ocr",
                 "--classification", "public"]) == 13
