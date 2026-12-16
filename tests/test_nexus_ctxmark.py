"""test_1 bis test_6: Blind-Review v0.1. test_v03_*: ID06-Review v0.2 (beide 16.12.2026)."""
from __future__ import annotations

import json
import os
import random
import subprocess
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


def cli(*args, **env):
    """Echte Kommandozeile, Ausgabe als Bytes (wie umgeleitet unter Windows)."""
    return subprocess.run([sys.executable, c.__file__, *map(str, args)], capture_output=True,
                          env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0", **env})


def test_v03_cli_cp1252_und_zeilenenden(tmp_path):
    text = "# \u03b3M = 1,3\r\n| a |\n"
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, **{"\u03b3": text}))
    out = cli("load", s, "d1.s1")
    assert out.returncode == 0 and out.stdout == c.render("d1.s1", text).encode("utf-8")
    assert cli("verify", s).returncode == 0
    assert cli("find", s, "\u03b3M").stdout.startswith(b"d1.s1\t")


def test_v03_ingest_loescht_nichts_fremdes(tmp_path):
    src = tmp_path / "s.tmp" / "a.md"; src.parent.mkdir(); src.write_text("# A\n")
    c.ingest(tmp_path / "s", [src]); assert src.read_text() == "# A\n"
    with pytest.raises(OSError): c.ingest(tmp_path / "t", [tmp_path / "fehlt.md"])
    assert sorted(p.name for p in tmp_path.iterdir()) == ["s", "s.tmp"]
    with pytest.raises(c.StoreError, match="existiert"): c.ingest(tmp_path / "s", [src])


def test_v03_manifest_ohne_anker(tmp_path, monkeypatch):
    monkeypatch.delenv("NEXUS_CTX_ANCHOR", raising=False)
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a="# A\n", b="# B\n"))
    m = s / "manifest.json"; data = json.loads(m.read_text()); del data["sources"]["d2"]
    m.write_text(json.dumps(data))
    with pytest.raises(c.StoreError, match="Manifest"): c.verify(s)


def test_v03_index_hash_allein(tmp_path):
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a="# A\n"))
    i = s / "index.jsonl"; i.write_text(i.read_text().replace('"title": "A"', '"title": "X"'))
    with pytest.raises(c.StoreError, match="Index"): c.load(s, "d1.s1")


def test_v03_verify_meldet_falsche_quelle(tmp_path):
    """Alle inneren Hashes passen, nur der Quell-Hash nicht: verify muss False und rc=1 liefern."""
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a="# A\n"))
    m = s / "manifest.json"; data = json.loads(m.read_text()); data["sources"]["d1"]["sha256"] = "0" * 64
    raw = json.dumps(data).encode(); m.write_bytes(raw); (s / "manifest.sha256").write_text(c.sha(raw))
    assert list(c.verify(s).values()) == [False] and cli("verify", s).returncode == 1


def test_v03_leerer_anker_blockiert(tmp_path):
    s = tmp_path / "s"; c.ingest(s, mk(tmp_path, a="# A\n"))
    out = cli("load", s, "d1.s1", NEXUS_CTX_ANCHOR="")
    assert out.returncode == 1 and out.stderr.startswith(b"BLOCK")


def test_v03_codeblock_ist_kein_titel():
    assert [t for t, _ in c.split_sections("# A\n```\n# kein Titel\n```\n")] == ["A"]
