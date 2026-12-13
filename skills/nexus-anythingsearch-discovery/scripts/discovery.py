"""Local NEXUS metadata sidecar & discovery CLI for JUL environment.

Read-only on AnythingSearch.db and Mount; writes only to isolated discovery home.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import json
import os
import sqlite3
import tempfile
import uuid
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

DEFAULT_HOME = Path.home() / "AppData/Local/NEXUS/Discovery"
DEFAULT_ROOT = Path("G:/Meine Ablage")


def clock() -> str:
    return datetime.datetime.now().astimezone().isoformat()


def find_anythingsearch_db() -> Path:
    paths = list(
        (Path.home() / "AppData/Local/Packages").glob(
            "4789ZeroByte.AnythingSearch_*/LocalCache/Local/AnythingSearch_*/AnythingSearch.db"
        )
    )
    if len(paths) != 1:
        raise RuntimeError(f"Expected exactly one Anything Search database, found {len(paths)}")
    return paths[0]


def connect_ro(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)
    conn.execute("PRAGMA query_only = ON")
    conn.execute("PRAGMA trusted_schema = OFF")
    return conn


@contextlib.contextmanager
def open_anythingsearch_snapshot(db_path: Path, tmp_dir: Path):
    if Path(str(db_path) + "-wal").exists() and not Path(str(db_path) + "-shm").exists():
        raise RuntimeError("Unpaired WAL detected without SHM file")
    copy_path = tmp_dir / "snapshot.sqlite"
    with contextlib.closing(connect_ro(db_path)) as src, contextlib.closing(sqlite3.connect(copy_path)) as dst:
        src.execute("BEGIN")
        src.execute("SELECT count(*) FROM sqlite_master").fetchone()
        src.backup(dst)
    with contextlib.closing(connect_ro(copy_path)) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("AnythingSearch snapshot quick_check failed")
        for table, cols in [("Files", {"Name", "FolderId", "Size", "IsFolder"}), ("Folders", {"Id", "Path"})]:
            actual = {r[1] for r in db.execute(f"PRAGMA table_info({table})")}
            if not cols.issubset(actual):
                raise ValueError(f"Unexpected schema on {table}: {actual}")
        yield db


def scan_mount_tree(root: Path, out_sqlite: Path) -> None:
    root = Path(root)
    conn = sqlite3.connect(out_sqlite)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS nodes (path TEXT, kind TEXT, size INTEGER);
        CREATE TABLE IF NOT EXISTS errors (path TEXT, message TEXT);
        """
    )
    batch: List[Tuple[str, str, Optional[int]]] = []
    err_batch: List[Tuple[str, str]] = []

    def _onerror(err: OSError) -> None:
        err_batch.append((str(getattr(err, "filename", "")), str(err)))

    for dirpath, dirnames, filenames in os.walk(root, onerror=_onerror):
        for d in dirnames:
            batch.append((os.path.join(dirpath, d), "dir", None))
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            try:
                st = os.stat(full)
                batch.append((full, "file", int(st.st_size)))
            except OSError as exc:
                err_batch.append((full, str(exc)))
        if len(batch) >= 5000:
            conn.executemany("INSERT INTO nodes VALUES (?, ?, ?)", batch)
            batch.clear()

    if batch:
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?)", batch)
    if err_batch:
        conn.executemany("INSERT INTO errors VALUES (?, ?)", err_batch)
    conn.commit()
    conn.close()


def compare_mount_with_index(mount: sqlite3.Connection, index: sqlite3.Connection, root: Path) -> Dict[str, int]:
    root_str = str(root).rstrip("\\/") + os.sep
    prefix = root_str.casefold()
    if index.execute("SELECT 1 FROM Files WHERE IsFolder = 0 AND Name IS NULL LIMIT 1").fetchone():
        raise ValueError("Empty file names in index")

    folders = {
        i: p
        for i, p in index.execute("SELECT Id, Path FROM Folders")
        if (p.rstrip("\\/") + os.sep).casefold().startswith(prefix)
    }
    if not folders:
        raise ValueError("Index root absent in AnythingSearch Folders")

    def indexrows() -> Iterable[Tuple[str, Optional[int]]]:
        for folder_id, name, size in index.execute("SELECT FolderId, Name, Size FROM Files WHERE IsFolder = 0"):
            if folder_id in folders:
                if name in ("", ".", "..") or os.path.basename(name) != name:
                    raise ValueError(f"Invalid basename in index: {name!r}")
                yield os.path.join(folders[folder_id], name), size

    def _casefold_cmp(left: str, right: str) -> int:
        a, b = left.casefold(), right.casefold()
        return (a > b) - (a < b)

    mount.create_collation("PYCASEFOLD", _casefold_cmp)
    mount.executescript(
        """
        CREATE TABLE IF NOT EXISTS indexed(path TEXT, size INT);
        CREATE INDEX IF NOT EXISTS node_path ON nodes(path);
        CREATE VIEW IF NOT EXISTS local_files AS
            SELECT path COLLATE PYCASEFOLD AS path, count(*) AS n, min(size) AS bytes
            FROM nodes WHERE kind = 'file' GROUP BY path COLLATE PYCASEFOLD;
        CREATE VIEW IF NOT EXISTS index_files AS
            SELECT path COLLATE PYCASEFOLD AS path, count(*) AS n, min(size) AS bytes
            FROM indexed GROUP BY path COLLATE PYCASEFOLD;
        """
    )
    mount.executemany("INSERT INTO indexed VALUES (?, ?)", indexrows())
    mount.executescript(
        """
        CREATE INDEX IF NOT EXISTS ix ON indexed(path);
        CREATE TABLE IF NOT EXISTS reconciliation AS
        SELECT
            coalesce(l.path, r.path) AS path,
            l.n AS mount_rows,
            r.n AS index_rows,
            l.bytes AS mount_size,
            r.bytes AS index_size,
            CASE
                WHEN l.n > 1 OR r.n > 1 THEN 'AMBIGUOUS'
                WHEN l.n IS NULL THEN 'INDEX_ONLY'
                WHEN r.n IS NULL THEN 'MOUNT_ONLY'
                WHEN r.bytes IS NULL THEN 'SIZE_UNKNOWN'
                WHEN l.bytes <> r.bytes THEN 'SIZE_DIFF'
                ELSE 'PATH_SIZE'
            END AS status
        FROM local_files l
        FULL OUTER JOIN index_files r
          ON l.path = r.path COLLATE PYCASEFOLD;
        CREATE INDEX IF NOT EXISTS rx ON reconciliation(status);
        """
    )
    report = dict(mount.execute("SELECT status, count(*) FROM reconciliation GROUP BY status"))
    if not report.get("PATH_SIZE"):
        raise ValueError("No matching PATH_SIZE files found")
    return report


def write_status_atomic(home: Path, obj: Dict[str, Any]) -> None:
    tmp = home / f"{uuid.uuid4().hex}.tmp"
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, home / "status.json")


def refresh_discovery(home: Path, root: Path, db_path: Path) -> Dict[str, Any]:
    home = home.resolve()
    if home.is_relative_to(root.resolve()) or home == db_path.parent.resolve():
        raise ValueError("Unsafe output directory inside watched root or source DB directory")
    home.mkdir(parents=True, exist_ok=True)
    report: Dict[str, Any] = {
        "started": clock(),
        "state": "RUNNING",
        "run": uuid.uuid4().hex,
        "root": str(root),
        "release_gate": "NO_RELEASE_GO",
    }
    write_status_atomic(home, report)

    try:
        with tempfile.TemporaryDirectory(dir=home) as t:
            tmp = Path(t)
            new_db = tmp / "new.sqlite"
            scan_mount_tree(root, new_db)
            with contextlib.closing(sqlite3.connect(new_db)) as m:
                if m.execute("SELECT count(*) FROM errors").fetchone()[0]:
                    raise ValueError("Incomplete mount scan (errors > 0)")
                report["nodes"] = dict(m.execute("SELECT kind, count(*) FROM nodes GROUP BY kind"))
                if not report["nodes"].get("file"):
                    raise ValueError("Empty mount scan (0 files)")
                with open_anythingsearch_snapshot(db_path, tmp) as idx_db:
                    report["observed"] = clock()
                    report["counts"] = compare_mount_with_index(m, idx_db, root)
                m.execute("CREATE TABLE run(id TEXT)")
                m.execute("INSERT INTO run VALUES(?)", (report["run"],))
                m.commit()
                if m.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                    raise ValueError("Cache quick_check failed")
            os.replace(new_db, home / "inventory.sqlite")
        report.update(state="LOCAL_METADATA_ONLY", finished=clock())
        write_status_atomic(home, report)
        return report
    except Exception as exc:
        report.update(state="FAILED", failure=type(exc).__name__, error=str(exc), finished=clock())
        write_status_atomic(home, report)
        raise


def find_in_discovery(home: Path, name: str) -> Dict[str, Any]:
    if not name or Path(name).name != name:
        raise ValueError("Exact basename required (no path separators)")
    status_obj = json.loads((home / "status.json").read_text(encoding="utf-8"))
    if status_obj["state"] != "LOCAL_METADATA_ONLY":
        raise RuntimeError(f"No healthy run available (state={status_obj['state']})")
    with contextlib.closing(connect_ro(home / "inventory.sqlite")) as db:
        if db.execute("SELECT id FROM run").fetchone() != (status_obj["run"],):
            raise RuntimeError("Run ID mismatch between status.json and inventory.sqlite")
        matches = [
            (p, status)
            for p, status in db.execute("SELECT path, status FROM reconciliation")
            if os.path.basename(p).casefold() == name.casefold()
        ]
        return {"observed": status_obj["observed"], "matches": matches}


def main() -> int:
    parser = argparse.ArgumentParser(description="NEXUS Local Discovery Sidecar (JUL)")
    parser.add_argument("action", choices=["refresh", "find", "status"])
    parser.add_argument("name", nargs="?")
    parser.add_argument("--home", default=str(DEFAULT_HOME))
    parser.add_argument("--root", default=str(DEFAULT_ROOT))
    parser.add_argument("--db", default=None)
    args = parser.parse_args()

    home_path = Path(args.home)
    if args.action == "refresh":
        db_p = Path(args.db) if args.db else find_anythingsearch_db()
        res = refresh_discovery(home_path, Path(args.root), db_p)
    elif args.action == "find":
        res = find_in_discovery(home_path, args.name or "")
    else:
        res = json.loads((home_path / "status.json").read_text(encoding="utf-8"))
    print(json.dumps(res, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
