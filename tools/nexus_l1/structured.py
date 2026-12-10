"""Stage 2 - STRUCTURED PARSE: rule-based clause segmentation and clause-ID assignment.

Clause id grammar:  <DOC_ID>#<section>[(<para>)][:<kind-suffix>]
  heading   SAMPLE-EC5#6.1.2
  paragraph SAMPLE-EC5#6.1.2(3)         (EC style "(3)" / "(3)P")
  formula   SAMPLE-EC5#6.1.2:eq(6.11)
  table     SAMPLE-EC5#3.1:tab(3.1) or SAMPLE#TABLES:tab(1a):part2
  note      SAMPLE-EC5#6.1.2(3):note1
  annex     SAMPLE-EC5#B  / SAMPLE-EC5#B.2(1)

Table context (v0.2.1): after "Tabelle N"/"Table N" all following blocks belong to that table
until an explicit markdown heading, a numbered heading that is a structural SUCCESSOR of the current section, an annex,
a "(n)" paragraph, a note, a new table or long prose. Numbered table rows ("1 Decke A") are
therefore never promoted to section headings. Every non-TOC source block ends up in exactly
one clause (see block_coverage).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .common import Block, Clause

RE_HEADING = re.compile(r"^(?:#+\s*)?((?:[A-Z]\.)?\d+(?:\.\d+){0,5})\s+(\S.*)$")
RE_ANNEX = re.compile(r"^(?:#+\s*)?(?:Annex|Anhang)\s+([A-Z])\b\s*(.*)$")
RE_PARA = re.compile(r"^\((\d+)\)(P?)\s+")
RE_NOTE = re.compile(r"^(?:NOTE|ANMERKUNG)\s*(\d*)", re.I)
RE_TABLE = re.compile(r"^(?:Table|Tabelle)\s+((?:[A-Z]\.)?\d+(?:\.\d+)*[a-z]?)\b", re.I)
RE_EQNO = re.compile(r"\(((?:[A-Z]\.)?\d+\.\d+[a-z]?)\)\s*$")
RE_TOC = re.compile(r"(\.{4,}|…)\s*\d{1,4}\s*$")
UNITS = {"mpa", "mm", "cm", "m", "kn", "kn/m", "kn/m²", "n/mm²", "n/mm2", "%", "°c", "kg", "min", "h", "m²", "m2"}
MODAL_HINT = re.compile(r"\b(gilt|gelten|ist|sind|muss|müssen|darf|dürfen|shall|should|may|must)\b", re.I)
MAX_TOP_SECTION = 20
TABLE_ROW_MAX_CHARS = 160            # longer unnumbered prose ends an open table


@dataclass
class _State:
    section: str = "0"
    path: tuple[str, ...] = ()
    para: str | None = None
    notes: int = 0
    table: str | None = None         # number of the open table, None = no table context


def _update_heading(st: _State, section: str, title: str) -> None:
    depth = section.count(".") + 1
    st.path = tuple(st.path[: depth - 1]) + (f"{section} {title}".strip(),)
    st.section, st.para, st.notes, st.table = section, None, 0, None


def _inc(part: str) -> str:
    """Next sibling number/letter: '2' -> '3', 'B' -> 'C'."""
    if part.isdigit():
        return str(int(part) + 1)
    return chr(ord(part) + 1) if len(part) == 1 and part.isalpha() else ""


def is_successor(current: str, candidate: str) -> bool:
    """True if candidate is the first child or a next sibling of current or of an ancestor.

    current 2.2 -> allowed 2.2.1, 2.3, 3 ; not 1, 2, 2.1, 5 (gap) ."""
    cur, cand = current.split("."), candidate.split(".")
    if cand == cur + ["1"]:
        return True
    for i in range(len(cur)):
        if len(cand) == i + 1 and cand[:i] == cur[:i] and cand[i] == _inc(cur[i]):
            return True
    return False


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


def _table_row(t: str, st: _State) -> bool:
    """Inside an open table: does this block belong to the table (row, header, value line)?"""
    if st.table is None or t.startswith("#"):              # explicit markdown heading ends the table
        return False
    if (m := RE_HEADING.match(t)) and _plausible_section(m.group(1), m.group(2)):
        return not is_successor(st.section, m.group(1))       # numbered row, not a real heading
    if RE_ANNEX.match(t) or RE_PARA.match(t) or RE_NOTE.match(t) or RE_EQNO.search(t):
        return False
    return len(t) <= TABLE_ROW_MAX_CHARS


def classify(block: Block, st: _State) -> tuple[str, str, str | None]:
    """Return (kind, section, para) and advance state. Fixed rule order, layout-free."""
    t = block.text_norm
    if RE_TOC.search(t):
        return "toc", st.section, None
    if m := RE_TABLE.match(t):
        st.table = m.group(1)                                 # new or continued table ("Fortsetzung")
        return "table", st.section, st.para
    if _table_row(t, st):
        return "table", st.section, st.para
    st.table = None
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
    if m := RE_TABLE.match(t):
        # A wrapped reference to a subtable in running prose is not its caption.
        if m[1][-1].isalpha() and t.endswith(".") and not t[m.end():].lstrip().startswith(":"):
            return "paragraph", st.section, st.para
        return "table", st.section, st.para
    if RE_EQNO.search(t):
        return "formula", st.section, st.para
    return "paragraph", st.section, st.para


def _clause_id(doc_id: str, kind: str, section: str, para: str | None, block: Block, st: _State) -> str:
    base = f"{doc_id}#{section}" + (f"({para.rstrip('P')})" if para else "")
    if kind == "note":
        return f"{base}:note{st.notes}"
    if kind == "table" and st.table:
        return f"{doc_id}#{section}:tab({st.table})"
    if kind == "formula" and (m := RE_EQNO.search(block.text_norm)):
        return f"{base}:eq({m.group(1)})"
    return base


def _inline_row(b: Block, section: str) -> bool:
    """Conservative fallback for a numbered list below a plain-text caption."""
    m = RE_HEADING.match(b.text_norm)
    if not m or not m[1].isdigit() or b.text_norm.startswith("#"):
        return False
    parent = section.split(".")[0]
    # A real successor (2 -> 3) and numbered prose must still advance the outline.
    return (parent.isdigit() and int(m[1]) <= int(parent)
            and not _is_body(b, m[2]) and not RE_EQNO.search(b.text_norm))


def structure(blocks: list[Block], doc_id: str) -> list[Clause]:
    """Group blocks into clauses. Continuation blocks are merged into the open clause id."""
    st, out, by_id = _State(), [], {}
    table = None
    parts: dict[str, int] = {}
    captions: set[str] = set()
    for b in blocks:
        anchor = {"page": b.page, "line": b.line, "line_end": b.line_end or b.line}
        # Intercept rows BEFORE classify() changes heading state. Separate
        # evidence spans avoid supporting a claim with numbers from other rows.
        if b.table_label or (table and _inline_row(b, st.section)):
            if b.table_label:
                table = None
                section, path = "TABLES", []
                base = f"{doc_id}#{section}:tab({b.table_label})"
            else:
                section, path, base = st.section, list(st.path), table
            # Reserve the bare ID for the caption even when extracted last.
            caption = RE_TABLE.match(b.text_norm)
            if caption and caption[1] == b.table_label and base not in captions:
                cid = base
                captions.add(base)
            else:
                parts[base] = parts.get(base, 0) + 1
                cid = f"{base}:part{parts[base]}"
            out.append(Clause(cid, doc_id, section, None, "table", path, b.text_raw, [b.block_hash], anchor))
            continue
        table = None
        kind, section, para = classify(b, st)
        if kind == "toc":
            continue                                       # table of contents is never content
        cid = _clause_id(doc_id, kind, section, para, b, st)
        if kind == "table":
            table = cid
        if cid in by_id and kind in ("heading", "annex"):
            old = by_id.pop(cid)                           # later heading wins position/anchor,
            out.remove(old)                                # earlier blocks are carried over (no loss)
            prev_text, prev_hashes = old.text + "\n", old.block_hashes
        else:
            prev_text, prev_hashes = "", []
        if cid in by_id and kind in ("paragraph", "formula", "table", "note"):
            c = by_id[cid]
            c.text += "\n" + b.text_raw
            c.block_hashes.append(b.block_hash)
            c.anchor["line_end"] = anchor["line_end"]
            if b.page != c.anchor["page"]:
                c.anchor["page_end"] = b.page
            continue
        c = Clause(cid, doc_id, section, para, kind, list(st.path), b.text_raw, [b.block_hash], anchor)
            c.anchor["line_end"] = b.line
            if b.page != c.anchor["page"]:
                c.anchor["page_end"] = b.page              # multi-page clause/table
            continue
        c = Clause(cid, doc_id, section, para, kind, list(st.path), prev_text + b.text_raw,
                   prev_hashes + [b.block_hash], {"page": b.page, "line": b.line, "line_end": b.line})
        by_id[cid] = c
        out.append(c)
    return out


def block_coverage(blocks: list[Block], clauses: list[Clause]) -> dict[str, int]:
    """Provenance invariant: every non-TOC source block appears exactly once in the clauses."""
    from collections import Counter
    toc = sum(RE_TOC.search(b.text_norm) is not None for b in blocks)
    want = Counter(b.block_hash for b in blocks if not RE_TOC.search(b.text_norm))
    have = Counter(h for c in clauses for h in c.block_hashes)
    return {"blocks": sum(want.values()), "toc_skipped": toc,
            "missing": sum((want - have).values()), "duplicated": sum((have - want).values())}
