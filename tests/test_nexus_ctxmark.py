"""Feste Tests; die ersten sechs sichern die Befunde des Blind-Reviews vom 16.12.2026 ab."""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import nexus_ctxmark as c  # noqa: E402


def mk(tmp, **files):
    out = []
    for name, text in files.items():
        p = tmp / f"{name}.md"; p.write_bytes(text.encode("utf-8")); out.append(p)
    return out

TAB = "# T\n" + "".join(f"| {i*1.2345:.4f} | {i*7.77:.2f} | {i}/{i+3} |\n" for i in range(900))


def test_1_fallback_ist_obergrenze(monkeypatch):
    real = c.tokens(TAB); monkeypatch.setattr(c, "_ENC", None)
    assert c.tokens(TAB) >= real


def test_2_plan_zaehlt_ausgabe(tmp_path):
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a="# a\n" * 300))
    for r in c.plan(s, 1000):
        assert c.tokens("".join(c.render(i, c.load(s, i)) for i in r["ids"])) <= 600


def test_3_anker(tmp_path, monkeypatch):
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a="# A\nfmk=24\n"))
    monkeypatch.setenv("NEXUS_CTX_ANCHOR", c.sha((s / "manifest.json").read_bytes()))
    assert "24" in c.load(s, "d1.s1")
    (s / "manifest.json").write_bytes((s / "manifest.json").read_bytes() + b" ")
    with pytest.raises(c.StoreError): c.load(s, "d1.s1")


def test_4_index_tok_manipuliert(tmp_path):
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a=TAB))
    i = s / "index.jsonl"; rows = [json.loads(x) for x in i.read_text().splitlines()]
    i.write_text("".join(json.dumps({**r, "tok": 1}) + "\n" for r in rows))
    with pytest.raises(c.StoreError): c.plan(s, 200)


def test_5_leer_und_fehlend(tmp_path):
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a="# A\n", leer=""))
    assert list(c.verify(s).values()) == [True, True]
    (s / "index.jsonl").write_text("")
    with pytest.raises(c.StoreError): c.verify(s)


def test_6_dateiname_und_abbruch(tmp_path):
    p = tmp_path / "x y.md"; p.write_text("# A\n"); s = tmp_path / "s"
    c.ingest(s, [p]); assert all(c.verify(s).values())
    bad = tmp_path / "bad.md"; bad.write_bytes(b"\xff\xfe"); t = tmp_path / "t"
    with pytest.raises(UnicodeDecodeError): c.ingest(t, [bad])
    assert not t.exists()


def test_rundlauf_zufall(tmp_path):
    rnd = random.Random(1); ab = ["# ", "\n", "\r\n", "\r", "```\n", "ä", "γM", "| 1,5 |", " ", "﻿", "x "]
    files = mk(tmp_path, **{f"f{i}": "".join(rnd.choices(ab, k=rnd.randint(0, 80))) for i in range(200)})
    s = tmp_path / "s"; c.ingest(s, files, max_tok=7); assert all(c.verify(s).values())


def test_block_manipuliert_und_unbekannt(tmp_path):
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a="# A\nq=5,0\n"))
    with pytest.raises(c.StoreError): c.load(s, "../x")
    (s / "blocks/d1.s1.md").write_text("# A\nq=6,0\n")
    with pytest.raises(c.StoreError): c.load(s, "d1.s1")
