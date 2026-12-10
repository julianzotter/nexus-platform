"""OIB-like layout tests. All examples are synthetic."""
from collections import Counter
from pathlib import Path

import pytest

from tools.nexus_l1 import preparse as pp
from tools.nexus_l1.gate import Package
from tools.nexus_l1.pipeline import ingest
from tools.nexus_l1.structured import structure


def parsed(tmp_path, text):
    f = tmp_path / "sample.md"
    f.write_text(text, encoding="utf-8")
    blocks = pp.preparse(f)
    clauses = structure(blocks, "DEMO")
    assert Counter(b.block_hash for b in blocks) == Counter(h for c in clauses for h in c.block_hashes)
    assert len({c.clause_id for c in clauses}) == len(clauses)
    return {c.clause_id: c for c in clauses}


def test_numeric_rows_do_not_replace_real_headings(tmp_path):
    c = parsed(tmp_path, "1 Geltungsbereich\n2 Bauteile\nTabelle 1 Beispiele\n1 Decke A\n2 Wand B\n3 Nachweise")
    assert c["DEMO#1"].text == "1 Geltungsbereich"
    assert c["DEMO#2"].text == "2 Bauteile"
    assert c["DEMO#3"].heading_path == ["3 Nachweise"]
    assert [b.text for b in c.values() if b.kind == "table"][1:] == ["1 Decke A", "2 Wand B"]


def test_table_ends_at_true_body_clause(tmp_path):
    c = parsed(tmp_path, "2.1 Aufbau\nTabelle 1 Beispiele\n1 Decke A\n2 Wand B\n2.2 Die Platte muss aufliegen.")
    assert set(x.section for x in c.values()) == {"2.1", "2.2"}
    assert c["DEMO#2.2"].kind == "paragraph"


def test_letter_suffix_and_separate_row_lookup(tmp_path):
    src = tmp_path / "demo.txt"
    src.write_text("3 Beispiele\nTabelle 1a: A\n1 Zelle X\nTabelle 1b: B\n1 Zelle Y\n4 Ende", encoding="utf-8")
    p = Package(ingest(src, "DEMO", tmp_path / "out"))
    for letter, item in (("a", "X"), ("b", "Y")):
        tid = f"DEMO#3:tab(1{letter})"
        assert tid in p.clauses
        row = next(k for k, v in p.clauses.items() if v["text"] == f"1 Zelle {item}")
        assert row.startswith(tid + ":")
        assert p.retrieve(row)[0]["clause_id"] == row
        assert p.retrieve(row)[0]["score"] == "exact"


def test_following_paragraph_annex_and_markdown_boundary(tmp_path):
    c = parsed(tmp_path, "3 Abschnitt\nTabelle 1 Test\n1 Beispiel\n(1) Der Text gilt.\n"
                         "Tabelle 2 Test\n## 4 Ende\nAnhang B Test\nB.1 Daten")
    assert c["DEMO#3(1)"].kind == "paragraph"
    assert c["DEMO#4"].kind == "heading"
    assert c["DEMO#B.1"].kind == "heading"


def test_tagged_pdf_caption_after_rows_and_continuation(tmp_path, monkeypatch):
    # A PDF content stream can emit its visible caption after the table cells.
    pages = ["2 Abschnitt", "1 Test A\n2 Test B\nTabelle 2a: Typen",
             "Kopfzeile\n3 Test C\n(1) Zuordnung", "3 Ende"]

    def fake_pages(path, table_pages=None):
        if table_pages is not None:
            table_pages.update({2, 3})
        return pages

    monkeypatch.setattr(pp, "_pdf_pages", fake_pages)
    blocks = pp.preparse(Path("synthetic.pdf"))
    result = structure(blocks, "DEMO")
    assert Counter(b.block_hash for b in blocks) == Counter(h for c in result for h in c.block_hashes)
    assert [c.section for c in result if c.kind == "heading"] == ["2", "3"]
    assert next(c for c in result if c.clause_id == "DEMO#TABLES:tab(2a)").text.startswith("Tabelle 2a:")
    for c in result:
        if c.anchor["page"] in (2, 3):
            assert c.kind == "table" and ":tab(2a)" in c.clause_id
    assert next(c for c in result if c.text == "3 Test C").anchor["page"] == 3


def test_real_pdf_tags_and_mixed_page(tmp_path):
    pytest.importorskip("pypdf")
    canvas = pytest.importorskip("reportlab.pdfgen.canvas")
    path = tmp_path / "tagged.pdf"
    pdf = canvas.Canvas(str(path))

    def mark(y, tag, value):
        pdf.addLiteral(f"/{tag} BMC")
        pdf.drawString(40, y, value)
        pdf.addLiteral("EMC")

    mark(760, "P", "Tabelle 1a: Beispiel")
    mark(730, "TD", "1 Zelleninhalt")
    mark(700, "TD", "2 Textprobe")
    pdf.showPage()
    mark(760, "TD", "3 Messpunkt")
    mark(730, "TD", "4 Pruefpunkt")
    pdf.showPage()
    mark(760, "H1", "5 Nachweis")
    mark(730, "TD", "Andere Daten")
    mark(700, "TD", "Weitere Daten")
    pdf.save()
    blocks = pp.preparse(path)
    assert {b.page for b in blocks if b.table_label == "1a"} == {1, 2}
    assert all(b.table_label is None for b in blocks if b.page == 3)
    p = Package(ingest(path, "SAMPLE", tmp_path / "out"))
    assert p.clauses["SAMPLE#5"]["section"] == "5"
    assert p.clauses["SAMPLE#5"]["text"].startswith("5 Nachweis")
    assert p.bm25["n"] == 3  # two table pages, one narrative section
    cid = "SAMPLE#TABLES:tab(1a):part3"
    assert p.retrieve(cid)[0]["anchor"]["page"] == 2
    assert p.clauses[cid]["text"] == "3 Messpunkt"


def test_repeated_caption_and_numbered_cells_are_not_watermarks():
    pages = ["Repeated watermark\nTabelle 1b: Werte\n1 Lange Beispielzeile\n" + str(i) for i in range(4)]
    clean, q = pp.clean_pages(pages, {1, 2, 3, 4})
    assert q.removed_repeated_lines == 4
    assert all(s.startswith("Tabelle 1b: Werte\n1 Lange Beispielzeile") for s in clean)


def test_prose_reference_does_not_create_subtable(tmp_path):
    c = parsed(tmp_path, "3.1 Text\nTabelle 1b ist zu beachten.\n3.2 Weiter")
    assert not any(b.kind == "table" for b in c.values())


def test_table_term_retrieval_keeps_values_local(tmp_path):
    from tools.nexus_l1.gate import check_claim

    src = tmp_path / "sample.txt"
    src.write_text("1 System\n2 Bauwerk\n3 Nachweis\n4 Anhang\nTabelle 2a: Muster\n"
                   "1 Deckenfeld 43\n2 Wandfeld 77\n5 Abschluss", encoding="utf-8")
    p = Package(ingest(src, "DEMO", tmp_path / "out"))
    hit = p.retrieve("Deckenfeld")[0]
    assert hit["text"] == "1 Deckenfeld 43"
    assert "G4_NUMBER_NOT_IN_SOURCE:77.0" in check_claim(p, "Deckenfeld 77", [hit["clause_id"]]).reasons
