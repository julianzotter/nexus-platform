"""Lokaler NEXUS-Quellenindex. Python 3.10+ mit SQLite FTS5.

python build_index.py --db Quellen.sqlite
python build_index.py --db Quellen.sqlite --search "FEM" --priority P0
python build_index.py --db Quellen.sqlite --search Q090
Der Aufbau legt eine neue Datei an. Zum Aktualisieren einen neuen Namen wählen.
"""
import argparse
import csv
import re
import sqlite3
from contextlib import closing
from pathlib import Path

FIELDS = ["nr", "priority", "area", "title", "state", "use", "url"]
PRIORITIES = ("P0", "P1", "P2")


def build(csv_path: Path, db: Path) -> int:
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, []) != FIELDS:
            raise ValueError("Unerwartete Spalten")
        rows = list(reader)
    if not rows:
        raise ValueError("Keine Einträge")
    for i, row in enumerate(rows, 1):
        if (len(row) != len(FIELDS) or row[0] != f"Q{i:03d}"
                or row[1] not in PRIORITIES or not all(row[:6])):
            raise ValueError(f"Ungültige Quelle an Position {i}")
    db.touch(exist_ok=False)
    try:
        with closing(sqlite3.connect(db)) as conn, conn:
            conn.execute("""CREATE TABLE sources(
                nr TEXT PRIMARY KEY, priority TEXT, area TEXT, title TEXT,
                state TEXT, "use" TEXT, url TEXT)""")
            conn.executemany("INSERT INTO sources VALUES (?,?,?,?,?,?,?)", rows)
            conn.execute("""CREATE VIRTUAL TABLE search USING fts5(
                nr, area, title, state, "use", content='sources', content_rowid='rowid',
                tokenize='unicode61 remove_diacritics 2')""")
            conn.execute("INSERT INTO search(search) VALUES ('rebuild')")
            conn.execute("INSERT INTO search(search, rank) VALUES ('integrity-check', 1)")
            if conn.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                raise ValueError("SQLite-Prüfung fehlgeschlagen")
    except BaseException:
        db.unlink(missing_ok=True)
        raise
    return len(rows)


def find(db: Path, query: str, priority: str | None):
    terms = re.findall(r"[^\W_]+", query)
    if not 1 <= len(terms) <= 32:
        raise ValueError("Bitte 1 bis 32 Suchwörter angeben.")
    expression = " AND ".join(f'"{word}"' for word in terms)
    sql = """SELECT sources.* FROM search JOIN sources ON sources.rowid = search.rowid
             WHERE search MATCH ? AND (? IS NULL OR priority = ?)
             ORDER BY priority, rank, sources.nr"""
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        return conn.execute(sql, (expression, priority, priority)).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", type=Path, default=Path(__file__).with_name("Quellen.csv"))
    parser.add_argument("--db", type=Path, default=Path("Quellen.sqlite"))
    parser.add_argument("--search", help="Alle Wörter müssen vorkommen. Auch Q-Nummer möglich.")
    parser.add_argument("--priority", choices=PRIORITIES)
    args = parser.parse_args()
    try:
        if args.search is None:
            if args.priority:
                parser.error("--priority erfordert --search")
            print(f"{build(args.csv, args.db)} Quellen indiziert")
        else:
            hits = find(args.db, args.search, args.priority)
            for row in hits:
                print(" | ".join(row).rstrip(" |"))
            print(f"{len(hits)} Treffer")
    except (OSError, csv.Error, ValueError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
