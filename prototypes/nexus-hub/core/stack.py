"""Tech-Stack-Katalog + deterministischer Konsistenz-Check (keine LLM-Entscheidung)."""
from __future__ import annotations

import json

from .db import ROOT

CATALOG_PATH = ROOT / "data" / "stack_catalog.json"
# Gegenseitig ausschließende Auswahl (ein Duplex-Provider zur Zeit)
EXCLUSIVE = [{"gemini-live", "openai-realtime"}]


def catalog() -> list[dict]:
    return json.loads(CATALOG_PATH.read_text("utf-8"))


def check(selected: list[str]) -> dict:
    cat = {e["id"]: e for e in catalog()}
    sel = set(selected)
    unknown = sorted(sel - cat.keys())
    missing = {i: [r for r in cat[i].get("requires", []) if r not in sel] for i in sel if i in cat}
    missing = {k: v for k, v in missing.items() if v}
    conflicts = [sorted(g & sel) for g in EXCLUSIVE if len(g & sel) > 1]
    return {"ok": not (unknown or missing or conflicts), "unknown": unknown,
            "missing_requirements": missing, "conflicts": conflicts}


def by_pace(selected: list[str]) -> dict[str, list[str]]:
    cat = {e["id"]: e for e in catalog()}
    out: dict[str, list[str]] = {"fast": [], "medium": [], "slow": []}
    for i in selected:
        if i in cat:
            out[cat[i]["pace"]].append(i)
    return out
