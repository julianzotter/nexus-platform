"""Stage 1 - PREPARSE: load source, split into anchored blocks, normalise.

Supported: .md/.txt (anchor = line), .pdf via pypdf (anchor = page + line).
De-hyphenates line breaks ("Holz-\\nbau" -> "Holzbau") in text_raw joins only at block build.
"""
from __future__ import annotations

from pathlib import Path

import re
from collections import Counter
from dataclasses import dataclass, field

from .common import Block

STOPWORDS = {"der", "die", "das", "und", "ist", "mit", "für", "von", "den", "des", "nicht", "werden",
             "the", "and", "of", "to", "is", "in", "be", "for", "shall", "may", "with", "a"}
RE_GLYPH = re.compile(r"/g(\d{1,4})")
REPEAT_SHARE, REPEAT_MIN_PAGES, REPEAT_MIN_LEN = 0.6, 4, 12
GARBLED_MAX_SHARE = 0.5
RE_EQ_END = re.compile(r"\S.*\(\d+\.\d+[a-zA-Z]?\)\s*$")


class UnsupportedFormat(ValueError):
    pass


class QualityError(RuntimeError):
    """Exit 13: extracted text unusable (e.g. font-encoded/garbled PDF) -> OCR path required."""


@dataclass
class Quality:
    pages: int = 0
    removed_repeated_lines: int = 0
    glyph_tokens: int = 0
    garbled_pages: list[int] = field(default_factory=list)

    @property
    def garbled_share(self) -> float:
        return len(self.garbled_pages) / self.pages if self.pages else 0.0


def _repeated_lines(pages: list[str]) -> set[str]:
    """Running headers/footers/watermarks: same line on >= 60 % of pages (never kept, never hashed)."""
    if len(pages) < REPEAT_MIN_PAGES:
        return set()
    c: Counter[str] = Counter()
    for p in pages:
        c.update({ln.strip() for ln in p.splitlines() if ln.strip()})
    return {ln for ln, n in c.items() if n >= REPEAT_SHARE * len(pages) and len(ln) >= REPEAT_MIN_LEN}


def _is_garbled(page: str) -> bool:
    """Text present but (almost) no stopwords -> font-encoding problem, needs OCR."""
    words = re.findall(r"[A-Za-zÄÖÜäöüß]+", page.lower())
    if len(words) < 30:
        return False
    return sum(w in STOPWORDS for w in words) / len(words) < 0.02


def clean_pages(pages: list[str]) -> tuple[list[str], Quality]:
    q = Quality(pages=len(pages))
    rep = _repeated_lines(pages)
    out = []
    for no, p in enumerate(pages, start=1):
        kept = [ln for ln in p.splitlines() if ln.strip() not in rep]
        q.removed_repeated_lines += len(p.splitlines()) - len(kept)
        text = "\n".join(kept)
        q.glyph_tokens += len(RE_GLYPH.findall(text))
        text = RE_GLYPH.sub(lambda m: f"⟨g{m.group(1)}⟩", text)     # unmapped symbol, kept visible
        if _is_garbled(text):
            q.garbled_pages.append(no)
        out.append(text)
    return out, q


def _pdf_pages(path: Path) -> list[str]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise UnsupportedFormat("pypdf not installed") from exc
    reader = PdfReader(str(path))
    return [(p.extract_text() or "") for p in reader.pages]


def load_pages(path: Path, ocr: bool = False) -> list[str]:
    """Return one string per page (text files = one page). ocr=True: PDF via pdftoppm + Tesseract."""
    suffix = path.suffix.lower()
    if ocr and suffix == ".pdf":
        from .ocr import ocr_pages
        return ocr_pages(path)
    if suffix in {".md", ".txt"}:
        return [path.read_text(encoding="utf-8")]
    if suffix == ".pdf":
        return _pdf_pages(path)
    raise UnsupportedFormat(f"format not supported: {suffix}")


def _join_lines(lines: list[str]) -> str:
    out = ""
    for ln in lines:
        ln = ln.rstrip()
        if out.endswith("-") and ln[:1].islower():
            out = out[:-1] + ln.lstrip()          # de-hyphenate
        else:
            out = (out + "\n" + ln) if out else ln
    return out


def _is_break(line: str) -> bool:
    """Blank line, or a new structural start (heading/paragraph no.) begins a block."""
    s = line.strip()
    return (not s) or bool(re.match(r"^(#+\s|\d+(\.\d+)*\s+\S|\(\d+\)P?\s|NOTE|ANMERKUNG|Tab|Annex|Anhang)", s))


def preparse(path: Path, quality: Quality | None = None, ocr: bool = False) -> list[Block]:
    """Clean pages, split into paragraph blocks; deterministic order page -> line.

    Raises QualityError when more than half of the pages are garbled (OCR required)."""
    pages, q = clean_pages(load_pages(path, ocr))
    if quality is not None:
        quality.__dict__.update(q.__dict__)
    if q.garbled_share > GARBLED_MAX_SHARE:
        raise QualityError(f"{len(q.garbled_pages)}/{q.pages} pages garbled (font encoding) - OCR required"
                           + ("" if ocr else ", rerun ingest with --ocr"))
    blocks: list[Block] = []
    for pno, page in enumerate(pages, start=1):
        buf: list[str] = []
        start = 1
        for lno, line in enumerate(page.splitlines() + [""], start=1):
            eq_line = bool(RE_EQ_END.search(line))
            if (_is_break(line) or eq_line) and buf:
                blocks.append(Block(len(blocks), pno, start, _join_lines(buf)).finalize())
                buf = []
            if line.strip():
                if not buf:
                    start = lno
                buf.append(line)
            if eq_line and buf:                              # numbered equation = own block
                blocks.append(Block(len(blocks), pno, start, _join_lines(buf)).finalize())
                buf = []
    return [b for b in blocks if b.text_norm]
