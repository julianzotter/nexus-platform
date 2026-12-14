"""SQLite/FTS5 archive core. Import is explicit; serving is read-only.

Catalogue row identities are independent of publisher article IDs. Printed page
labels are never used as PDF page numbers. No URL is fetched by this module.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sqlite3
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Iterator
from urllib.parse import parse_qsl, quote, unquote, urlsplit


SCHEMA_VERSION = 1
MAX_TEXT_RESULT = 12_000
_TOKEN = re.compile(r"gAAAA[A-Za-z0-9_-]{20,}")
_SECRET_QUERY_KEYS = {
    "access_token", "token", "auth", "authorization", "signature", "sig",
    "session", "sessionid", "api_key", "apikey", "key", "password", "code",
}
_NEXUS_FILTER = "json_extract(a.raw_metadata_json,'$.nexus_selected') IN (1,'1','True','true','TRUE')"
_SCHEMA = """
CREATE TABLE IF NOT EXISTS source_files (
    source_id TEXT PRIMARY KEY,
    source_name TEXT NOT NULL,
    kind TEXT NOT NULL,
    sha256 TEXT NOT NULL CHECK(length(sha256)=64),
    byte_size INTEGER NOT NULL CHECK(byte_size>=0),
    imported_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS articles (
    rowid INTEGER PRIMARY KEY,
    article_id TEXT NOT NULL UNIQUE,
    publisher_article_id TEXT NOT NULL DEFAULT '',
    record_type TEXT NOT NULL,
    title TEXT NOT NULL,
    subtitle TEXT NOT NULL DEFAULT '',
    year INTEGER,
    issue INTEGER,
    issue_title TEXT NOT NULL DEFAULT '',
    authors_json TEXT NOT NULL,
    authors_text TEXT NOT NULL,
    section TEXT NOT NULL DEFAULT '',
    tags_json TEXT NOT NULL,
    tags_text TEXT NOT NULL,
    pages_printed TEXT NOT NULL DEFAULT '',
    pdf_start INTEGER,
    pdf_end INTEGER,
    source_file TEXT,
    metadata_source_id TEXT NOT NULL REFERENCES source_files(source_id),
    pdf_source_id TEXT REFERENCES source_files(source_id),
    read_url TEXT,
    pdf_url TEXT,
    text TEXT NOT NULL DEFAULT '',
    extraction_status TEXT NOT NULL,
    provenance_json TEXT NOT NULL,
    raw_metadata_json TEXT NOT NULL,
    record_digest TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CHECK((pdf_start IS NULL AND pdf_end IS NULL) OR
          (pdf_start >= 1 AND pdf_end >= pdf_start))
);
CREATE INDEX IF NOT EXISTS article_issue_idx ON articles(year, issue);
CREATE INDEX IF NOT EXISTS article_publisher_idx ON articles(publisher_article_id);
CREATE TABLE IF NOT EXISTS pages (
    article_id TEXT NOT NULL REFERENCES articles(article_id) ON DELETE CASCADE,
    pdf_page INTEGER NOT NULL CHECK(pdf_page>=1),
    printed_page TEXT,
    text TEXT NOT NULL,
    extraction_status TEXT NOT NULL,
    PRIMARY KEY(article_id, pdf_page)
);
CREATE VIRTUAL TABLE IF NOT EXISTS articles_fts USING fts5(
    title, subtitle, authors_text, section, tags_text, text,
    content='articles', content_rowid='rowid',
    tokenize='unicode61 remove_diacritics 2'
);
CREATE TRIGGER IF NOT EXISTS articles_ai AFTER INSERT ON articles BEGIN
  INSERT INTO articles_fts(rowid,title,subtitle,authors_text,section,tags_text,text)
  VALUES(new.rowid,new.title,new.subtitle,new.authors_text,new.section,new.tags_text,new.text);
END;
CREATE TRIGGER IF NOT EXISTS articles_ad AFTER DELETE ON articles BEGIN
  INSERT INTO articles_fts(articles_fts,rowid,title,subtitle,authors_text,section,tags_text,text)
  VALUES('delete',old.rowid,old.title,old.subtitle,old.authors_text,old.section,old.tags_text,old.text);
END;
CREATE TRIGGER IF NOT EXISTS articles_au AFTER UPDATE ON articles BEGIN
  INSERT INTO articles_fts(articles_fts,rowid,title,subtitle,authors_text,section,tags_text,text)
  VALUES('delete',old.rowid,old.title,old.subtitle,old.authors_text,old.section,old.tags_text,old.text);
  INSERT INTO articles_fts(rowid,title,subtitle,authors_text,section,tags_text,text)
  VALUES(new.rowid,new.title,new.subtitle,new.authors_text,new.section,new.tags_text,new.text);
END;
"""
_COLUMNS = (
    "article_id", "publisher_article_id", "record_type", "title", "subtitle",
    "year", "issue", "issue_title", "authors_json", "authors_text", "section",
    "tags_json", "tags_text", "pages_printed", "pdf_start", "pdf_end",
    "source_file", "metadata_source_id", "pdf_source_id", "read_url", "pdf_url",
    "text", "extraction_status", "provenance_json", "raw_metadata_json",
    "record_digest", "updated_at",
)


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def safe_url(value: Any) -> str | None:
    """Accept ordinary HTTP(S) references, excluding credentialed/signed links."""
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    if len(value) > 4096 or any(ord(char) < 32 for char in value):
        return None
    decoded = unquote(value)
    if _TOKEN.search(decoded):
        return None
    try:
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.hostname:
            return None
        if parts.username is not None or parts.password is not None:
            return None
        _ = parts.port  # Reject malformed ports as well.
        keys = {key.lower() for key, _ in parse_qsl(parts.query, keep_blank_values=True)}
        if keys & _SECRET_QUERY_KEYS or any(key.startswith("x-amz-") for key in keys):
            return None
    except ValueError:
        return None
    return value


def _clean_metadata(value: Any) -> Any:
    """Keep source metadata for audit, but never persist credential-bearing URLs."""
    if isinstance(value, dict):
        return {str(k): _clean_metadata(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_clean_metadata(v) for v in value]
    if isinstance(value, str):
        if _TOKEN.search(unquote(value)):
            return "[redacted-sensitive-link]"
        stripped = value.strip()
        if stripped.startswith(("{", "[")):
            try:
                return _clean_metadata(json.loads(stripped))
            except json.JSONDecodeError:
                pass
        if stripped.startswith(("http://", "https://")):
            return safe_url(stripped) or "[redacted-or-invalid-link]"
    return value


def _integer(value: Any, label: str, minimum: int, maximum: int, optional: bool = True) -> int | None:
    if value is None or value == "":
        if optional:
            return None
        raise ValueError(f"{label} is required")
    if isinstance(value, bool) or not re.fullmatch(r"\d+", str(value)):
        raise ValueError(f"{label} must be an integer")
    result = int(value)
    if not minimum <= result <= maximum:
        raise ValueError(f"{label} must be between {minimum} and {maximum}")
    return result


def _strings(value: Any, *, split_semicolon: bool = False) -> list[str]:
    if value is None or value == "":
        return []
    if isinstance(value, str):
        if value.lstrip().startswith("["):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                value = [value]
        elif split_semicolon:
            value = value.split(";")
        else:
            value = [value]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError("authors/tags must be text or a list of strings")
    return list(dict.fromkeys(item.strip() for item in value if item.strip()))


def _source(data: bytes, source_name: str, kind: str) -> dict[str, Any]:
    digest = hashlib.sha256(data).hexdigest()
    return {"source_id": f"sha256:{digest}", "source_name": source_name,
            "kind": kind, "sha256": digest, "byte_size": len(data)}


class ArchiveStore:
    def __init__(self, db_path: str | Path, archive_root: str | Path | None = None, readonly: bool = True):
        self.db_path = Path(db_path).expanduser().resolve()
        self.archive_root = Path(archive_root).expanduser().resolve() if archive_root is not None else None
        self.readonly = readonly
        if readonly:
            if not self.db_path.is_file():
                raise FileNotFoundError("Archive database does not exist; import data first")
            with self._connect() as con:
                if con.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
                    raise ValueError("Unsupported archive database schema")
        else:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            with self._connect(write=True) as con:
                version = con.execute("PRAGMA user_version").fetchone()[0]
                if version not in (0, SCHEMA_VERSION):
                    raise ValueError("Unsupported archive database schema")
                con.executescript(_SCHEMA)
                con.execute(f"PRAGMA user_version={SCHEMA_VERSION}")

    @contextmanager
    def _connect(self, write: bool = False) -> Iterator[sqlite3.Connection]:
        if write and self.readonly:
            raise PermissionError("ArchiveStore is read-only; use the explicit importer")
        mode = "rwc" if write else "ro"
        con = sqlite3.connect(self.db_path.as_uri() + f"?mode={mode}", uri=True, timeout=5)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        if not write:
            con.execute("PRAGMA query_only=ON")
        try:
            with con:
                yield con
        finally:
            con.close()

    def close(self) -> None:
        """Connections are scoped to each operation; included for client compatibility."""

    def __enter__(self) -> "ArchiveStore":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def _archive_file(self, relative: str) -> Path:
        if self.archive_root is None:
            raise ValueError("An explicit archive_root is required for local files")
        if not isinstance(relative, str) or not relative.strip():
            raise ValueError("source_file must be a non-empty relative path")
        rel = PurePosixPath(relative.replace("\\", "/"))
        if rel.is_absolute() or ".." in rel.parts or any(":" in part for part in rel.parts):
            raise ValueError("source_file must stay inside archive_root")
        root = self.archive_root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("archive_root must be a directory")
        target = (root / str(rel)).resolve(strict=True)
        if not target.is_relative_to(root) or not target.is_file():
            raise ValueError("source_file leaves archive_root or is not a regular file")
        return target

    @staticmethod
    def _normalise(record: dict[str, Any], source: dict[str, Any], row_number: int) -> dict[str, Any]:
        article_id = record.get("article_id")
        if not isinstance(article_id, str) or not article_id or len(article_id) > 1024:
            raise ValueError("Each record needs a non-empty string article_id (max 1024 characters)")
        title = record.get("title")
        record_type = str(record.get("record_type", "article"))
        if not isinstance(title, str) or (not title.strip() and record_type != "catalog_entry"):
            raise ValueError(f"Record {article_id!r} has no title")
        publisher_id = record.get("publisher_article_id", "")
        if not isinstance(publisher_id, str):
            raise ValueError("publisher_article_id must be a string")
        authors = _strings(record.get("authors"))
        tags = _strings(record.get("tags"), split_semicolon=True)
        text = record.get("text", "")
        if not isinstance(text, str):
            raise ValueError("Record text must be a string")
        provenance = dict(record.get("provenance") or {})
        if not title.strip():
            provenance["empty_title"] = True
        provenance.update({"metadata_source_id": source["source_id"],
                           "metadata_source_sha256": source["sha256"],
                           "metadata_source_name": source["source_name"],
                           "row_number": row_number})
        start = _integer(record.get("pdf_start"), "pdf_start", 1, 1_000_000)
        end = _integer(record.get("pdf_end"), "pdf_end", 1, 1_000_000)
        if (start is None) != (end is None) or (start is not None and end < start):
            raise ValueError("pdf_start and pdf_end must be supplied together in ascending order")
        result = {
            "article_id": article_id, "publisher_article_id": publisher_id,
            "record_type": record_type,
            "title": title, "subtitle": str(record.get("subtitle") or ""),
            "year": _integer(record.get("year"), "year", 1, 9999),
            "issue": _integer(record.get("issue"), "issue", 1, 99),
            "issue_title": str(record.get("issue_title") or ""),
            "authors_json": _json(authors), "authors_text": "; ".join(authors),
            "section": str(record.get("section") or ""),
            "tags_json": _json(tags), "tags_text": "; ".join(tags),
            "pages_printed": str(record.get("pages_printed") or ""),
            "pdf_start": start, "pdf_end": end,
            "source_file": record.get("source_file"),
            "metadata_source_id": source["source_id"],
            "pdf_source_id": record.get("pdf_source_id"),
            "read_url": safe_url(record.get("read_url")), "pdf_url": safe_url(record.get("pdf_url")),
            "text": text, "extraction_status": str(record.get("extraction_status") or
                         ("provided_text" if text.strip() else "metadata_only")),
            "provenance_json": _json(_clean_metadata(provenance)),
            "raw_metadata_json": _json(_clean_metadata(record.get("raw_metadata", record))),
            "_pages": record.get("_pages", []),
        }
        return result

    def _import(self, records: list[dict[str, Any]], source: dict[str, Any], *,
                extra_sources: list[dict[str, Any]] | None = None,
                preserve_content: bool = False) -> dict[str, Any]:
        if self.readonly:
            raise PermissionError("ArchiveStore is read-only; use the explicit importer")
        canonical = [self._normalise(r, source, i) for i, r in enumerate(records, 1)]
        ids = [r["article_id"] for r in canonical]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate internal article_id in one import; no records were written")
        imported = unchanged = 0
        with self._connect(write=True) as con:
            for entry in [source, *(extra_sources or [])]:
                con.execute("INSERT OR IGNORE INTO source_files VALUES(?,?,?,?,?,?)",
                            (entry["source_id"], entry["source_name"], entry["kind"],
                             entry["sha256"], entry["byte_size"], _now()))
            for record in canonical:
                old = con.execute("SELECT * FROM articles WHERE article_id=?", (record["article_id"],)).fetchone()
                if old and preserve_content and old["extraction_status"] != "metadata_only":
                    for key in ("text", "source_file", "pdf_source_id", "pdf_start", "pdf_end", "extraction_status"):
                        record[key] = old[key]
                    record["_pages"] = [dict(p) for p in con.execute(
                        "SELECT pdf_page,printed_page,text,extraction_status FROM pages WHERE article_id=? ORDER BY pdf_page",
                        (record["article_id"],))]
                    prov = json.loads(record["provenance_json"])
                    old_prov = json.loads(old["provenance_json"])
                    if old["pdf_start"] is not None:
                        if record["pages_printed"] != old["pages_printed"]:
                            prov["metadata_update_conflicts"] = {
                                "pages_printed": {"catalogue": record["pages_printed"],
                                                  "retained_pdf_mapping": old["pages_printed"]}}
                        record["pages_printed"] = old["pages_printed"]
                    for key in ("pdf_source_sha256", "pdf_manifest_sha256", "pdf_manifest_source_id", "extractor", "page_mapping"):
                        if key in old_prov:
                            prov[key] = old_prov[key]
                    record["provenance_json"] = _json(prov)
                record["record_digest"] = hashlib.sha256(_json(record).encode()).hexdigest()
                record["updated_at"] = _now()
                if old and old["record_digest"] == record["record_digest"]:
                    unchanged += 1
                    continue
                columns = ",".join(_COLUMNS)
                setters = ",".join(f"{column}=excluded.{column}" for column in _COLUMNS if column != "article_id")
                con.execute(f"INSERT INTO articles({columns}) VALUES({','.join('?' for _ in _COLUMNS)}) "
                            f"ON CONFLICT(article_id) DO UPDATE SET {setters}", [record[k] for k in _COLUMNS])
                con.execute("DELETE FROM pages WHERE article_id=?", (record["article_id"],))
                con.executemany("INSERT INTO pages VALUES(?,?,?,?,?)", [
                    (record["article_id"], p["pdf_page"], p.get("printed_page"), p["text"], p["extraction_status"])
                    for p in record["_pages"]])
                imported += 1
            con.execute("INSERT INTO articles_fts(articles_fts,rank) VALUES('integrity-check',1)")
        stats = self.get_statistics()
        return {"source_id": source["source_id"], "source_sha256": source["sha256"],
                "imported": imported, "unchanged": unchanged, "input_records": len(records),
                "total": stats["records"], "metadata_only_records": stats["metadata_only_records"],
                "fulltext_records": stats["fulltext_records"]}

    def import_records(self, records: list[dict[str, Any]], source_name: str = "records.json") -> dict[str, Any]:
        """Import explicitly supplied metadata/text; useful for approved JSON and tests."""
        if not isinstance(records, list) or not all(isinstance(r, dict) for r in records):
            raise ValueError("records must be a list of objects")
        data = _json(records).encode("utf-8")
        return self._import(records, _source(data, Path(source_name).name, "json_records"))

    def import_csv(self, csv_path: str | Path) -> dict[str, Any]:
        path = Path(csv_path)
        data = path.read_bytes()
        text = data.decode("utf-8-sig")
        try:
            dialect = csv.Sniffer().sniff(text[:65_536], delimiters=";,\t")
        except csv.Error as error:
            raise ValueError("Could not detect the CSV delimiter") from error
        reader = csv.DictReader(io.StringIO(text, newline=""), dialect=dialect)
        fields = reader.fieldnames or []
        if not {"title", "year", "issue"}.issubset(fields) or not ({"record_id", "article_id"} & set(fields)):
            raise ValueError("CSV needs title, year, issue and record_id or article_id columns")
        source = _source(data, path.name, "catalogue_csv")
        records = []
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV row {line}; no records were written")
            internal_id = row.get("record_id") or row.get("article_id")
            if not internal_id:
                raise ValueError(f"CSV row {line} has no stable record identifier")
            record = {
                "article_id": internal_id, "publisher_article_id": row.get("article_id", ""),
                "record_type": "catalog_entry", "title": row["title"],
                "subtitle": row.get("subtitle", ""), "year": row["year"], "issue": row["issue"],
                "issue_title": row.get("issue_title", ""), "authors": row.get("authors", ""),
                "section": row.get("section", ""), "tags": row.get("clusters", row.get("tags", "")),
                "pages_printed": row.get("pages", ""),
                "read_url": row.get("read_url"), "pdf_url": row.get("pdf_url"),
                "extraction_status": "metadata_only", "raw_metadata": row,
                "provenance": {"csv_line": line, "record_origin": row.get("record_origin"),
                               "source_url": safe_url(row.get("source_url")),
                               "reported_source_sha256": row.get("source_sha256"),
                               "source_row_index": row.get("source_row_index"),
                               "id_mapping_status": row.get("id_mapping_status"),
                               "quality_flags": _clean_metadata(row.get("quality_flags", [])),
                               "source_conflicts": _clean_metadata(row.get("source_conflicts", [])),
                               "page_mapping": "printed_labels_only_pdf_pages_unknown"},
            }
            records.append(record)
        return self._import(records, source, preserve_content=True)

    def import_pdf_manifest(self, manifest_path: str | Path) -> dict[str, Any]:
        """Import only explicit, 1-based inclusive PDF ranges from a JSON manifest."""
        if self.readonly:
            raise PermissionError("ArchiveStore is read-only; use the explicit importer")
        from importlib.metadata import version
        from pypdf import PdfReader

        path = Path(manifest_path)
        manifest_bytes = path.read_bytes()
        manifest = json.loads(manifest_bytes.decode("utf-8-sig"))
        if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
            raise ValueError("PDF manifest must have schema_version 1")
        entries = manifest.get("articles")
        if not isinstance(entries, list) or not entries or not all(isinstance(e, dict) for e in entries):
            raise ValueError("PDF manifest needs a non-empty articles array")
        source = _source(manifest_bytes, path.name, "pdf_manifest")
        extra_sources: list[dict[str, Any]] = []
        cached: dict[str, tuple[Any, dict[str, Any], dict[int, tuple[str, str]]]] = {}
        records = []
        for entry in entries:
            article_id = entry.get("article_id")
            if not isinstance(article_id, str) or not article_id:
                raise ValueError("Every PDF range needs a string article_id")
            relative = entry.get("source_file", manifest.get("source_file"))
            pdf_path = self._archive_file(relative)
            if pdf_path.suffix.lower() != ".pdf":
                raise ValueError("PDF manifests accept PDF files only")
            relative = pdf_path.relative_to(self.archive_root.resolve()).as_posix()
            if relative not in cached:
                pdf_source = {"source_name": relative, "sha256": sha256_file(pdf_path),
                              "kind": "pdf", "byte_size": pdf_path.stat().st_size}
                pdf_source["source_id"] = f"sha256:{pdf_source['sha256']}"
                reader = PdfReader(pdf_path)
                if reader.is_encrypted:
                    raise ValueError("Encrypted PDF: provide an authorized, readable PDF export")
                cached[relative] = reader, pdf_source, {}
                extra_sources.append(pdf_source)
            reader, pdf_source, page_cache = cached[relative]
            start = _integer(entry.get("pdf_start"), "pdf_start", 1, len(reader.pages), optional=False)
            end = _integer(entry.get("pdf_end"), "pdf_end", 1, len(reader.pages), optional=False)
            if end < start:
                raise ValueError("pdf_end precedes pdf_start")
            printed = entry.get("printed_pages", {})
            if not isinstance(printed, dict):
                raise ValueError("printed_pages must map PDF page numbers to verified printed labels")
            for key, value in printed.items():
                _integer(key, "printed_pages key", start, end, optional=False)
                if not isinstance(value, str):
                    raise ValueError("Printed page labels must be strings")
            with self._connect() as con:
                old = con.execute("SELECT * FROM articles WHERE article_id=?", (article_id,)).fetchone()
            record = self._record_from_row(old) if old else {}
            record.update({k: v for k, v in entry.items() if k != "printed_pages"})
            pages = []
            for number in range(start, end + 1):
                if number not in page_cache:
                    page = reader.pages[number - 1]
                    extracted = page.extract_text() or ""
                    if extracted.strip():
                        status = "pdf_text"
                    else:
                        status = "needs_ocr" if len(page.images) else "no_text"
                    page_cache[number] = extracted, status
                extracted, status = page_cache[number]
                pages.append({"pdf_page": number, "printed_page": printed.get(str(number)),
                              "text": extracted, "extraction_status": status})
            body = "\n\n".join(p["text"] for p in pages)
            statuses = {p["extraction_status"] for p in pages}
            if statuses == {"pdf_text"}:
                status = "pdf_text"
            elif body.strip():
                status = "partial_text"
            else:
                status = "needs_ocr" if "needs_ocr" in statuses else "no_text"
            record.update({"source_file": relative, "pdf_start": start, "pdf_end": end,
                           "pdf_source_id": pdf_source["source_id"], "text": body,
                           "extraction_status": status, "_pages": pages})
            provenance = dict(record.get("provenance") or {})
            provenance.update({"pdf_source_sha256": pdf_source["sha256"],
                               "pdf_manifest_sha256": source["sha256"],
                               "pdf_manifest_source_id": source["source_id"],
                               "extractor": f"pypdf {version('pypdf')} extract_text/plain",
                               "page_mapping": "explicit_manifest_1_based_inclusive"})
            record["provenance"] = provenance
            if old:
                provenance.setdefault("previous_metadata_source_id", old["metadata_source_id"])
            records.append(record)
        return self._import(records, source, extra_sources=extra_sources)

    @staticmethod
    def _record_from_row(row: sqlite3.Row) -> dict[str, Any]:
        result = {k: row[k] for k in ("article_id", "publisher_article_id", "record_type", "title",
                  "subtitle", "year", "issue", "issue_title", "section", "pages_printed",
                  "pdf_start", "pdf_end", "source_file", "pdf_source_id", "read_url", "pdf_url",
                  "text", "extraction_status")}
        result.update(authors=json.loads(row["authors_json"]), tags=json.loads(row["tags_json"]),
                      provenance=json.loads(row["provenance_json"]), raw_metadata=json.loads(row["raw_metadata_json"]))
        return result

    @staticmethod
    def _summary(row: sqlite3.Row, snippet: str = "") -> dict[str, Any]:
        result = {k: row[k] for k in ("article_id", "publisher_article_id", "record_type", "title", "subtitle",
                  "year", "issue", "issue_title", "section", "pages_printed", "pdf_start", "pdf_end",
                  "source_file", "read_url", "pdf_url", "extraction_status")}
        raw = json.loads(row["raw_metadata_json"])
        selected = str(raw.get("nexus_selected", "")).casefold() in {"true", "1"}
        result.update(id=row["article_id"], authors=json.loads(row["authors_json"]),
                      tags=json.loads(row["tags_json"]), has_fulltext=bool(row["text"].strip()),
                      snippet=snippet[:400], provenance=json.loads(row["provenance_json"]),
                      nexus_selected=selected, nexus_selection_source=raw.get("nexus_selection_source", ""))
        return result

    def search_articles(self, query: str = "", year: int | None = None, issue: int | None = None,
                        section: str | None = None, limit: int = 20, offset: int = 0,
                        nexus_only: bool = False, coverage: str = "all") -> dict[str, Any]:
        if not isinstance(query, str) or len(query) > 1000:
            raise ValueError("query must be text of at most 1000 characters")
        if coverage not in {"all", "metadata", "fulltext"}:
            raise ValueError("coverage must be all, metadata or fulltext")
        limit = _integer(limit, "limit", 1, 100, optional=False)
        offset = _integer(offset, "offset", 0, 1_000_000, optional=False)
        year = _integer(year, "year", 1, 9999)
        issue = _integer(issue, "issue", 1, 99)
        terms = re.findall(r"\w+", query, flags=re.UNICODE)
        if len(terms) > 64:
            raise ValueError("query must contain at most 64 search terms")
        response: dict[str, Any] = {"query": query, "total": 0, "limit": limit, "offset": offset,
                                    "search_scope": "metadata_and_available_text", "nexus_only": bool(nexus_only),
                                    "coverage": coverage, "items": []}
        if query.strip() and not terms:
            return response
        conditions, params = [], []
        join, snippet, order = "", "substr(a.text,1,240)", "a.year DESC,a.issue DESC,a.title COLLATE NOCASE,a.article_id"
        if terms:
            join = "JOIN articles_fts ON articles_fts.rowid=a.rowid"
            conditions.append("articles_fts MATCH ?")
            params.append(" AND ".join('"' + term.replace('"', '""') + '"' for term in terms))
            snippet = "snippet(articles_fts,-1,'','',' … ',32)"
            order = "articles_fts.rank,a.article_id"
        for key, value in (("year", year), ("issue", issue), ("section", section)):
            if value is not None and value != "":
                conditions.append(f"a.{key}=?")
                params.append(value)
        if nexus_only:
            conditions.append(_NEXUS_FILTER)
        if coverage == "metadata":
            conditions.append("length(trim(a.text))=0")
        elif coverage == "fulltext":
            conditions.append("length(trim(a.text))>0")
        where = "WHERE " + " AND ".join(conditions) if conditions else ""
        with self._connect() as con:
            response["total"] = con.execute(f"SELECT count(*) FROM articles a {join} {where}", params).fetchone()[0]
            rows = con.execute(f"SELECT a.*,{snippet} AS search_snippet FROM articles a {join} {where} "
                               f"ORDER BY {order} LIMIT ? OFFSET ?", [*params, limit, offset]).fetchall()
        response["items"] = [self._summary(row, row["search_snippet"] or row["subtitle"] or "") for row in rows]
        return response

    def get_article(self, article_id: str, max_chars: int = MAX_TEXT_RESULT) -> dict[str, Any] | None:
        max_chars = _integer(max_chars, "max_chars", 0, MAX_TEXT_RESULT, optional=False)
        with self._connect() as con:
            row = con.execute("SELECT * FROM articles WHERE article_id=?", (article_id,)).fetchone()
            if row is None:
                return None
            pages = [dict(p) for p in con.execute(
                "SELECT pdf_page,printed_page,length(text) AS char_count,extraction_status FROM pages "
                "WHERE article_id=? ORDER BY pdf_page LIMIT 1000", (article_id,))]
            pages_total = con.execute("SELECT count(*) FROM pages WHERE article_id=?", (article_id,)).fetchone()[0]
        result = self._summary(row)
        result.update(text=row["text"][:max_chars], text_length=len(row["text"]),
                      text_truncated=len(row["text"]) > max_chars, pages=pages,
                      pages_total=pages_total, pages_truncated=pages_total > len(pages))
        return result

    def list_issues(self, year: int | None = None, nexus_only: bool = False) -> list[dict[str, Any]]:
        year = _integer(year, "year", 1, 9999)
        conditions, params = [], []
        if year is not None:
            conditions.append("year=?")
            params.append(year)
        if nexus_only:
            conditions.append(_NEXUS_FILTER)
        where = "WHERE " + " AND ".join(conditions) if conditions else ""
        with self._connect() as con:
            return [dict(row) for row in con.execute(
                f"SELECT year,issue,max(issue_title) AS issue_title,count(*) AS records,"
                f"sum(length(trim(text))>0) AS fulltext_records,"
                f"sum(extraction_status='metadata_only') AS metadata_only_records "
                f"FROM articles a {where} GROUP BY year,issue ORDER BY year DESC,issue DESC", params)]

    def get_statistics(self) -> dict[str, Any]:
        with self._connect() as con:
            data = dict(con.execute(
                "SELECT count(*) AS records,coalesce(sum(extraction_status='metadata_only'),0) AS metadata_only_records,"
                "coalesce(sum(length(trim(text))>0),0) AS fulltext_records,"
                "coalesce(sum(extraction_status='needs_ocr'),0) AS needs_ocr_records,"
                "coalesce(sum(extraction_status='partial_text'),0) AS partial_text_records,"
                "coalesce(sum(extraction_status='no_text'),0) AS no_text_records,"
                "count(DISTINCT nullif(publisher_article_id,'')) AS publisher_ids_distinct FROM articles").fetchone())
            data["issues"] = con.execute("SELECT count(*) FROM (SELECT year,issue FROM articles GROUP BY year,issue)").fetchone()[0]
            data["source_files"] = con.execute("SELECT count(*) FROM source_files").fetchone()[0]
            data["nexus_selected_records"] = con.execute(f"SELECT count(*) FROM articles a WHERE {_NEXUS_FILTER}").fetchone()[0]
            data["indexed_pages"] = con.execute("SELECT count(*) FROM pages").fetchone()[0]
            data["indexed_pdf_pages"] = con.execute(
                "SELECT count(*) FROM (SELECT a.pdf_source_id,p.pdf_page FROM pages p "
                "JOIN articles a ON a.article_id=p.article_id "
                "GROUP BY a.pdf_source_id,p.pdf_page)").fetchone()[0]
            data["record_types"] = {row[0]: row[1] for row in con.execute(
                "SELECT record_type,count(*) FROM articles GROUP BY record_type ORDER BY record_type")}
            data["mapped_articles"] = con.execute(
                "SELECT count(*) FROM articles WHERE record_type IN ('article','catalog_entry') "
                "AND pdf_start IS NOT NULL AND length(trim(text))>0").fetchone()[0]
            data["pdf_files"] = con.execute("SELECT count(*) FROM source_files WHERE kind='pdf'").fetchone()[0]
            data["publisher_id_collision_groups"] = con.execute(
                "SELECT count(*) FROM (SELECT publisher_article_id FROM articles WHERE publisher_article_id!='' "
                "GROUP BY publisher_article_id HAVING count(*)>1)").fetchone()[0]
            data["sections"] = [r[0] for r in con.execute("SELECT DISTINCT section FROM articles WHERE section!='' ORDER BY section")]
            tags: Counter[str] = Counter()
            for row in con.execute("SELECT tags_json FROM articles"):
                tags.update(json.loads(row[0]))
            data["tags"] = [{"tag": tag, "count": count} for tag, count in sorted(tags.items(), key=lambda p: (-p[1], p[0]))]
        data["coverage_note"] = "Katalogeinträge sind keine bestätigte Volltextabdeckung. PDF-Zuordnung nur per geprüftem Manifest."
        return data

    def get_topic_statistics(self, topic: str) -> dict[str, Any]:
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("topic must be non-empty text")
        matches = self.search_articles(topic, limit=1)
        by_issue = []
        if matches["total"]:
            expression = " AND ".join('"' + term + '"' for term in re.findall(r"\w+", topic, flags=re.UNICODE))
            with self._connect() as con:
                by_issue = [dict(row) for row in con.execute(
                    "SELECT year,issue,count(*) AS records FROM articles a "
                    "JOIN articles_fts ON articles_fts.rowid=a.rowid WHERE articles_fts MATCH ? "
                    "GROUP BY year,issue ORDER BY year DESC,issue DESC", (expression,))]
        return {"topic": topic, "matching_records": matches["total"], "by_issue": by_issue,
                "basis": "literal_terms_in_metadata_and_available_text"}

    def safe_file_for_article(self, article_id: str) -> tuple[Path, str] | None:
        with self._connect() as con:
            row = con.execute(
                "SELECT a.source_file,s.sha256 FROM articles a LEFT JOIN source_files s "
                "ON s.source_id=a.pdf_source_id WHERE article_id=?", (article_id,)).fetchone()
        if row is None or not row["source_file"] or not row["sha256"] or self.archive_root is None:
            return None
        try:
            path = self._archive_file(row["source_file"])
        except FileNotFoundError:
            return None
        if path.suffix.lower() != ".pdf":
            raise ValueError("Only mapped PDF files may be served")
        if sha256_file(path) != row["sha256"]:
            raise ValueError("PDF bytes changed since import; re-import the verified page mapping")
        return path, "application/pdf"

    def get_page_reference(self, article_id: str) -> dict[str, Any] | None:
        with self._connect() as con:
            row = con.execute(
                "SELECT a.*,s.sha256 AS pdf_sha256 FROM articles a LEFT JOIN source_files s "
                "ON s.source_id=a.pdf_source_id WHERE article_id=?", (article_id,)).fetchone()
        if row is None:
            return None
        local = self.safe_file_for_article(article_id)
        local_url = None
        if local:
            local_url = f"/api/article/{quote(article_id, safe='')}/file"
            if row["pdf_start"]:
                local_url += f"#page={row['pdf_start']}"
        return {"article_id": article_id, "pages_printed": row["pages_printed"],
                "pdf_start": row["pdf_start"], "pdf_end": row["pdf_end"],
                "source_file": row["source_file"], "sha256": row["pdf_sha256"],
                "local_available": local is not None, "local_url": local_url,
                "read_url": row["read_url"], "pdf_url": row["pdf_url"],
                "page_mapping_status": "explicit_manifest" if row["pdf_start"] else "pdf_pages_unknown"}

    def verify_integrity(self) -> dict[str, Any]:
        """Explicit importer-side gate, including content/index agreement."""
        with self._connect(write=True) as con:
            integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
            foreign_keys = [tuple(row) for row in con.execute("PRAGMA foreign_key_check")]
            con.execute("INSERT INTO articles_fts(articles_fts,rank) VALUES('integrity-check',1)")
        return {"sqlite_integrity": integrity, "foreign_key_errors": foreign_keys, "fts5_integrity": "ok"}
