"""Verify extracted RECOVERED-7 files against their SHA-256 manifest.

Read-only with respect to source artifacts. Only --out-json is written.
The release gate is deliberately fixed at NO_RELEASE_GO.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


HEX64 = re.compile(r"^[0-9a-f]{64}$")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_expected_items(manifest_path: Path) -> list[dict[str, Any]]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = data.get("items") if isinstance(data, dict) else data
    if not isinstance(items, list) or not items:
        raise ValueError("Manifest must contain a non-empty 'items' list")

    seen: set[str] = set()
    normalized = []
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Manifest item {index} is not an object")
        name = str(item.get("name") or "").strip()
        if not name or Path(name).name != name or name in {".", ".."}:
            raise ValueError(f"Manifest item {index} has an unsafe filename: {name!r}")
        key = name.casefold()
        if key in seen:
            raise ValueError(f"Duplicate manifest filename (case-insensitive): {name}")
        seen.add(key)

        sha = str(item.get("sha256_expected") or "").strip().lower()
        if not HEX64.fullmatch(sha):
            raise ValueError(f"Invalid SHA-256 for {name}")
        size = item.get("bytes")
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            raise ValueError(f"Invalid expected byte count for {name}")
        normalized.append({"name": name, "bytes": size, "sha256_expected": sha})
    return normalized


def verify_recovered_7(
    extracted_dir: Path, manifest_path: Path, out_json: Path | None = None
) -> dict[str, Any]:
    root = extracted_dir.resolve(strict=True)
    manifest = manifest_path.resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(root)
    if not manifest.is_file():
        raise FileNotFoundError(manifest)

    expected_items = load_expected_items(manifest)
    indexed: dict[str, list[Path]] = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            continue
        if path.is_file() and path.resolve() != manifest:
            indexed.setdefault(path.name.casefold(), []).append(path)

    results = []
    counts = {"EXACT_MATCH": 0, "MISSING": 0, "AMBIGUOUS": 0,
              "SIZE_MISMATCH": 0, "HASH_MISMATCH": 0}
    for item in expected_items:
        name, expected_bytes, expected_sha = item["name"], item["bytes"], item["sha256_expected"]
        matches = indexed.get(name.casefold(), [])
        if not matches:
            result = {"name": name, "status": "MISSING", "bytes_actual": None,
                      "bytes_expected": expected_bytes, "sha256_actual": None,
                      "sha256_expected": expected_sha, "hash_match": False,
                      "matched_path": None}
        elif len(matches) != 1:
            result = {"name": name, "status": "AMBIGUOUS", "bytes_actual": None,
                      "bytes_expected": expected_bytes, "sha256_actual": None,
                      "sha256_expected": expected_sha, "hash_match": False,
                      "matched_paths": [str(p) for p in matches]}
        else:
            target = matches[0]
            actual_bytes = target.stat().st_size
            actual_sha = sha256_file(target)
            if actual_bytes != expected_bytes:
                status = "SIZE_MISMATCH"
            elif actual_sha != expected_sha:
                status = "HASH_MISMATCH"
            else:
                status = "EXACT_MATCH"
            result = {"name": name, "status": status, "bytes_actual": actual_bytes,
                      "bytes_expected": expected_bytes, "sha256_actual": actual_sha,
                      "sha256_expected": expected_sha, "hash_match": actual_sha == expected_sha,
                      "matched_path": str(target)}
        counts[result["status"]] += 1
        results.append(result)

    all_verified = counts["EXACT_MATCH"] == len(expected_items)
    report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "extracted_dir": str(root),
        "manifest_path": str(manifest),
        "expected_count": len(expected_items),
        "counts": counts,
        "exact_match_count": counts["EXACT_MATCH"],
        "all_verified": all_verified,
        "release_gate": "NO_RELEASE_GO",
        "results": results,
    }
    if out_json:
        destination = Path(out_json)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=destination.name + ".", suffix=".tmp",
                                        dir=destination.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
                json.dump(report, stream, indent=2, ensure_ascii=False)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp_name, destination)
        except Exception:
            try:
                os.unlink(tmp_name)
            except FileNotFoundError:
                pass
            raise
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extracted-dir", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out-json")
    args = parser.parse_args()
    report = verify_recovered_7(Path(args.extracted_dir), Path(args.manifest),
                                 Path(args.out_json) if args.out_json else None)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["all_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
