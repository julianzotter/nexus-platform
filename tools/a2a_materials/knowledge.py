"""Source-bound knowledge packs and the BOSS signal matrix (deterministic, no LLM)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

PACK = Path(__file__).resolve().parent / "knowledge" / "experts.json"
STATUSES = {"NORM_REFERENCE", "USER_PROVIDED", "TO_VERIFY", "SOURCE_POINTER"}
FACT_STATUSES = {"NORM_REFERENCE"}
# Evidence classes (vocabulary of the Drive A2A PoC): VER = bytes of the source verified (sha256 + locator),
# CHK = source identified but not hash-verified, HYP = unverified/user statement, BLK = missing or blocked.
EVIDENCE_BY_STATUS = {"NORM_REFERENCE": "CHK", "SOURCE_POINTER": "CHK", "USER_PROVIDED": "HYP", "TO_VERIFY": "HYP"}
SHA256 = re.compile(r"[0-9a-f]{64}")
SCENARIO_ALWAYS = {"außenwand": ("BAUPHYSIK", "LCA"), "aussenwand": ("BAUPHYSIK", "LCA"),
                   "curtain": ("BAUPHYSIK", "LCA", "PREFAB")}


class KnowledgeError(ValueError):
    """Raised when a pack violates NO_SOURCE_NO_CLAIM or its schema."""


@dataclass(frozen=True)
class Expert:
    key: str
    name: str
    description: str
    signals: tuple[str, ...]
    claims: tuple[dict, ...]


def validate(pack: dict) -> None:
    """Fail closed: unique ids, known status, non-empty text and source for every claim."""
    seen: set[str] = set()
    for key, exp in pack.get("experts", {}).items():
        if not exp.get("signals") or not exp.get("claims"):
            raise KnowledgeError(f"{key}: signals and claims required")
        for c in exp["claims"]:
            cid = c.get("id", "")
            if cid in seen:
                raise KnowledgeError(f"duplicate claim id {cid}")
            seen.add(cid)
            if c.get("status") not in STATUSES:
                raise KnowledgeError(f"{cid}: unknown status {c.get('status')}")
            if not str(c.get("text", "")).strip() or not str(c.get("source", "")).strip():
                raise KnowledgeError(f"{cid}: NO_SOURCE_NO_CLAIM")
            if ("source_sha256" in c or "locator" in c) and not (
                    SHA256.fullmatch(str(c.get("source_sha256", ""))) and str(c.get("locator", "")).strip()):
                raise KnowledgeError(f"{cid}: VER needs source_sha256 (64 hex) and locator")


def evidence(claim: dict) -> str:
    """VER only with a verified byte hash and locator; otherwise derived from the claim status."""
    if SHA256.fullmatch(str(claim.get("source_sha256", ""))) and str(claim.get("locator", "")).strip():
        return "VER"
    return EVIDENCE_BY_STATUS[claim["status"]]


def load(path: Path = PACK) -> dict[str, Expert]:
    pack = json.loads(path.read_text(encoding="utf-8"))
    validate(pack)
    return {k: Expert(k, e["name"], e["description"], tuple(e["signals"]), tuple(e["claims"]))
            for k, e in pack["experts"].items()}


def tokens(text: str) -> str:
    return " " + re.sub(r"[^\wäöüß.\-]+", " ", text.casefold()) + " "


def route(query: str, experts: dict[str, Expert]) -> list[dict]:
    """Signal matrix: score = number of signal hits; scenario rules add mandatory disciplines."""
    q = tokens(query)
    rows = []
    for key, exp in experts.items():
        hits = sorted({s for s in exp.signals if s.casefold() in q})
        rows.append({"expert": key, "score": len(hits), "signals": hits, "rule": None})
    for trigger, keys in SCENARIO_ALWAYS.items():
        if trigger in q:
            for row in rows:
                if row["expert"] in keys and row["rule"] is None:
                    row["rule"] = f"scenario:{trigger}"
    chosen = [r for r in rows if r["score"] > 0 or r["rule"]]
    return sorted(chosen, key=lambda r: (-r["score"], r["expert"]))


def select_claims(expert: Expert, query: str) -> list[dict]:
    """All claims of a routed expert, ordered by tag hits; the expert answers its whole checklist."""
    q = tokens(query)
    def hits(c: dict) -> int:
        return sum(1 for t in c["tags"] if t.casefold() in q)
    ordered = sorted(expert.claims, key=lambda c: (-hits(c), c["id"]))
    return [{**c, "evidence": evidence(c)} for c in ordered]
