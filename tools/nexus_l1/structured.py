"""Stage 2 - STRUCTURED PARSE: rule-based clause segmentation and clause-ID assignment.

Clause id grammar:  <DOC_ID>#<section>[(<para>)][:<kind-suffix>]
  heading   SAMPLE-EC5#6.1.2
  paragraph SAMPLE-EC5#6.1.2(3)         (EC style "(3)" / "(3)P")
  formula   SAMPLE-EC5#6.1.2:eq(6.11)
  table     SAMPLE-EC5#3.1:tab(3.1)
  note      SAMPLE-EC5#6.1.2(3):note1
  annex     SAMPLE-EC5#B  / SAMPLE-EC5#B.2(1)
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .common import Block, Clause

RE_HEADING = re.compile(r"^(?:#+\s*)?((?:[A-Z]\.)?\d+(?:\.\d+){0,5})\s+(\S.*)$")
RE_ANNEX = re.compile(r"^(?:#+\s*)?(?:Annex|Anhang)\s+([A-Z])\b\s*(.*)$")
RE_PARA = re.compile(r"^\((\d+)\)(P?)\s+")
RE_NOTE = re.compile(r"^(?:NOTE|ANMERKUNG)\s*(\d*)", re.I)
RE_TABLE = re.compile(r"^(?:Table|Tabelle)\s+((?:[A-Z]\.)?\d+(?:\.\d+)*)", re.I)
RE_EQNO = re.compile(r"\(((?:[A-Z]\.)?\d+\.\d+[a-z]?)\)\s*$")
RE_TOC = re.compile(r"(\.{4,}|…)\s*\d{1,4}\s*$")
UNITS = {"mpa", "mm", "cm", "m", "kn", "kn/m", "kn/m²", "n/mm²", "n/mm2", "%", "°c", "kg", "min", "h", "m²", "m2"}
MODAL_HINT = re.compile(r"\b(gilt|gelten|ist|sind|muss|müssen|darf|dürfen|shall|should|may|must)\b", re.I)
MAX_TOP_SECTION = 20


@dataclass
class _State:
    section: str = "0"
    path: tuple[str, ...] = ()
    para: str | None = None
    notes: int = 0


def _update_heading(st: _State, section: str, title: str) -> None:
    depth = section.count(".") + 1
    st.path = tuple(st.path[: depth - 1]) + (f"{section} {title}".strip(),)
    st.section, st.para, st.notes = section, None, 0


def _plausible_section(sec: str, title: str) -> bool:
    """Reject numbers that are values ('50 MPa'), page numbers or out-of-range sections."""
    top = sec.split(".")[0]
    first = title.split()[0].lower().rstrip(".,;:") if title.split() else ""
    return ((not top.isdigit() or 0 < int(top) <= MAX_TOP_SECTION) and first not in UNITS
            and title[:1].isalpha())


def _is_body(block: Block, title: str) -> bool:
    """Numbered clause with body text (OIB/ÖNORM style '3.1.2 Brandabschnitte ... dürfen ...')."""
    t = block.text_norm
    return len(t) > 80 or "\n" in block.text_raw.strip() or t.endswith((":", ".")) or bool(MODAL_HINT.search(title))


def classify(block: Block, st: _State) -> tuple[str, str, str | None]:
    """Return (kind, section, para) and advance state. Fixed rule order, layout-free."""
    t = block.text_norm
    if RE_TOC.search(t):
        return "toc", st.section, None
    if m := RE_ANNEX.match(t):
        _update_heading(st, m.group(1), m.group(2) or f"Annex {m.group(1)}")
        return "annex", st.section, None
    if (m := RE_HEADING.match(t)) and not RE_EQNO.search(t) and _plausible_section(m.group(1), m.group(2)):
        body = _is_body(block, m.group(2))
        _update_heading(st, m.group(1), m.group(2)[:60] if body else m.group(2))
        return ("paragraph" if body else "heading"), st.section, None
    if m := RE_PARA.match(t):
        st.para, st.notes = m.group(1) + m.group(2), 0
        return "paragraph", st.section, st.para
    if RE_NOTE.match(t):
        st.notes += 1
        return "note", st.section, st.para
    if RE_TABLE.match(t):
        return "table", st.section, st.para
    if RE_EQNO.search(t):
        return "formula", st.section, st.para
    return "paragraph", st.section, st.para


def _clause_id(doc_id: str, kind: str, section: str, para: str | None, block: Block, st: _State) -> str:
    base = f"{doc_id}#{section}" + (f"({para.rstrip('P')})" if para else "")
    if kind == "note":
        return f"{base}:note{st.notes}"
    if kind == "table" and (m := RE_TABLE.match(block.text_norm)):
        return f"{doc_id}#{section}:tab({m.group(1)})"
    if kind == "formula" and (m := RE_EQNO.search(block.text_norm)):
        return f"{base}:eq({m.group(1)})"
    return base


def structure(blocks: list[Block], doc_id: str) -> list[Clause]:
    """Group blocks into clauses. Continuation blocks are merged into the open clause id."""
    st, out, by_id = _State(), [], {}
    for b in blocks:
        kind, section, para = classify(b, st)
        if kind == "toc":
            continue                                       # table of contents is never content
        cid = _clause_id(doc_id, kind, section, para, b, st)
        if cid in by_id and kind in ("heading", "annex"):
            out.remove(by_id.pop(cid))                     # later (body) heading wins over earlier one
        if cid in by_id and kind in ("paragraph", "formula", "table", "note"):
            c = by_id[cid]
            c.text += "\n" + b.text_raw
            c.block_hashes.append(b.block_hash)
            c.anchor["line_end"] = b.line
            continue
        c = Clause(cid, doc_id, section, para, kind, list(st.path), b.text_raw,
                   [b.block_hash], {"page": b.page, "line": b.line, "line_end": b.line})
        by_id[cid] = c
        out.append(c)
    return out
