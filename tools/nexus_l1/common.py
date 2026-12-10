"""Shared helpers: hashing, canonical JSON, text normalisation."""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

CLASSES = ("public", "internal", "confidential", "restricted", "unknown")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def canonical_json(obj: Any) -> str:
    """Sorted keys, compact separators, UTF-8: hash-stable serialisation."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def utf8_stdio() -> None:
    """Force UTF-8 on stdout/stderr (Windows cp1252 console, PowerShell/cmd redirection, pipes).

    Without this, printing γ/ß/≤ raises UnicodeEncodeError -> traceback exit 1, which hides
    the real exit code (0/2/11/12/13). Idempotent; streams without reconfigure() are left as is."""
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if reconf is not None:
            reconf(encoding="utf-8", errors="strict")


def emit_json(obj: Any, out: Path | None = None) -> None:
    """Pretty UTF-8 JSON to stdout, or to a file (written as UTF-8 bytes, LF, no BOM)."""
    text = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    if out is None:
        sys.stdout.write(text)
        sys.stdout.flush()
    else:
        out.write_bytes(text.encode("utf-8"))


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
