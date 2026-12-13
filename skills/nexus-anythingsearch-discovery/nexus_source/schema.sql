-- NEXUS AI-OS SQLite SSOT Schema (Candidate v0.2)
-- Regel: Verknuepfung primaer ueber artifact_id, drive_file_id und sha256_raw (nicht Namensgleichheit allein).
-- Status bleibt SHADOW_REGISTRY / NO_RELEASE_GO bis ID01-Freigabe.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS artifacts (
    artifact_id         TEXT PRIMARY KEY,
    canonical_name      TEXT NOT NULL,
    artifact_type       TEXT NOT NULL, -- 'source_doc', 'code_module', 'dataset', 'gpt_spec', 'report', 'reference_case'
    version_label       TEXT,
    source_system       TEXT NOT NULL, -- 'local_fs', 'anythingsearch', 'google_drive', 'github', 'gpt_export', 'manual_spec'
    local_path          TEXT,
    drive_file_id       TEXT,
    drive_path          TEXT,
    github_repo         TEXT,
    github_path         TEXT,
    size_bytes          INTEGER,
    mtime_utc           TEXT,
    sha256_raw          TEXT,
    registry_status     TEXT NOT NULL DEFAULT 'SHADOW_CANDIDATE', -- 'SHADOW_CANDIDATE', 'VERIFIED_MATCH', 'CONFLICT_MANUAL_ID01', 'MISSING_404_OR_UNMAPPED'
    release_gate        TEXT NOT NULL DEFAULT 'NO_RELEASE_GO',
    created_at_utc      TEXT NOT NULL,
    updated_at_utc      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_artifacts_sha256 ON artifacts(sha256_raw);
CREATE INDEX IF NOT EXISTS idx_artifacts_drive_id ON artifacts(drive_file_id);
CREATE INDEX IF NOT EXISTS idx_artifacts_name ON artifacts(canonical_name);

CREATE TABLE IF NOT EXISTS registry_events (
    event_seq           INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id            TEXT,
    artifact_id         TEXT REFERENCES artifacts(artifact_id),
    event_source        TEXT NOT NULL, -- 'file-registry.jsonl', 'FILE-REGISTRYX.JSONL', 'anythingsearch_refresh', 'drive_changes_poll'
    event_type          TEXT NOT NULL,
    payload_sha256      TEXT NOT NULL,
    observed_at_utc     TEXT NOT NULL,
    raw_json            TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS knowledge_links (
    link_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    from_artifact_id    TEXT NOT NULL REFERENCES artifacts(artifact_id),
    to_artifact_id      TEXT NOT NULL REFERENCES artifacts(artifact_id),
    relation_type       TEXT NOT NULL, -- 'DERIVED_FROM', 'REFERENCES', 'SUPERSEDES', 'MIRRORS', 'CONFLICTS_WITH'
    confidence_level    TEXT NOT NULL DEFAULT 'UNVERIFIED', -- 'BYTE_MATCH', 'ID_MATCH', 'HEURISTIC_PENDING', 'CONFLICT'
    notes               TEXT,
    created_at_utc      TEXT NOT NULL,
    UNIQUE(from_artifact_id, to_artifact_id, relation_type)
);

CREATE TABLE IF NOT EXISTS sync_runs (
    run_id              TEXT PRIMARY KEY,
    component           TEXT NOT NULL, -- 'anythingsearch_refresh', 'drive_sync', 'github_pr_cli', 'reconcile_ssot', 'readback_verify'
    status              TEXT NOT NULL, -- 'PASS', 'WARN', 'FAIL', 'DRY_RUN'
    started_at_utc      TEXT NOT NULL,
    finished_at_utc     TEXT NOT NULL,
    items_processed     INTEGER NOT NULL DEFAULT 0,
    conflicts_found     INTEGER NOT NULL DEFAULT 0,
    details_json        TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS artifacts_fts USING fts5(
    artifact_id UNINDEXED,
    canonical_name,
    artifact_type,
    local_path,
    drive_path,
    github_path,
    content='artifacts',
    content_rowid='rowid'
);

CREATE TRIGGER IF NOT EXISTS trg_artifacts_ai AFTER INSERT ON artifacts BEGIN
    INSERT INTO artifacts_fts(rowid, artifact_id, canonical_name, artifact_type, local_path, drive_path, github_path)
    VALUES (new.rowid, new.artifact_id, new.canonical_name, new.artifact_type, new.local_path, new.drive_path, new.github_path);
END;

CREATE TRIGGER IF NOT EXISTS trg_artifacts_ad AFTER DELETE ON artifacts BEGIN
    INSERT INTO artifacts_fts(artifacts_fts, rowid, artifact_id, canonical_name, artifact_type, local_path, drive_path, github_path)
    VALUES ('delete', old.rowid, old.artifact_id, old.canonical_name, old.artifact_type, old.local_path, old.drive_path, old.github_path);
END;

CREATE TRIGGER IF NOT EXISTS trg_artifacts_au AFTER UPDATE ON artifacts BEGIN
    INSERT INTO artifacts_fts(artifacts_fts, rowid, artifact_id, canonical_name, artifact_type, local_path, drive_path, github_path)
    VALUES ('delete', old.rowid, old.artifact_id, old.canonical_name, old.artifact_type, old.local_path, old.drive_path, old.github_path);
    INSERT INTO artifacts_fts(rowid, artifact_id, canonical_name, artifact_type, local_path, drive_path, github_path)
    VALUES (new.rowid, new.artifact_id, new.canonical_name, new.artifact_type, new.local_path, new.drive_path, new.github_path);
END;
