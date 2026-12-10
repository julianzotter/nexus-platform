"""OCR path for font-encoded PDFs (QualityError / exit 13), e.g. EN 1995-1-1.

Engine: Poppler `pdftoppm` (PDF -> PNG) + Tesseract CLI (PNG -> text). No Python OCR deps.
Output: one text string per page, fed into the normal preparse cleaning (repeated lines, glyphs).
Provenance: engine versions, language, dpi go into the package config -> part of the root hash.
OCR text stays local (data/ is gitignored); licensed norm text is never committed.

Status: PREPARED (v0.2.1 BETA). Not yet validated on EN 1995-1-1; accuracy gate = gold set.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

DEFAULT_LANG = "deu+eng"
DEFAULT_DPI = 300


class OcrUnavailable(RuntimeError):
    """Exit 13 stays: OCR requested but pdftoppm/tesseract not installed."""


def _tool(name: str) -> str:
    path = shutil.which(name)
    if path is None:
        raise OcrUnavailable(f"{name} not found - install Poppler + Tesseract (lang {DEFAULT_LANG})")
    return path


def engine_info(lang: str = DEFAULT_LANG, dpi: int = DEFAULT_DPI) -> dict[str, str | int]:
    """Versions for provenance; raises OcrUnavailable if a tool is missing."""
    tess = subprocess.run([_tool("tesseract"), "--version"], capture_output=True, text=True, check=False)
    pop = subprocess.run([_tool("pdftoppm"), "-v"], capture_output=True, text=True, check=False)
    first = (tess.stdout or tess.stderr).splitlines()[0].strip()
    return {"engine": "tesseract", "tesseract": first, "pdftoppm": (pop.stderr or pop.stdout).splitlines()[0].strip(),
            "lang": lang, "dpi": dpi}


def ocr_pages(pdf: Path, lang: str = DEFAULT_LANG, dpi: int = DEFAULT_DPI,
              first: int | None = None, last: int | None = None) -> list[str]:
    """Rasterise each page and OCR it; deterministic page order. --psm 4 = single column, variable sizes."""
    pdftoppm, tesseract = _tool("pdftoppm"), _tool("tesseract")
    with tempfile.TemporaryDirectory(prefix="nexus_ocr_") as tmp:
        cmd = [pdftoppm, "-r", str(dpi), "-png", "-gray"]
        if first:
            cmd += ["-f", str(first)]
        if last:
            cmd += ["-l", str(last)]
        subprocess.run([*cmd, str(pdf), str(Path(tmp) / "p")], check=True, capture_output=True)
        pages = []
        for img in sorted(Path(tmp).glob("p-*.png"), key=lambda p: int(p.stem.split("-")[-1])):
            r = subprocess.run([tesseract, str(img), "stdout", "-l", lang, "--psm", "4"],
                               check=True, capture_output=True)
            pages.append(r.stdout.decode("utf-8"))
        return pages
