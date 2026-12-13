import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

SECRET_PATTERNS = ("sk-proj-", "credential", "password", "secret", "token")

def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def is_sensitive_name(name: str) -> bool:
    low = name.lower()
    return name.startswith(".") or any(pat in low for pat in SECRET_PATTERNS)

class NexusSSOTDatabase:
    def __init__(self, db_path: Path, schema_path: Optional[Path] = None):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.schema_path = schema_path or (Path(__file__).with_name("schema.sql"))
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.init_schema()

    def init_schema(self) -> None:
        sql = self.schema_path.read_text(encoding="utf-8")
        self.conn.executescript(sql)
        self.conn.commit()

    def integrity_check(self) -> bool:
        row = self.conn.execute("PRAGMA integrity_check").fetchone()
        fk = self.conn.execute("PRAGMA foreign_key_check").fetchall()
        return row is not None and row[0] == "ok" and len(fk) == 0

    def upsert_artifact(self, record: Dict[str, Any], commit: bool = True) -> str:
        now = utc_now_iso()
        rec = {
            "artifact_id": record["artifact_id"],
            "canonical_name": record["canonical_name"],
            "artifact_type": record.get("artifact_type", "source_doc"),
            "version_label": record.get("version_label"),
            "source_system": record.get("source_system", "local_fs"),
            "local_path": record.get("local_path"),
            "drive_file_id": record.get("drive_file_id"),
            "drive_path": record.get("drive_path"),
            "github_repo": record.get("github_repo"),
            "github_path": record.get("github_path"),
            "size_bytes": record.get("size_bytes"),
            "mtime_utc": record.get("mtime_utc"),
            "sha256_raw": record.get("sha256_raw"),
            "registry_status": record.get("registry_status", "SHADOW_CANDIDATE"),
            "release_gate": "NO_RELEASE_GO",
            "created_at_utc": record.get("created_at_utc", now),
            "updated_at_utc": now,
        }
        self.conn.execute(
            """
            INSERT INTO artifacts (
                artifact_id, canonical_name, artifact_type, version_label, source_system,
                local_path, drive_file_id, drive_path, github_repo, github_path,
                size_bytes, mtime_utc, sha256_raw, registry_status, release_gate,
                created_at_utc, updated_at_utc
            ) VALUES (
                :artifact_id, :canonical_name, :artifact_type, :version_label, :source_system,
                :local_path, :drive_file_id, :drive_path, :github_repo, :github_path,
                :size_bytes, :mtime_utc, :sha256_raw, :registry_status, :release_gate,
                :created_at_utc, :updated_at_utc
            )
            ON CONFLICT(artifact_id) DO UPDATE SET
                canonical_name = excluded.canonical_name,
                artifact_type  = COALESCE(excluded.artifact_type, artifacts.artifact_type),
                version_label  = COALESCE(excluded.version_label, artifacts.version_label),
                local_path     = COALESCE(excluded.local_path, artifacts.local_path),
                drive_file_id  = COALESCE(excluded.drive_file_id, artifacts.drive_file_id),
                drive_path     = COALESCE(excluded.drive_path, artifacts.drive_path),
                github_repo    = COALESCE(excluded.github_repo, artifacts.github_repo),
                github_path    = COALESCE(excluded.github_path, artifacts.github_path),
                size_bytes     = COALESCE(excluded.size_bytes, artifacts.size_bytes),
                mtime_utc      = COALESCE(excluded.mtime_utc, artifacts.mtime_utc),
                sha256_raw     = COALESCE(excluded.sha256_raw, artifacts.sha256_raw),
                registry_status= CASE WHEN artifacts.registry_status = 'CONFLICT_MANUAL_ID01'
                                      THEN artifacts.registry_status
                                      ELSE excluded.registry_status END,
                release_gate   = 'NO_RELEASE_GO',
                updated_at_utc = excluded.updated_at_utc
            """,
            rec,
        )
        if commit:
            self.conn.commit()
        return rec["artifact_id"]

    def resolve_conflict_id01(self, artifact_id: str, new_status: str, commit: bool = True) -> bool:
        """Explicit ID01 resolution: the only path that may replace CONFLICT_MANUAL_ID01 (D-13)."""
        if not new_status or new_status == "CONFLICT_MANUAL_ID01":
            raise ValueError("new_status must be a non-conflict status")
        cur = self.conn.execute(
            "UPDATE artifacts SET registry_status = ?, updated_at_utc = ? "
            "WHERE artifact_id = ? AND registry_status = 'CONFLICT_MANUAL_ID01'",
            (new_status, utc_now_iso(), artifact_id),
        )
        if commit:
            self.conn.commit()
        return cur.rowcount == 1

    def link_knowledge(self, from_id: str, to_id: str, relation_type: str, confidence_level: str, notes: str = "") -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO knowledge_links
                (from_artifact_id, to_artifact_id, relation_type, confidence_level, notes, created_at_utc)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (from_id, to_id, relation_type, confidence_level, notes, utc_now_iso()),
        )
        self.conn.commit()

    def record_sync_run(self, run_id: str, component: str, status: str, started_at: str, finished_at: str,
                        items_processed: int, conflicts_found: int, details: Dict[str, Any]) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO sync_runs
                (run_id, component, status, started_at_utc, finished_at_utc, items_processed, conflicts_found, details_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (run_id, component, status, started_at, finished_at, items_processed, conflicts_found, json.dumps(details, ensure_ascii=False)),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()
