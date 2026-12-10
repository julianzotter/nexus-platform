"""Tests for tools.nexus_l1 (preparse, structured, semantic, index, RAG gate). Synthetic fixture only."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.nexus_l1.cli import main
from tools.nexus_l1.gate import Package, check_claim
from tools.nexus_l1.pipeline import GovernanceError, ingest
from tools.nexus_l1.preparse import preparse

FIX = Path(__file__).parent / "fixtures/public/nexus_l1/sample_norm_synthetic.md"
DOC = "SAMPLE-EC5"


@pytest.fixture()
def pkg_dir(tmp_path: Path) -> Path:
    return ingest(FIX, DOC, tmp_path / "pk", classification="internal", informative_annexes=("B",))


@pytest.fixture()
def pkg(pkg_dir: Path) -> Package:
    return Package(pkg_dir)


def test_l01_determinism(tmp_path: Path, pkg_dir: Path) -> None:
    again = ingest(FIX, DOC, tmp_path / "other", classification="internal", informative_annexes=("B",))
    assert again.name == pkg_dir.name
    for f in ("clauses.jsonl", "bm25.json", "manifest.json"):
        assert (again / f).read_bytes() == (pkg_dir / f).read_bytes()


def test_l02_config_changes_root_hash(tmp_path: Path, pkg_dir: Path) -> None:
    other = ingest(FIX, DOC, tmp_path / "x", classification="internal")
    assert other.name != pkg_dir.name


def test_l03_text_raw_preserved() -> None:
    raw = [b.text_raw for b in preparse(FIX)]
    assert any("f_m,d = kmod · f_m,k / γM (6.1)" in r for r in raw)


def test_l04_clause_ids(pkg: Package) -> None:
    ids = set(pkg.clauses)
    for cid in ("SAMPLE-EC5#2.4(1)", "SAMPLE-EC5#2.4(2)", "SAMPLE-EC5#2.4(2):note1",
                "SAMPLE-EC5#3.1:tab(3.1)", "SAMPLE-EC5#6.1.2(1):eq(6.1)", "SAMPLE-EC5#6.1.2(3)",
                "SAMPLE-EC5#B.2(1)"):
        assert cid in ids, cid


def test_l05_semantics(pkg: Package) -> None:
    s = pkg.clauses
    assert s["SAMPLE-EC5#2.4(1)"]["semantic"]["modality"] == "requirement"      # (1)P
    assert s["SAMPLE-EC5#2.4(2)"]["semantic"]["ndp"] is True
    assert s["SAMPLE-EC5#2.4(2)"]["semantic"]["modality"] == "permission"
    assert s["SAMPLE-EC5#6.1.2(3)"]["semantic"]["modality"] == "recommendation"
    assert s["SAMPLE-EC5#2.4(2):note1"]["semantic"]["normative"] is False
    assert s["SAMPLE-EC5#B.2(1)"]["semantic"]["normative"] is False            # informative annex
    assert "SAMPLE-EC5#3.1(1)" in s["SAMPLE-EC5#6.1.2(2)"]["semantic"]["xrefs"]


def test_l06_provenance(pkg: Package) -> None:
    for c in pkg.clauses.values():
        assert c["block_hashes"] and c["anchor"]["line"] >= 1


def test_g01_retrieval_exact_and_bm25(pkg: Package) -> None:
    assert pkg.retrieve("SAMPLE-EC5#2.4(2)")[0]["score"] == "exact"
    top = pkg.retrieve("Teilsicherheitsbeiwert Brettschichtholz γM")[0]
    assert top["clause_id"].startswith("SAMPLE-EC5#2.4")
    assert pkg.retrieve("Wärmebrücke Fensteranschluss") == []                  # no source


def test_g02_claim_pass(pkg: Package) -> None:
    d = check_claim(pkg, "Für Brettschichtholz darf γM = 1,25 angesetzt werden.", ["SAMPLE-EC5#2.4(2)"])
    assert d.status == "PASS", d.reasons


@pytest.mark.parametrize("claim,cite,reason", [
    ("γM = 1,25", [], "G1_NO_SOURCE"),
    ("γM = 1,25", ["SAMPLE-EC5#9.9(9)"], "G2_UNKNOWN_CLAUSE"),
    ("Höherer Wert bei geringer Überwachung", ["SAMPLE-EC5#2.4(2):note1"], "G3_INFORMATIVE_SOURCE_ONLY"),
    ("Für Brettschichtholz darf γM = 1,30 angesetzt werden.", ["SAMPLE-EC5#2.4(2)"], "G4_NUMBER_NOT_IN_SOURCE"),
    ("Stahlträger brauchen Brandschutzanstrich.", ["SAMPLE-EC5#2.4(2)"], "G6_LOW_SUPPORT"),
])
def test_g03_claim_block(pkg: Package, claim: str, cite: list[str], reason: str) -> None:
    d = check_claim(pkg, claim, cite)
    assert d.status == "BLOCK" and any(r.startswith(reason) for r in d.reasons), d.reasons


def test_g04_policy_and_failclosed(tmp_path: Path, pkg: Package) -> None:
    assert "G5_POLICY_DENY:git" in check_claim(pkg, "γM = 1,25", ["SAMPLE-EC5#2.4(2)"], target="git").reasons
    unk = Package(ingest(FIX, DOC, tmp_path / "u"))                             # unknown -> restricted
    assert unk.manifest["classification"] == "restricted"


def test_g05_governance_decision_mismatch(tmp_path: Path) -> None:
    dec = tmp_path / "d.json"
    dec.write_text(json.dumps({"source": {"sha256": "0" * 64}, "classification": "public"}))
    with pytest.raises(GovernanceError):
        ingest(FIX, DOC, tmp_path / "p", decision=dec)
    assert main(["ingest", str(FIX), "--doc-id", DOC, "--out", str(tmp_path / "c"), "--decision", str(dec)]) == 11


def test_g06_pdf_path(tmp_path: Path) -> None:
    pytest.importorskip("pypdf")
    canvas = pytest.importorskip("reportlab.pdfgen.canvas")
    pdf = tmp_path / "s.pdf"
    c = canvas.Canvas(str(pdf))
    for i, line in enumerate(["6.1.2 Biegefestigkeit", "(1) Der Wert muss mit kmod bestimmt werden."]):
        c.drawString(72, 750 - 20 * i, line)
    c.save()
    p = Package(ingest(pdf, "PDF-T", tmp_path / "pp", classification="public"))
    assert "PDF-T#6.1.2(1)" in p.clauses and p.clauses["PDF-T#6.1.2(1)"]["anchor"]["page"] == 1


def test_l07_symbols_and_heading_not_evidence(pkg: Package) -> None:
    sym = pkg.clauses["SAMPLE-EC5#6.1.2(1):eq(6.1)"]["semantic"]["symbols"]
    assert sym == ["f_m,d", "f_m,k", "kmod", "γM"]
    assert pkg.clauses["SAMPLE-EC5#2.4(2):note1"]["semantic"]["symbols"] == []    # no word noise
    d = check_claim(pkg, "Teilsicherheitsbeiwerte", ["SAMPLE-EC5#2.4"])
    assert "G3_INFORMATIVE_SOURCE_ONLY" in d.reasons


# --- hardening on real-norm failure modes (generated fixtures, no norm text) ---
from tools.nexus_l1.evaluate import evaluate, is_hit, section_of  # noqa: E402
from tools.nexus_l1.preparse import QualityError, clean_pages  # noqa: E402

BODY = "Die Bemessung erfolgt nach den Regeln und der Nachweis ist für die Bauteile zu führen und es gilt die Tabelle."


def test_h01_repeated_lines_removed() -> None:
    pages = [f"Lizenznehmer Muster GmbH Musterstraße 1\n{i}.1 Abschnitt\n{BODY} Seite {i}." for i in range(1, 6)]
    out, q = clean_pages(pages)
    assert q.removed_repeated_lines == 5
    assert all("Lizenznehmer" not in p for p in out)


def test_h02_garbled_pdf_raises_quality_error(tmp_path: Path) -> None:
    junk = " ".join(f"x{i}q zr{i}k" for i in range(40))
    src = tmp_path / "garbled.md"
    src.write_text("\f".join([junk] * 4), encoding="utf-8")
    with pytest.raises(QualityError):
        preparse(src)
    assert main(["ingest", str(src), "--doc-id", "G", "--out", str(tmp_path / "o"),
                 "--classification", "internal"]) == 13


def test_h03_evaluator_section_matching(pkg: Package) -> None:
    assert section_of("D#6.2.2(1):eq(6.2)") == "6.2.2"
    assert is_hit("6.2.2", "6.2") and not is_hit("6.20", "6.2")
    gold = [{"id": "q1", "doc_id": DOC, "query": "SAMPLE-EC5#6.1.2(1)", "expected_section": "6.1.2"}]
    res = evaluate(pkg, gold, k=5)
    assert res["recall_at_k"] == 1.0 and res["mrr"] == 1.0
