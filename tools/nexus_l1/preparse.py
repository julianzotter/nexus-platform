"""Stage 1 - PREPARSE: load source, split into anchored blocks, normalise.

Supported: .md/.txt (anchor = line), .pdf via pypdf (anchor = page + line).
De-hyphenates line breaks ("Holz-\\nbau" -> "Holzbau") in text_raw joins only at block build.
"""
from __future__ import annotations

from pathlib import Path

from .common import Block


class UnsupportedFormat(ValueError):
    pass


def _pdf_pages(path: Path) -> list[str]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise UnsupportedFormat("pypdf not installed") from exc
    reader = PdfReader(str(path))
    return [(p.extract_text() or "") for p in reader.pages]


def load_pages(path: Path) -> list[str]:
    """Return one string per page (text files = one page)."""
    suffix = path.suffix.lower()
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
    import re
    s = line.strip()
    return (not s) or bool(re.match(r"^(#+\s|\d+(\.\d+)*\s+\S|\(\d+\)P?\s|NOTE|ANMERKUNG|Tab|Annex|Anhang)", s))


def preparse(path: Path) -> list[Block]:
    """Split pages into paragraph blocks; deterministic order page -> line."""
    blocks: list[Block] = []
    for pno, page in enumerate(load_pages(path), start=1):
        buf: list[str] = []
        start = 1
        for lno, line in enumerate(page.splitlines() + [""], start=1):
            if _is_break(line) and buf:
                blocks.append(Block(len(blocks), pno, start, _join_lines(buf)).finalize())
                buf = []
            if line.strip():
                if not buf:
                    start = lno
                buf.append(line)
    return [b for b in blocks if b.text_norm]
