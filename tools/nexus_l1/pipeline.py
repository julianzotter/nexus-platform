"""CoT ingestion pipeline: each stage writes a step record (input hash -> output hash)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import __version__
from .common import CLASSES, canonical_json, sha256_bytes, sha256_text
from .index import package_files, write_package
from .preparse import Quality, preparse
from .semantic import semantic_parse
from .structured import block_coverage, structure


class GovernanceError(RuntimeError):
    """Exit 11: decision missing/invalid or hash mismatch (source-governance contract)."""


def _check_decision(src_hash: str, classification: str, decision: Path | None) -> str:
    if decision is None:
        if classification not in CLASSES:
            raise GovernanceError(f"invalid classification {classification!r}")
        return "restricted" if classification == "unknown" else classification   # fail-closed
    d = json.loads(decision.read_text(encoding="utf-8"))
    if d.get("source", {}).get("sha256") != src_hash:
        raise GovernanceError("decision sha256 does not match source")
    return d.get("classification", "restricted")


def ingest(src: Path, doc_id: str, out_dir: Path, classification: str = "unknown",
           decision: Path | None = None, informative_annexes: tuple[str, ...] = (), ocr: bool = False) -> Path:
    """PREPARSE -> STRUCTURED -> SEMANTIC -> INDEX. Identical input+config => identical root_hash."""
    src_hash = sha256_bytes(src.read_bytes())
    cls = _check_decision(src_hash, classification, decision)
    config: dict[str, Any] = {"doc_id": doc_id, "informative_annexes": sorted(informative_annexes),
                              "version": __version__}
    if ocr:
        from .ocr import engine_info
        config["ocr"] = engine_info()                        # OCR engine/lang/dpi are part of the root hash
    quality = Quality()
    blocks = preparse(src, quality, ocr)
    clauses = structure(blocks, doc_id)
    coverage = block_coverage(blocks, clauses)              # provenance invariant (missing/duplicated = 0)
    clauses = semantic_parse(clauses, set(informative_annexes))
    steps: list[dict[str, Any]] = [
        {"step": "preparse", "in": src_hash, "out": sha256_text(canonical_json([b.block_hash for b in blocks]))},
        {"step": "structured", "out": sha256_text(canonical_json([c.clause_id for c in clauses]))},
        {"step": "semantic", "out": sha256_text(canonical_json([c.semantic for c in clauses]))},
    ]
    meta = {"source_name": src.name, "source_sha256": src_hash, "classification": cls,
            "config_sha256": sha256_text(canonical_json(config)), "config": config, "steps": steps,
            "quality": {"pages": quality.pages, "removed_repeated_lines": quality.removed_repeated_lines,
                        "glyph_tokens": quality.glyph_tokens, "garbled_pages": len(quality.garbled_pages)},
            "coverage": coverage}
    return write_package(package_files(clauses, meta), out_dir)
