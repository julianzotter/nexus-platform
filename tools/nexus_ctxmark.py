#!/usr/bin/env python3
"""nexus_ctxmark - verlustfreie Kontext-Auslagerung mit typisierten Zeigern.

Status: PROTOTYP / KANDIDAT (keine Freigabe). Autor: ID06 (claude-opus-5-5).
Idee: Context Bookmarking (arXiv:2612.12493), hier auf Dateien und getrennte Runs uebertragen.
Nur Standardbibliothek; tiktoken optional fuer die Token-Schaetzung.

  ingest STORE DATEI...          Dateien zerlegen, auslagern, hashen
  find   STORE BEGRIFF...        exakte Stichwortsuche -> Zeiger
  load   STORE ZEIGER...         Originaltext, Hash-geprueft (fail-closed)
  plan   STORE BUDGET [ZEIGER..] Runs packen, die sicher ins Budget passen
  verify STORE                   alle Quellen byte-genau rekonstruieren, Anker ausgeben

Anker: Umgebungsvariable NEXUS_CTX_ANCHOR = SHA-256 von manifest.json (steht im Checkpoint).
Ist sie gesetzt, blockiert jede Abweichung. Ohne Anker schuetzt der Store nur gegen
versehentliche Aenderungen, nicht gegen eine koordinierte Faelschung.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

MAX_TOK = 1500          # Zielgroesse eines Blocks

try:
    import tiktoken
    _ENC = tiktoken.get_encoding("o200k_base")
    METHOD = "o200k_base"
except Exception:  # offline oder nicht installiert
    _ENC = None
    METHOD = "bytes_upper_bound"


class StoreError(RuntimeError):
    """Fail-closed: unbekannter Zeiger, Hash-Abweichung oder Budget-Verletzung."""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def tokens(text: str) -> int:
    """o200k_base, sonst 1 Token je Byte (echte Obergrenze; Bytes/3,3 unterschaetzt Tabellen)."""
    if _ENC is None:
        return len(text.encode("utf-8"))
    return len(_ENC.encode(text, disallowed_special=()))


def render(pid: str, body: str) -> str:
    """Genau das, was im Kontext landet - Grundlage fuer Ausgabe UND Budget."""
    return f"<!-- {pid} -->\n{body}\n"


def split_sections(text: str) -> list[tuple[str, str]]:
    """An Markdown-Ueberschriften trennen. Verkettung der Teile == Original."""
    parts: list[tuple[str, str]] = []
    path: dict[int, str] = {}
    title, buf, fenced = "(Anfang)", [], False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            fenced = not fenced                      # '#' in Codebloecken ist kein Titel
        head = None if fenced else re.match(r"(#{1,6})\s+(.+)", line)
        if head:
            if buf:
                parts.append((title, "".join(buf)))
            level = len(head.group(1))
            path = {k: v for k, v in path.items() if k < level}
            path[level] = head.group(2).strip()
            title, buf = " > ".join(path[k] for k in sorted(path)), []
        buf.append(line)
    if buf:
        parts.append((title, "".join(buf)))
    return parts


def pack_lines(body: str, max_tok: int) -> list[str]:
    """Zu grosse Abschnitte an Zeilengrenzen teilen (Tabellenzeilen bleiben ganz)."""
    if tokens(body) <= max_tok:
        return [body]
    out, buf, used = [], [], 0
    for line in body.splitlines(keepends=True):
        cost = tokens(line)
        if buf and used + cost > max_tok:
            out.append("".join(buf))
            buf, used = [], 0
        buf.append(line)
        used += cost
    if buf:
        out.append("".join(buf))
    return out


def read_index(store: Path) -> list[dict]:
    """Index nur liefern, wenn Manifest, Anker, Index-Hash und Blockzahlen stimmen."""
    if not (store / "manifest.json").exists():
        raise StoreError(f"kein Store in {store}")
    raw = (store / "manifest.json").read_bytes()
    anchor = os.environ.get("NEXUS_CTX_ANCHOR")
    if anchor is not None and sha(raw) != anchor.strip():      # leerer Anker blockiert
        raise StoreError("Manifest passt nicht zum Anker aus dem Checkpoint")
    if not (store / "manifest.sha256").exists() or \
            (store / "manifest.sha256").read_text(encoding="ascii").strip() != sha(raw):
        raise StoreError("Manifest wurde veraendert")
    manifest, index = json.loads(raw), (store / "index.jsonl").read_bytes()
    if sha(index) != manifest["index_sha256"]:
        raise StoreError("Index wurde veraendert")
    rows = [json.loads(row) for row in index.decode("ascii").split("\n") if row]
    for doc, meta in manifest["sources"].items():
        if sum(r["id"].split(".")[0] == doc for r in rows) != meta["blocks"]:
            raise StoreError(f"Blockzahl von {doc} stimmt nicht")
    return rows


def ingest(store: Path, files: list[Path], max_tok: int = MAX_TOK) -> list[dict]:
    """Dateien auslagern. Erst in einem eigenen Temp-Ordner bauen, dann umbenennen (nie halbfertig)."""
    if store.exists():
        raise StoreError("Store existiert bereits (append-only: neuen Store anlegen)")
    if not files:
        raise StoreError("keine Quelldateien")
    store.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=store.name + ".", dir=store.parent))
    try:
        rows = write_store(tmp, files, max_tok)
        tmp.rename(store)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)     # nur das eben selbst angelegte Verzeichnis
        raise
    return rows


def write_store(tmp: Path, files: list[Path], max_tok: int) -> list[dict]:
    """Bloecke, Index und Manifest in ein leeres Verzeichnis schreiben."""
    (tmp / "blocks").mkdir()
    rows: list[dict] = []
    sources: dict[str, dict] = {}
    for d, file in enumerate(files, 1):
        raw = file.read_bytes()
        pieces = [(t, p) for t, body in split_sections(raw.decode("utf-8"))
                  for p in pack_lines(body, max_tok)] or [("(leer)", "")]
        sources[f"d{d}"] = {"src": file.name, "sha256": sha(raw), "blocks": len(pieces)}
        for s, (title, body) in enumerate(pieces, 1):
            data, pid = body.encode("utf-8"), f"d{d}.s{s}"
            (tmp / "blocks" / f"{pid}.md").write_bytes(data)
            rows.append({"id": pid, "src": file.name, "title": title,
                         "tok": tokens(render(pid, body)), "sha256": sha(data)})
    index = "".join(json.dumps(r) + "\n" for r in rows).encode("ascii")
    (tmp / "index.jsonl").write_bytes(index)
    manifest = json.dumps({"version": "0.3", "token_method": METHOD, "index_sha256": sha(index),
                           "sources": sources}, indent=1).encode("ascii")
    (tmp / "manifest.json").write_bytes(manifest)
    (tmp / "manifest.sha256").write_text(sha(manifest), encoding="ascii")
    return rows


def read_block(store: Path, row: dict) -> str:
    data = (store / "blocks" / f"{row['id']}.md").read_bytes()
    if sha(data) != row["sha256"]:
        raise StoreError(f"Hash-Abweichung bei {row['id']}")
    return data.decode("utf-8")


def load(store: Path, pid: str) -> str:
    """Original zu einem Zeiger. Unbekannt oder veraendert -> Abbruch."""
    row = next((r for r in read_index(store) if r["id"] == pid), None)
    if row is None:
        raise StoreError(f"unbekannter Zeiger {pid}")
    return read_block(store, row)


def find(store: Path, terms: list[str], limit: int = 5) -> list[dict]:
    """Bloecke, die ALLE Begriffe enthalten; Titel-Treffer zuerst, dann kleinere Bloecke."""
    hits = []
    for row in read_index(store):
        body, title = read_block(store, row).casefold(), row["title"].casefold()
        if all(t.casefold() in body for t in terms):
            in_title = sum(t.casefold() in title for t in terms)
            hits.append((-in_title, row["tok"], row))
    return [h[2] for h in sorted(hits, key=lambda h: (h[0], h[1]))[:limit]]


def plan(store: Path, budget: int, ids: list[str] | None = None, reserve: float = 0.4) -> list[dict]:
    """Reihenfolgetreu packen; nutzbar sind (1-reserve)*Budget (TOC: 60-%-Schwelle)."""
    rows = {r["id"]: r for r in read_index(store)}
    usable, runs, cur, used = int(budget * (1 - reserve)), [], [], 0
    for pid in ids or list(rows):
        if pid not in rows:
            raise StoreError(f"unbekannter Zeiger {pid}")
        cost = tokens(render(pid, read_block(store, rows[pid])))   # neu zaehlen, nicht glauben
        if cost > usable:
            raise StoreError(f"{pid} ({cost} Tok) passt nicht in {usable} Tok: feiner zerlegen")
        if used + cost > usable:
            runs.append({"run": len(runs) + 1, "tok": used, "ids": cur})
            cur, used = [], 0
        cur.append(pid)
        used += cost
    if cur:
        runs.append({"run": len(runs) + 1, "tok": used, "ids": cur})
    return runs


def verify(store: Path) -> dict[str, bool]:
    """Jede Quelle aus ihren Bloecken zusammensetzen und gegen den Quell-Hash pruefen."""
    rows = read_index(store)
    sources = json.loads((store / "manifest.json").read_bytes())["sources"]
    result = {}
    for doc, meta in sources.items():
        body = "".join(read_block(store, r) for r in rows if r["id"].split(".")[0] == doc)
        result[f"{doc} {meta['src']}"] = sha(body.encode("utf-8")) == meta["sha256"]
    return result


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):            # Windows: cp1252 und CRLF vermeiden
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="\n")
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, store, rest = argv[0], Path(argv[1]), argv[2:]
    try:
        if cmd == "ingest":
            rows = ingest(store, [Path(f) for f in rest])
            print(f"{len(rows)} Bloecke, {sum(r['tok'] for r in rows)} Tok ausgelagert")
        elif cmd == "find":
            for r in find(store, rest):
                print(f"{r['id']}\t{r['tok']} Tok\t{r['src']}\t{r['title']}")
        elif cmd == "load":
            for pid in rest:
                sys.stdout.write(render(pid, load(store, pid)))
        elif cmd == "plan":
            for r in plan(store, int(rest[0]), rest[1:] or None):
                print(json.dumps(r))
        elif cmd == "verify":
            result = verify(store)
            print(json.dumps(result, ensure_ascii=False, indent=1))
            print("anker", sha((store / "manifest.json").read_bytes()))
            return 0 if result and all(result.values()) else 1
        else:
            raise StoreError(f"unbekannter Befehl {cmd}")
    except (StoreError, OSError, ValueError, IndexError) as exc:
        print(f"BLOCK: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
