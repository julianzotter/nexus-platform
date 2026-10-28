"""SQLite-Kern: Quellen-Register, Hash-IDs, Chunks, FTS5-Suche, Pace-Layer.
Pace-Layer wird aus dem Unterordner abgeleitet: knowledge_base/{fast|medium|slow}/...
"""
from __future__ import annotations

import hashlib
import re
import sqlite3
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "nexus.db"
KB_DIR = ROOT / "knowledge_base"
LAYERS = ("fast", "medium", "slow")

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources(source_id TEXT PRIMARY KEY, path TEXT UNIQUE, sha256 TEXT, layer TEXT, indexed_at TEXT);
CREATE TABLE IF NOT EXISTS chunks(chunk_id TEXT PRIMARY KEY, source_id TEXT, heading TEXT, text TEXT, tags TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(chunk_id UNINDEXED, heading, text, tags);
CREATE TABLE IF NOT EXISTS skills(name TEXT PRIMARY KEY, path TEXT, description TEXT, status TEXT DEFAULT 'pending', approved_by TEXT, approved_at TEXT);
CREATE TABLE IF NOT EXISTS objects(id TEXT PRIMARY KEY, kind TEXT, label TEXT, props TEXT);
CREATE TABLE IF NOT EXISTS relations(src TEXT, rel TEXT, dst TEXT, UNIQUE(src, rel, dst));
CREATE TABLE IF NOT EXISTS evidence_join(object_id TEXT, chunk_id TEXT, level INTEGER, UNIQUE(object_id, chunk_id));
"""

STOP = set("der die das und oder ein eine ist im in zu mit für von auf the a an of to is and for with".split())


def conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    return c


def tokenize(t: str) -> list[str]:
    return [w for w in re.findall(r"[a-zäöüß0-9]{3,}", t.lower()) if w not in STOP]


def chunk_id(source_id: str, text: str) -> str:
    """Hash-ID: gleicher Text => gleiche ID (stabil, dedupliziert)."""
    return f"{source_id}-{hashlib.sha1(text.encode()).hexdigest()[:8]}"


def split_md(text: str, max_chars: int = 900) -> list[tuple[str, str]]:
    """Chunking entlang Überschriften, danach entlang Absätzen."""
    parts, heading, buf = [], "Intro", []
    for line in text.splitlines():
        if re.match(r"^#{1,4} ", line):
            parts.append((heading, "\n".join(buf).strip()))
            heading, buf = line.lstrip("# ").strip(), []
        else:
            buf.append(line)
    parts.append((heading, "\n".join(buf).strip()))
    out = []
    for h, body in parts:
        cur = ""
        for para in re.split(r"\n\s*\n", body):
            if cur and len(cur) + len(para) > max_chars:
                out.append((h, cur.strip()))
                cur = ""
            cur += para + "\n\n"
        if cur.strip():
            out.append((h, cur.strip()))
    return out


def layer_of(path: Path, base: Path) -> str:
    rel = path.relative_to(base).parts
    return rel[0] if rel and rel[0] in LAYERS else "medium"


def index_folder(folder: Path | str = KB_DIR) -> dict:
    folder = Path(folder)
    stats = {"files": 0, "new": 0, "updated": 0, "unchanged": 0, "chunks": 0}
    with conn() as c:
        for f in sorted(folder.rglob("*.md")):
            stats["files"] += 1
            raw = f.read_text("utf-8", errors="ignore")
            sha = hashlib.sha256(raw.encode()).hexdigest()
            sid = hashlib.sha1(str(f.relative_to(folder)).encode()).hexdigest()[:8]
            row = c.execute("SELECT sha256 FROM sources WHERE source_id=?", (sid,)).fetchone()
            if row and row["sha256"] == sha:
                stats["unchanged"] += 1
                continue
            stats["updated" if row else "new"] += 1
            for r in c.execute("SELECT chunk_id FROM chunks WHERE source_id=?", (sid,)).fetchall():
                c.execute("DELETE FROM chunks_fts WHERE chunk_id=?", (r["chunk_id"],))
            c.execute("DELETE FROM chunks WHERE source_id=?", (sid,))
            c.execute(
                "INSERT OR REPLACE INTO sources VALUES(?,?,?,?,?)",
                (sid, str(f.relative_to(folder)).replace("\\", "/"), sha, layer_of(f, folder),
                 datetime.now().isoformat(timespec="seconds")),
            )
            for h, t in split_md(raw):
                cid = chunk_id(sid, t)
                tags = " ".join(w for w, _ in Counter(tokenize(t)).most_common(4))
                c.execute("INSERT OR IGNORE INTO chunks VALUES(?,?,?,?,?)", (cid, sid, h, t, tags))
                c.execute("INSERT INTO chunks_fts VALUES(?,?,?,?)", (cid, h, t, tags))
                stats["chunks"] += 1
    return stats


def search(query: str, k: int = 5) -> list[dict]:
    terms = tokenize(query)
    if not terms:
        return []
    match = " OR ".join(f'"{t}"' for t in terms)
    with conn() as c:
        rows = c.execute(
            """SELECT f.chunk_id, f.heading, snippet(chunks_fts, 2, '**', '**', '…', 14) AS snip,
                      bm25(chunks_fts) AS score, s.path, s.layer
               FROM chunks_fts f JOIN chunks ch ON ch.chunk_id=f.chunk_id
               JOIN sources s ON s.source_id=ch.source_id
               WHERE chunks_fts MATCH ? ORDER BY score LIMIT ?""",
            (match, k),
        ).fetchall()
    return [dict(r) for r in rows]


def inventory() -> list[list]:
    with conn() as c:
        rows = c.execute(
            """SELECT s.source_id, s.path, s.layer, COUNT(ch.chunk_id) n, s.indexed_at
               FROM sources s LEFT JOIN chunks ch ON ch.source_id=s.source_id GROUP BY s.source_id"""
        ).fetchall()
    return [list(r) for r in rows]
