"""FEM-INDEX Abfrage: Volltextsuche + Seed-Context-Export.

python3 query_fem_index.py <db> search "hermite"
python3 query_fem_index.py <db> seed [domain]   # kompakter MD-Seed für neue Runs
"""
from __future__ import annotations

import sqlite3
import sys


def fts_term(term: str) -> str:
    """Freitext als FTS5-Phrase quoten (Bindestriche etc.); Operatoren AND/OR/NOT bleiben roh."""
    if any(op in term for op in (" AND ", " OR ", " NOT ")):
        return term
    return '"' + term.replace('"', '""') + '"'


def search(con: sqlite3.Connection, term: str) -> list[tuple[str, str, str, str]]:
    """FTS5-Suche, Ranking bm25."""
    sql = ("SELECT s.src_id, s.title, s.url_or_id, s.verified FROM sources_fts f "
           "JOIN sources s ON s.src_id=f.src_id WHERE sources_fts MATCH ? ORDER BY bm25(sources_fts)")
    return list(con.execute(sql, (fts_term(term),)))


def seed(con: sqlite3.Connection, domain: str | None = None) -> str:
    """Seed-Context als MD (#NR, NAME, URL | Status | Planbezug)."""
    sql = "SELECT src_id, title, url_or_id, verified, plan_ref, license_status FROM sources"
    rows = list(con.execute(sql + (" WHERE domain=?" if domain else ""),
                            (domain,) if domain else ()))
    meta = dict(con.execute("SELECT key, value FROM meta"))
    head = [f"# FEM-SEED v{meta['version']} ({meta['retrieved']}) sha={meta['jsonl_sha256'][:12]}"]
    return "\n".join(head + [f"#{r[0]}, {r[1]}, {r[2]} | {r[3]} | {r[4]} | lic={r[5]}" for r in rows])


def main(argv: list[str]) -> None:
    con = sqlite3.connect(argv[1])
    if argv[2] == "search":
        for row in search(con, argv[3]):
            print(" | ".join(row))
    elif argv[2] == "seed":
        print(seed(con, argv[3] if len(argv) > 3 else None))
    con.close()


if __name__ == "__main__":
    main(sys.argv)
