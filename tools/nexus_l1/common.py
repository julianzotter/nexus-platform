"""Shared helpers: hashing, canonical JSON, text normalisation."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from typing import Any

CLASSES = ("public", "internal", "confidential", "restricted", "unknown")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def canonical_json(obj: Any) -> str:
    """Sorted keys, compact separators, UTF-8: hash-stable serialisation."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def normalize(text: str) -> str:
    """NFC, collapse whitespace. text_raw is never modified; this builds text_norm."""
    text = unicodedata.normalize("NFC", text)
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text: str) -> list[str]:
    """Lower-case word tokens incl. umlauts, greek letters, digits and decimal numbers."""
    text = normalize(text).lower().replace(",", ".")
    return re.findall(r"[a-zäöüßα-ω0-9]+(?:[._][a-zäöüßα-ω0-9]+)*", text)


@dataclass
class Block:
    """One paragraph-level text block with provenance anchor (preparse output)."""
    idx: int
    page: int
    line: int
    text_raw: str
    text_norm: str = ""
    block_hash: str = ""
    table_label: str | None = None   # only on dedicated PDF table pages

    line_end: int | None = None       # end before dehyphenation

    def finalize(self) -> "Block":
        self.text_norm = normalize(self.text_raw)
        self.block_hash = sha256_text(self.text_raw)
        return self


@dataclass
class Clause:
    """Structured unit addressed by a clause id, e.g. 'SAMPLE-EC5#6.1.2(3)'."""
    clause_id: str
    doc_id: str
    section: str
    para: str | None
    kind: str                     # heading|paragraph|formula|table|note|annex
    heading_path: list[str]
    text: str
    block_hashes: list[str]
    anchor: dict[str, int]
    semantic: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
