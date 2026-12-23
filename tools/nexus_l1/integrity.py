"""Package integrity at load time. Mirrors the hash contract of index.package_files().

Hashes are taken over the decoded text with normalised line ends, because packages written on
Windows before this check existed carry CRLF although their manifest hash was built from LF.
A self-consistent package proves integrity, not origin: pass expected_root from a trusted place.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from .common import canonical_json, sha256_text

DATA_FILES = ("bm25.json", "clause_index.json", "clauses.jsonl")


class PackageIntegrityError(RuntimeError):
    """Package content does not match its manifest or the expected root (message = reason code)."""


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise PackageIntegrityError(f"G0_FILE_UNREADABLE:{path.name}") from exc


def _json(text: str, name: str) -> Any:
    try:
        return json.loads(text)
    except ValueError as exc:
        raise PackageIntegrityError(f"G0_INVALID_JSON:{name}") from exc


def _check_root(pkg_dir: Path, manifest: dict[str, Any], expected_root: str | None) -> None:
    meta = {k: v for k, v in manifest.items() if k not in ("files", "root_hash", "counts")}
    root = sha256_text(canonical_json({"files": manifest["files"], "meta": meta}))
    if manifest.get("root_hash") != root:
        raise PackageIntegrityError("G0_ROOT_HASH_MISMATCH")
    if pkg_dir.name.startswith("pkg-") and pkg_dir.name != f"pkg-{root[:16]}":
        raise PackageIntegrityError("G0_DIRECTORY_NAME_MISMATCH")
    if expected_root is not None and root != expected_root:
        raise PackageIntegrityError("G0_EXPECTED_ROOT_MISMATCH")


def _check_references(clauses: list[dict[str, Any]], index: dict[str, Any], bm25: dict[str, Any],
                      counts: Any) -> None:
    ids = [c["clause_id"] for c in clauses]
    if len(set(ids)) != len(ids):
        raise PackageIntegrityError("G0_DUPLICATE_CLAUSE_ID")
    posted = {cid for rows in bm25["postings"].values() for cid, _ in rows}
    if set(index) != set(ids) or set(bm25["dl"]) != set(ids) or not posted <= set(ids):
        raise PackageIntegrityError("G0_BROKEN_REFERENCE")
    if counts != dict(Counter(c["kind"] for c in clauses)):
        raise PackageIntegrityError("G0_COUNTS_MISMATCH")


def load_verified(pkg_dir: Path, expected_root: str | None = None
                  ) -> tuple[dict[str, Any], dict[str, Any], dict[str, dict[str, Any]]]:
    """Return (manifest, bm25, clauses by id) or raise PackageIntegrityError."""
    pkg_dir = Path(pkg_dir).resolve()
    manifest = _json(_read(pkg_dir / "manifest.json"), "manifest.json")
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), dict):
        raise PackageIntegrityError("G0_MANIFEST_STRUCTURE")
    if tuple(sorted(manifest["files"])) != DATA_FILES:          # fixed names: no path from the manifest is opened
        raise PackageIntegrityError("G0_FILE_LIST_MISMATCH")
    texts = {name: _read(pkg_dir / name) for name in DATA_FILES}
    for name, text in texts.items():
        if sha256_text(text) != manifest["files"][name]:
            raise PackageIntegrityError(f"G0_FILE_HASH_MISMATCH:{name}")
    _check_root(pkg_dir, manifest, expected_root)
    # split("\n"), not splitlines(): U+2028/U+0085 are legal inside JSON strings
    clauses = [_json(row, "clauses.jsonl") for row in texts["clauses.jsonl"].split("\n") if row]
    bm25 = _json(texts["bm25.json"], "bm25.json")
    try:
        _check_references(clauses, _json(texts["clause_index.json"], "clause_index.json"), bm25,
                          manifest.get("counts"))
    except (KeyError, TypeError, ValueError) as exc:
        raise PackageIntegrityError("G0_PACKAGE_STRUCTURE") from exc
    return manifest, bm25, {c["clause_id"]: c for c in clauses}
