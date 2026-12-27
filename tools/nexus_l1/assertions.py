"""Quantity assertions for the RAG gate: (quantity, operator, value, unit) instead of a bag of numbers.

Limited grammar, no LLM. What cannot be bound is reported as REVIEW, never as support.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .common import normalize

# canonical quantity -> surface forms (lower case). Extend only together with tests.
QUANTITIES: dict[str, str] = {
    "kmod": r"k_?mod\b|modifikationsbeiwert\w*",
    "gamma_m": r"[γg]_?m\b|gamma_?m\b|teilsicherheitsbeiwert\w*",
    "kh": r"k_?h\b|höhenbeiwert\w*",
    "kdef": r"k_?def\b|verformungsbeiwert\w*",
    "deflection": r"durchbiegung\w*",
    "height": r"höhe\b|querschnittshöhe\w*",
    "width": r"breite\b|querschnittsbreite\w*",
    "span": r"spannweite\w*|stützweite\w*",
}
UNITS: dict[str, tuple[str, float]] = {  # unit -> (dimension, factor to base)
    "mm": ("length", 1.0), "cm": ("length", 10.0), "m": ("length", 1000.0),
    "n": ("force", 1.0), "kn": ("force", 1e3), "mn": ("force", 1e6),
    "n/mm²": ("stress", 1.0), "n/mm2": ("stress", 1.0), "mpa": ("stress", 1.0),
    "kn/m²": ("stress", 1e-3), "kn/m2": ("stress", 1e-3), "%": ("ratio", 0.01),
}
_UNIT = "|".join(sorted((re.escape(u) for u in UNITS), key=len, reverse=True))
RE_VALUE = re.compile(rf"(?<![\w.,])(\d+(?:[.,]\d+)?)(?:\s*({_UNIT})(?![\w²]))?(?![\w])", re.I)
RE_QTY = re.compile("|".join(f"(?P<{k}>(?<![\\w]){v})" for k, v in QUANTITIES.items()), re.I)
OPERATORS = [  # first match wins; negated forms before plain forms
    (r"(?:nicht|kein\w*)\s+(?:größer|höher|mehr)\s+als|nicht\s+überschreiten|höchstens|maximal|≤|<=", "<="),
    (r"(?:nicht|kein\w*)\s+(?:kleiner|geringer|weniger)\s+als|nicht\s+unterschreiten|mindestens|minimal|≥|>=", ">="),
    (r"(?:größer|höher|mehr)\s+als|überschreite\w*|>", ">"),
    (r"(?:kleiner|geringer|weniger)(?:\s+als)?|unterschreite\w*|<", "<"),
]
RE_NEG = re.compile(r"\b(?:nicht|kein\w*|nie|niemals|ohne)\b", re.I)
RE_COND = re.compile(r"\b(?:sofern|falls|wenn|außer|ausgenommen|es sei denn|nur)\b[^.;]*", re.I)


@dataclass(frozen=True)
class Assertion:
    quantity: str | None
    op: str
    value: float
    dim: str


def _operator(window: str) -> str:
    for rx, op in OPERATORS:
        if re.search(rx, window, re.I):
            return op
    return "!=" if RE_NEG.search(window) else "="


def extract(text: str) -> list[Assertion]:
    """Bind each number to the nearest preceding quantity of the same sentence part."""
    out: list[Assertion] = []
    for part in re.split(r"(?<=[.;:])\s+", normalize(text)):
        quantities = [(m.start(), m.end(), m.lastgroup) for m in RE_QTY.finditer(part)]
        previous = 0
        for m in RE_VALUE.finditer(part):
            before = [q for q in quantities if q[1] <= m.start()]
            qty = before[-1] if before else None
            start = max(previous, qty[1] if qty else 0)
            dim, factor = UNITS.get((m[2] or "").lower(), ("none", 1.0))
            tail = part[m.end():m.end() + 25]       # "20 mm nicht überschreiten"
            window = part[start:m.start()] + (tail if re.match(r"\s*(?:nicht\s+)?(?:über|unter)schreit", tail) else "")
            out.append(Assertion(qty[2] if qty else None, _operator(window),
                                 round(float(m[1].replace(",", ".")) * factor, 9), dim))
            previous = m.end()
    return out


def compare(claim: str, source: str) -> tuple[list[str], list[str], list[str]]:
    """Return (block reasons, review reasons, notes). Notes never change the status."""
    block, review, notes = [], [], []
    src = extract(source)
    for a in extract(claim):
        label = f"{a.quantity}{a.op}{a.value:g}[{a.dim}]"
        if a.quantity is None:
            review.append(f"R1_QUANTITY_UNBOUND:{a.value:g}")
            continue
        same = [s for s in src if s.quantity == a.quantity]
        if not same:
            block.append(f"G7_QUANTITY_NOT_IN_SOURCE:{label}")
        elif a not in same:
            block.append(f"G7_ASSERTION_MISMATCH:{label}")
        elif len({(s.op, s.value) for s in same}) > 1:
            review.append(f"R2_SOURCE_HAS_SEVERAL_VALUES:{a.quantity}")
    if not extract(claim) and len(RE_NEG.findall(claim)) % 2 != len(RE_NEG.findall(source)) % 2:
        review.append("R3_NEGATION_DIFFERS")
    if RE_COND.search(source) and not RE_COND.search(claim):
        notes.append("N1_CONDITION_OMITTED")
    return block, review, notes
