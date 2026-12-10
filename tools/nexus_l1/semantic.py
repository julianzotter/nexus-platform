"""Stage 3 - SEMANTIC PARSE: deterministic enrichment per clause (no LLM).

Extracts: modality (requirement/recommendation/permission/informative), symbols,
numeric values with units, cross references, NDP flag and domain tags.
"""
from __future__ import annotations

import re
from typing import Any

from .common import Clause, normalize

MODAL = [  # first match wins, order = strength
    ("requirement", r"\b(shall|must|muss|müssen|ist\s+\S+\s+zu|sind\s+\S+\s+zu|darf\s+nicht)\b"),
    ("recommendation", r"\b(should|sollte|sollten|empfohlen)\b"),
    ("permission", r"\b(may|darf|dürfen|kann|können)\b"),
]
RE_SYMBOL = re.compile(r"(?<![\w])(γ[A-Za-z]{0,3}|ψ_?\d|χ|η|λ_?[a-z]{0,4}|k_?(?:mod|def|h|sys|cr|crit|dis|ls|v|m)|[fEG]_[a-z0-9]{1,4}(?:,[a-z0-9]{1,6})*)(?![\w])")
RE_NUM_UNIT = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)?)\s*(N/mm²|N/mm2|kN/m²|kN/m2|kN/m|kNm|kN|MPa|mm|cm|m|%|°C|kg/m³|kg/m3|a|min)?(?![\w])")
RE_XREF = re.compile(r"(?:see|siehe|nach|gemäß|according to|in)\s+((?:[A-Z]\.)?\d+(?:\.\d+)+(?:\s*\(\d+\))?)", re.I)
RE_NDP = re.compile(r"\b(NDP|national(?:ly)? determined|national festgelegt|Nationaler Anhang|National Annex)\b", re.I)
EVIDENCE_KINDS = {"paragraph", "formula", "table"}
TAGS = {
    "timber": r"\b(timber|holz|glulam|bsh|clt|brettsperrholz|vollholz)\b",
    "concrete": r"\b(concrete|beton|bewehrung|reinforcement)\b",
    "fire": r"\b(fire|brand|feuerwiderstand|abbrand|charring)\b",
    "uls": r"\b(ultimate|tragfähigkeit|uls|bemessungswert|design value)\b",
    "sls": r"\b(serviceability|gebrauchstauglichkeit|sls|deflection|durchbiegung)\b",
    "factor": r"\b(k_?mod|k_?def|k_?h|k_?sys|γ_?m|partial factor|teilsicherheitsbeiwert)\b",
}


def modality(kind: str, text: str, para: str | None) -> str:
    if kind == "note":
        return "informative"
    if para and para.endswith("P"):
        return "requirement"          # EC "Principle" marker
    low = text.lower()
    for name, rx in MODAL:
        if re.search(rx, low):
            return name
    return "statement"


def enrich(c: Clause) -> dict[str, Any]:
    text = normalize(c.text)
    nums = [{"value": float(v.replace(",", ".")), "unit": u or None, "raw": f"{v}{(' ' + u) if u else ''}"}
            for v, u in RE_NUM_UNIT.findall(text)]
    return {
        "modality": modality(c.kind, text, c.para),
        "normative": None,            # set in semantic_parse (needs annex status)
        "symbols": sorted(set(RE_SYMBOL.findall(text))),
        "numbers": nums,
        "xrefs": sorted({f"{c.doc_id}#{re.sub(r'\s+', '', x)}" for x in RE_XREF.findall(text)}),
        "ndp": bool(RE_NDP.search(text)),
        "tags": sorted(k for k, rx in TAGS.items() if re.search(rx, text.lower())),
    }


def semantic_parse(clauses: list[Clause], informative_annexes: set[str] | None = None) -> list[Clause]:
    """Attach semantic dict; annexes listed as informative are marked non-normative."""
    informative_annexes = informative_annexes or set()
    for c in clauses:
        c.semantic = enrich(c)
        top = c.section.split(".")[0]
        # evidence-capable = body text of a normative section; headings/notes/preamble never are
        c.semantic["normative"] = (c.kind in EVIDENCE_KINDS and top not in informative_annexes
                                   and c.section != "0")
    return clauses
