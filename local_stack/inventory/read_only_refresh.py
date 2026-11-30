"""NEXUS independent read-only workstation inventory agent (stdlib only).

Sources: local mounted directories. No cloud credentials, writes to source,
MCP commands or shared SQLite files. Each host owns its own SQLite snapshot.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import pathlib
import socket
import sqlite3
import sys
import time
from datetime import datetime, timezone

SCHEMA = 1

def utc():
    return datetime.now(timezone.utc).isoformat()

def hostname():
    return socket.gethostname()

def open_db(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path), timeout=15)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=15000")
    con.executescript("""
      CREATE TABLE IF NOT EXISTS sources (
        source_id TEXT PRIMARY KEY, path TEXT NOT NULL, kind TEXT NOT NULL,
        status TEXT NOT NULL, checked_at TEXT NOT NULL, error TEXT);
      CREATE TABLE IF NOT EXISTS items (
        source_id TEXT NOT NULL, relative_path TEXT NOT NULL,
        size_bytes INTEGER NOT NULL, mtime_ns INTEGER NOT NULL,
        observed_at TEXT NOT NULL,
        PRIMARY KEY (source_id, relative_path));
      CREATE TABLE IF NOT EXISTS runs (
        run_id TEXT PRIMARY KEY, host TEXT NOT NULL, started_at TEXT NOT NULL,
        finished_at TEXT, status TEXT NOT NULL, sources INTEGER DEFAULT 0,
        items INTEGER DEFAULT 0, errors INTEGER DEFAULT 0);
    """)
    return con

def source_id(path):
    return hashlib.sha256(str(path).casefold().encode("utf-8")).hexdigest()[:20]

def scan(con, root, run_time, max_files):
    sid = source_id(root)
    kind = "directory"
    if not root.is_dir():
        con.execute("INSERT OR REPLACE INTO sources VALUES (?,?,?,?,?,?)",
                    (sid, str(root), kind, "UNAVAILABLE", run_time, "not mounted or inaccessible"))
        return 0, 1
    seen = set()
    count = 0
    errors = 0
    def walk_error(exc):
        nonlocal errors
        errors += 1
    try:
        for base, dirs, files in os.walk(root, onerror=walk_error, followlinks=False):
            dirs[:] = [d for d in dirs if not pathlib.Path(base, d).is_symlink()]
            for name in files:
                file = pathlib.Path(base, name)
                if file.is_symlink():
                    continue
                try:
                    stat = file.stat()
                    rel = file.relative_to(root).as_posix()
                    con.execute("INSERT INTO items VALUES (?,?,?,?,?) ON CONFLICT(source_id,relative_path) DO UPDATE SET size_bytes=excluded.size_bytes, mtime_ns=excluded.mtime_ns, observed_at=excluded.observed_at",
                                (sid, rel, stat.st_size, stat.st_mtime_ns, run_time))
                    seen.add(rel)
                    count += 1
                    if count >= max_files:
                        raise OverflowError("max-files exceeded; refusing partial prune")
                except (OSError, ValueError):
                    errors += 1
        if errors == 0:
            con.execute("DELETE FROM items WHERE source_id=? AND observed_at<>?", (sid, run_time))
        status = "OK" if errors == 0 else "PARTIAL"
        error = None if errors == 0 else f"{errors} filesystem errors; stale items retained"
    except OverflowError as exc:
        status, error, errors = "PARTIAL", str(exc), errors + 1
    con.execute("INSERT OR REPLACE INTO sources VALUES (?,?,?,?,?,?)",
                (sid, str(root), kind, status, run_time, error))
    return count, errors

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True, type=pathlib.Path)
    p.add_argument("--once", action="store_true")
    p.add_argument("--interval", type=int, default=900)
    args = p.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8-sig"))
    if cfg.get("mode") != "read_only":
        p.error("config mode must be read_only")
    db = pathlib.Path(os.path.expandvars(cfg["database"])).expanduser().resolve()
    sources = [pathlib.Path(os.path.expandvars(x)).expanduser() for x in cfg["sources"]]
    max_files = int(cfg.get("max_files_per_source", 100000))
    if not 1 <= max_files <= 1000000 or args.interval < 30:
        p.error("invalid limits")
    for root in sources:
        if root.resolve() == db or db.is_relative_to(root.resolve()):
            p.error("database must not reside in a scanned source tree")
    while True:
        start = utc()
        run_id = f"{hostname()}-{time.time_ns()}"
        total = errors = 0
        with open_db(db) as con:
            con.execute("INSERT INTO runs(run_id,host,started_at,status) VALUES(?,?,?,?)",
                        (run_id, hostname(), start, "RUNNING"))
            for root in sources:
                n, e = scan(con, root, start, max_files)
                total += n
                errors += e
            con.execute("UPDATE runs SET finished_at=?, status=?, sources=?, items=?, errors=? WHERE run_id=?",
                        (utc(), "OK" if not errors else "PARTIAL", len(sources), total, errors, run_id))
        print(json.dumps({"run_id":run_id,"host":hostname(),"items":total,"errors":errors,"db":str(db)}, ensure_ascii=False), flush=True)
        if args.once:
            return 0 if errors == 0 else 2
        time.sleep(args.interval)

if __name__ == "__main__":
    sys.exit(main())
