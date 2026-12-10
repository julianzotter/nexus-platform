"""Stage 5 - RAG GATE: retrieval rules + NO_SOURCE_NO_CLAIM enforcement.

Retrieval rules (deterministic):
  R1 explicit clause id in query -> exact lookup first (score = +inf).
  R2 BM25 over clause text; ties broken by clause_id (lexicographic).
  R3 hits below MIN_SCORE are dropped; informative clauses ranked after normative ones.
  R4 xrefs of the top hit are returned as context (not as evidence).
Claim check (every claim must pass all, else BLOCK with reason codes):
  G1 at least one cited clause; G2 every cited id exists; G3 normative claims need a
  normative source; G4 every number in the claim appears in a cited clause;
  G5 governance class permits the target; G6 query-claim token overlap >= MIN_OVERLAP.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .common import normalize, tokenize

MIN_SCORE = 1.0
MIN_OVERLAP = 0.3
RE_CID = re.compile(r"\b([A-Z0-9][A-Z0-9-]*#[A-Z0-9.()]+(?::[a-z]+\(?[0-9.A-Za-z]*\)?(?::part\d+)?)?)")
RE_NUM = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)?)(?![\w])")
POLICY = {  # target -> allowed classes for TEXT export (metadata always allowed)
    "local_processing": {"public", "internal", "confidential", "restricted"},
    "cloud": {"public", "internal"},
    "third_party": {"public"},
    "git": {"public"},
}


@dataclass
class Decision:
    status: str                                    # PASS | BLOCK
    reasons: list[str] = field(default_factory=list)
    evidence: list[dict[str, Any]] = field(default_factory=list)


class Package:
    def __init__(self, pkg_dir: Path) -> None:
        self.manifest = json.loads((pkg_dir / "manifest.json").read_text(encoding="utf-8"))
        self.bm25 = json.loads((pkg_dir / "bm25.json").read_text(encoding="utf-8"))
        rows = (pkg_dir / "clauses.jsonl").read_text(encoding="utf-8").splitlines()
        self.clauses = {r["clause_id"]: r for r in map(json.loads, rows)}

    def _bm25(self, query: str) -> dict[str, float]:
        b, scores = self.bm25, {}
        for tok in set(tokenize(query)):
            for cid, tf in b["postings"].get(tok, []):
                norm = tf + 1.5 * (1 - 0.75 + 0.75 * b["dl"][cid] / (b["avgdl"] or 1))
                scores[cid] = scores.get(cid, 0.0) + b["idf"][tok] * tf * 2.5 / norm
        return scores

    def retrieve(self, query: str, k: int = 5) -> list[dict[str, Any]]:
        exact = [c for c in RE_CID.findall(query) if c in self.clauses]
        scored = {c: float("inf") for c in exact}                       # R1
        scored.update({c: s for c, s in self._bm25(query).items() if c not in scored and s >= MIN_SCORE})
        order = sorted(scored, key=lambda c: (not self.clauses[c]["semantic"]["normative"],
                                              -scored[c], c))          # R2/R3
        hits = [{"clause_id": c, "score": round(scored[c], 4) if scored[c] != float("inf") else "exact",
                 "anchor": self.clauses[c]["anchor"], "text": self.clauses[c]["text"],
                 "normative": self.clauses[c]["semantic"]["normative"]} for c in order[:k]]
        if hits:
            hits[0]["context_xrefs"] = [x for x in self.clauses[hits[0]["clause_id"]]["semantic"]["xrefs"]
                                        if x in self.clauses]           # R4
        return hits


def _numbers(text: str) -> set[str]:
    return {str(float(n.replace(",", "."))) for n in RE_NUM.findall(normalize(text))}


def check_claim(pkg: Package, claim: str, cited: list[str], normative: bool = True,
                target: str = "local_processing") -> Decision:
    d = Decision("PASS")
    if not cited:
        d.reasons.append("G1_NO_SOURCE")
    missing = [c for c in cited if c not in pkg.clauses]
    d.reasons += [f"G2_UNKNOWN_CLAUSE:{c}" for c in missing]
    found = [pkg.clauses[c] for c in cited if c in pkg.clauses]
    if normative and found and not any(c["semantic"]["normative"] for c in found):
        d.reasons.append("G3_INFORMATIVE_SOURCE_ONLY")
    src_nums = set().union(*(_numbers(c["text"]) for c in found)) if found else set()
    bare = RE_CID.sub(" ", claim)                       # clause ids are not claimed values
    d.reasons += [f"G4_NUMBER_NOT_IN_SOURCE:{n}" for n in sorted(_numbers(bare) - src_nums)]
    if pkg.manifest.get("classification", "unknown") not in POLICY.get(target, set()):
        d.reasons.append(f"G5_POLICY_DENY:{target}")
    ctoks, stoks = set(tokenize(bare)), set(tokenize(" ".join(c["text"] for c in found)))
    if found and ctoks and len(ctoks & stoks) / len(ctoks) < MIN_OVERLAP:
        d.reasons.append("G6_LOW_SUPPORT")
    d.evidence = [{"clause_id": c["clause_id"], "anchor": c["anchor"]} for c in found]
    d.status = "BLOCK" if d.reasons else "PASS"
    return d
