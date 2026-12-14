#!/usr/bin/env python3
"""Validate normalized c't CSV/JSONL indexes offline without changing inputs."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, TextIO
from urllib.parse import urlsplit

Row = dict[str, Any]
KINDS = {"pdf", "md", "xlsx", "csv", "jsonl", "fuse", "html", "photo", "web"}
TYPES = {"article", "article_url_candidate", "softlink_observed",
         "redirect_verified", "external_reference"}
EVIDENCE = {"EXTRACTED", "OCR_REVIEWED", "LIVE_CHECKED", "DERIVED", "UNVERIFIED"}
PRIORITIES = {"P0", "P1", "P2", "P3", "UNRANKED"}
COMMON = {"schema_version", "record_id", "record_type", "source_id",
          "source_kind", "source_sha256", "source_locator", "evidence_status",
          "priority", "url_status"}
FIELDS = COMMON | {"priority_basis", "priority_reason", "original_priority",
                   "title", "subtitle", "author", "year", "issue",
                   "printed_page", "pdf_page", "article_id", "html_id",
                   "article_record_id", "url", "softlink_code", "redirect_from",
                   "checked_at", "http_status", "verification_evidence",
                   "keywords", "nexus_usecase", "notes"}
STRING_FIELDS = FIELDS - {"year", "issue", "printed_page", "pdf_page", "http_status"}


def text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def sha256(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-fA-F]{64}", value) is not None


def unique_object(pairs: list[tuple[str, Any]]) -> Row:
    result: Row = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def parse_records(stream: TextIO, suffix: str) -> list[Row]:
    if suffix.lower() == ".csv":
        reader = csv.DictReader(stream, strict=True)
        headers = reader.fieldnames or []
        if not headers or any(not h for h in headers) or len(set(headers)) != len(headers):
            raise ValueError("CSV requires distinct, nonempty headers")
        rows = list(reader)
        if any(None in row or any(v is None for v in row.values()) for row in rows):
            raise ValueError("CSV row length differs from header")
        return rows
    if suffix.lower() != ".jsonl":
        raise ValueError("input must be .csv or .jsonl")
    result: list[Row] = []
    for line_no, line in enumerate(stream, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, object_pairs_hook=unique_object)
        except ValueError as exc:
            raise ValueError(f"JSONL line {line_no}: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"JSONL line {line_no}: expected object")
        result.append(row)
    return result


def read_records(path: Path) -> list[Row]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return parse_records(stream, path.suffix)


def valid_url(value: Any) -> bool:
    if not isinstance(value, str) or re.search(r'[\s\x00-\x1f\x7f<>"\\]', value):
        return False
    if re.search(r"%(?![0-9a-fA-F]{2})", value):
        return False
    try:
        url = urlsplit(value)
        host = url.hostname or ""
        port = url.port
        host = host.encode("idna").decode("ascii")
    except (ValueError, UnicodeError):
        return False
    labels = host.split(".")
    return (url.scheme in {"http", "https"} and bool(host)
            and url.username is None and url.password is None
            and (port is None or 0 < port <= 65535)
            and all(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?", p)
                    for p in labels))


def valid_shortlink(value: Any, code: Any) -> bool:
    return (isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9]{4}", code) is not None
            and value == f"https://ct.de/{code}")


def positive_int(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    return ((isinstance(value, int) and value > 0)
            or (isinstance(value, str) and value.isascii()
                and value.isdigit() and int(value) > 0))


def registry(sources: list[Row], errors: list[str]) -> dict[str, Row]:
    known: dict[str, Row] = {}
    if not sources:
        errors.append("sources: empty manifest")
    for number, row in enumerate(sources, 1):
        label = f"source {number}"
        sid = text(row.get("source_id"))
        if not sid or sid in known:
            errors.append(f"{label}: missing or duplicate source_id")
        else:
            known[sid] = row
        if text(row.get("source_kind")) not in KINDS:
            errors.append(f"{label}: invalid source_kind")
        if not sha256(row.get("source_sha256")):
            errors.append(f"{label}: invalid source_sha256")
        if not text(row.get("source_locator")):
            errors.append(f"{label}: missing source_locator")
    return known


def check_source(row: Row, known: dict[str, Row]) -> list[str]:
    errors = []
    source = known.get(text(row.get("source_id")))
    if source is None:
        errors.append("unknown source_id")
    else:
        for field in ("source_kind", "source_sha256"):
            value, expected = row.get(field), source.get(field)
            if field == "source_sha256" and isinstance(value, str) and isinstance(expected, str):
                value, expected = value.lower(), expected.lower()
            if value != expected:
                errors.append(f"{field} disagrees with source manifest")
    if not sha256(row.get("source_sha256")):
        errors.append("invalid source_sha256")
    if not text(row.get("source_locator")):
        errors.append("missing source_locator")
    return errors


def check_pages_ids(row: Row) -> list[str]:
    errors = []
    for key in ("year", "issue", "pdf_page"):
        if row.get(key) not in (None, "") and not positive_int(row[key]):
            errors.append(f"{key} must be a positive integer")
    if row.get("source_kind") == "pdf" and not positive_int(row.get("pdf_page")):
        errors.append("PDF evidence requires 1-based pdf_page")
    page = row.get("printed_page")
    if page not in (None, ""):
        parts = str(page).split("-")
        if len(parts) not in (1, 2) or not all(positive_int(p) for p in parts):
            errors.append("invalid printed_page or range")
        elif len(parts) == 2 and int(parts[0]) > int(parts[1]):
            errors.append("reversed printed_page range")
    for key in ("html_id", "article_id"):
        value = row.get(key)
        if value not in (None, "") and not (isinstance(value, str)
                and re.fullmatch(r"[0-9]+", value)):
            errors.append(f"{key} must remain a digit string")
    return errors


def check_verified(row: Row) -> list[str]:
    errors = []
    if row.get("evidence_status") != "LIVE_CHECKED":
        errors.append("verified redirect requires LIVE_CHECKED evidence")
    if not valid_shortlink(row.get("redirect_from"), row.get("softlink_code")):
        errors.append("redirect_from must be the exact ct.de shortlink")
    try:
        stamp = datetime.fromisoformat(text(row.get("checked_at")).replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("timezone missing")
    except ValueError:
        errors.append("checked_at must be ISO-8601 with timezone")
    status = row.get("http_status")
    if not positive_int(status) or not 200 <= int(status) < 300:
        errors.append("verified redirect requires final 2xx http_status")
    if not text(row.get("verification_evidence")):
        errors.append("verified redirect requires verification_evidence")
    return errors


def check_link(row: Row) -> list[str]:
    kind, url, status = text(row.get("record_type")), row.get("url"), row.get("url_status")
    errors = []
    expected = {"article_url_candidate": "CANDIDATE", "softlink_observed": "OBSERVED",
                "redirect_verified": "VERIFIED", "external_reference": "OBSERVED"}
    if kind == "article":
        if not text(row.get("title")):
            errors.append("article requires title")
        expected_status = "OBSERVED" if url not in (None, "") else "NONE"
        if url not in (None, "") and text(row.get("evidence_status")) not in {"EXTRACTED", "OCR_REVIEWED"}:
            errors.append("observed article URL requires EXTRACTED or OCR_REVIEWED evidence")
    else:
        expected_status = expected.get(kind)
    if expected_status is not None and status != expected_status:
        errors.append(f"url_status must be {expected_status} for this record_type")
    if (kind != "article" or url not in (None, "")) and not valid_url(url):
        errors.append("missing or malformed HTTP(S) url")
    if kind == "softlink_observed" and not valid_shortlink(url, row.get("softlink_code")):
        errors.append("softlink must use exact https://ct.de/ plus matching four-character code")
    if kind in {"softlink_observed", "external_reference"} and text(row.get("evidence_status")) not in {"EXTRACTED", "OCR_REVIEWED"}:
        errors.append("observed link requires EXTRACTED or OCR_REVIEWED evidence")
    if kind == "article_url_candidate" and row.get("evidence_status") != "DERIVED":
        errors.append("candidate URL requires DERIVED evidence, never verified")
    if kind == "redirect_verified":
        errors.extend(check_verified(row))
    elif any(row.get(k) not in (None, "") for k in
             ("redirect_from", "checked_at", "http_status", "verification_evidence")):
        errors.append("redirect verification fields belong only to redirect_verified records")
    return errors


def validate_records(records: list[Row], sources: list[Row]) -> list[str]:
    errors: list[str] = []
    known = registry(sources, errors)
    seen: set[str] = set()
    articles = {text(r.get("record_id")) for r in records if r.get("record_type") == "article"}
    if not records:
        errors.append("index: no records")
    for number, row in enumerate(records, 1):
        local = [f"missing field {f}" for f in sorted(COMMON - row.keys())]
        local += [f"unknown field {f}" for f in sorted(row.keys() - FIELDS)]
        local += [f"{f} must be a string" for f in sorted(STRING_FIELDS & row.keys())
                  if row[f] not in (None, "") and not isinstance(row[f], str)]
        rid, kind = text(row.get("record_id")), text(row.get("record_type"))
        if not rid or rid in seen:
            local.append("missing or duplicate record_id")
        seen.add(rid)
        if row.get("schema_version") != "1.0" or kind not in TYPES:
            local.append("invalid schema_version or record_type")
        if text(row.get("evidence_status")) not in EVIDENCE:
            local.append("invalid evidence_status")
        if row.get("evidence_status") == "LIVE_CHECKED" and kind != "redirect_verified":
            local.append("LIVE_CHECKED requires a separate redirect_verified record")
        priority = text(row.get("priority"))
        if priority not in PRIORITIES:
            local.append("invalid priority")
        elif priority != "UNRANKED" and (row.get("priority_basis") != "EDITORIAL"
                                       or not text(row.get("priority_reason"))):
            local.append("ranked priority requires EDITORIAL basis and reason")
        parent = text(row.get("article_record_id"))
        if parent and parent not in articles:
            local.append("article_record_id must reference an article in this export")
        if kind == "article_url_candidate" and not parent:
            local.append("article URL candidate requires article_record_id")
        local += check_source(row, known) + check_pages_ids(row) + check_link(row)
        errors.extend(f"row {number} ({rid or 'no-id'}): {msg}" for msg in local)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", required=True, type=Path)
    parser.add_argument("--sources", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        records, sources = read_records(args.index), read_records(args.sources)
        errors = validate_records(records, sources)
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        print(json.dumps({"status": "INPUT_ERROR", "errors": [str(exc)]}, ensure_ascii=False))
        return 2
    counts = dict(sorted(Counter(text(r.get("record_type")) for r in records).items()))
    print(json.dumps({"status": "FAIL" if errors else "PASS", "record_count": len(records),
                      "source_count": len(sources), "counts_by_type": counts,
                      "errors": errors}, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
