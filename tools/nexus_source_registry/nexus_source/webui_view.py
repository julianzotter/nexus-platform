"""Render an inert, offline view of the existing-core source projection.

No source application is fetched or executed. The output is a derived display,
not an authority for source identity, registry registration or engineering release.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

RELEASE = "NO_RELEASE_GO"
SCOPE = "ISOLATED_WEBUI_SLICE"
MARKER = "__NEXUS_PROJECTION_JSON__"


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object key")
        result[key] = value
    return result


def _invalid_constant(value: str) -> None:
    raise ValueError("Non-finite JSON value: " + value)


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise ValueError(label + " must be text")
    return value


def _source_uri(value: Any, provider_id: str) -> str:
    uri = _text(value, "source_uri")
    if not uri or any(ord(char) < 33 for char in uri) or "\\" in uri:
        raise ValueError("Invalid source URI")
    parsed = urlsplit(uri)
    if parsed.scheme != "https" or parsed.netloc not in ("drive.google.com", "docs.google.com"):
        raise ValueError("Source link must use the exact HTTPS Google Drive host")
    ids = parse_qs(parsed.query, keep_blank_values=True).get("id", [])
    path = re.fullmatch(r"/file/d/([A-Za-z0-9_-]+)/view/?", parsed.path)
    valid = (parsed.path == "/open" and ids == [provider_id]) or (
        path is not None and path[1] == provider_id and (not ids or ids == [provider_id]))
    if not valid:
        raise ValueError("Source URI must address its declared provider identity")
    return uri


def _record(row: Any) -> dict[str, Any]:
    if not isinstance(row, dict) or row.get("provider") != "gdrive":
        raise ValueError("A Google Drive source record is required")
    provider_id = _text(row.get("provider_file_id"), "provider_file_id")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", provider_id):
        raise ValueError("Invalid provider identity")
    artifact_id = "gdrive:" + provider_id
    if row.get("source_id") != artifact_id or row.get("artifact_key") != artifact_id:
        raise ValueError("Projection artifact keys disagree")
    digest, size = row.get("sha256"), row.get("size_bytes")
    if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("A full lowercase SHA-256 is required")
    if type(size) is not int or size < 0:
        raise ValueError("size_bytes must be a nonnegative integer")
    if type(row.get("bytes_verified")) is not bool or type(row.get("review_pending")) is not bool:
        raise ValueError("Verification and review flags must be booleans")
    if row.get("engineering_released") is not False or row.get("release") != RELEASE:
        raise ValueError("This isolated view cannot represent an engineering release")
    app_id, p3_ids = row.get("canonical_app_id"), row.get("p3_ids")
    if app_id is not None and (not isinstance(app_id, str) or not app_id.strip()):
        raise ValueError("Invalid app identity")
    if not isinstance(p3_ids, list) or any(not isinstance(item, str) for item in p3_ids):
        raise ValueError("p3_ids must be a list of strings")
    return {
        "artifact_id": artifact_id, "app_id": app_id,
        "title": _text(row.get("title"), "title"),
        "canonical_uri": _source_uri(row.get("source_uri"), provider_id),
        "tags": _text(row.get("reported_keyvalues"), "reported_keyvalues"),
        "identity_status": _text(row.get("identity_state"), "identity_state"),
        "p3_ids": p3_ids, "sha256": digest, "bytes": size,
        "source_verification": "BYTE_VERIFIED" if row["bytes_verified"] else "UNVERIFIED",
        "review_pending": row["review_pending"], "engineering_released": False,
        "release_status": RELEASE,
        "ledger_status": "NOT_EVIDENCED_IN_PROJECTION",
    }


def _projection(raw: bytes) -> dict[str, Any]:
    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_pairs,
                      parse_constant=_invalid_constant)
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int:
        raise ValueError("Invalid projection schema")
    if (data.get("schema_version"), data.get("scope"), data.get("release")) != (1, SCOPE, RELEASE):
        raise ValueError("Projection schema, isolation or release constraint failed")
    if not isinstance(data.get("records"), list):
        raise ValueError("Projection records must be a list")
    return {"schema_version": 1, "derived_cache": True, "release_status": RELEASE,
            "records": [_record(row) for row in data["records"]]}


def _embedded_json(data: dict[str, Any]) -> str:
    value = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    for character, escaped in (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"),
                               ("\u2028", "\\u2028"), ("\u2029", "\\u2029")):
        value = value.replace(character, escaped)
    return value


def render(projection_path: Path, destination: Path) -> dict[str, Any]:
    """Validate and render one source projection to a previously absent file."""
    projection_path, destination = Path(projection_path), Path(destination)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Refusing to overwrite an existing output")
    raw = projection_path.read_bytes()
    data = _projection(raw)
    template = Path(__file__).with_name("webui_template.html").read_text(encoding="utf-8")
    if template.count(MARKER) != 1:
        raise ValueError("Template must have exactly one inert payload marker")
    result = template.replace(MARKER, _embedded_json(data)).encode("utf-8")
    with destination.open("xb") as stream:
        stream.write(result)
    if destination.read_bytes() != result:
        raise ValueError("Rendered HTML readback mismatch")
    return {"output": str(destination), "record_count": len(data["records"]),
            "html_sha256": hashlib.sha256(result).hexdigest(),
            "projection_sha256": hashlib.sha256(raw).hexdigest(),
            "release_status": RELEASE, "render_scope": "OFFLINE_DISPLAY_ONLY"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Render an offline Workbench Library projection")
    parser.add_argument("projection", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(json.dumps(render(args.projection, args.destination), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
