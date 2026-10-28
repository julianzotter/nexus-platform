"""Rollen A0-A4 (getrennt von den UI-Tabs = Funktionen).

A0 Orchestrator  - routet Absicht -> Rolle
A1 Onboarding    - geführte Q&A
A2 Pipeline      - Index/IDs/Chunks
A3 Knowledge     - Suche + Zitate (+ optional LLM-Zusammenfassung)
A4 Human-Interaction - Voice/Gate-Hinweise (Browser-STT/TTS in der UI)
"""
from __future__ import annotations

import re

from core import db, llm, skills, stack

ONBOARDING = [
    "👋 Willkommen! Frage 1/3: Welche Daten möchtest du integrieren (Code, Wiki, Pläne)?",
    "Frage 2/3: Alles lokal (Ollama) oder darf ein Remote-Dienst genutzt werden?",
    "Frage 3/3: Was soll entstehen (Web-App, Dashboard, Voice-Assistent)?",
    "🎉 Profil erfasst. Tippe 'index', dann 'suche <Begriff>', 'skills' oder 'stack'.",
]


def a1_onboarding(state: dict, msg: str) -> str:
    i = state.get("step", 0)
    if i:
        state.setdefault("profile", []).append(msg)
    state["step"] = min(i + 1, len(ONBOARDING) - 1)
    return ONBOARDING[min(i, len(ONBOARDING) - 1)]


def a2_pipeline() -> str:
    s = db.index_folder()
    return f"Index: {s['files']} Dateien | neu {s['new']} | geändert {s['updated']} | unverändert {s['unchanged']} | Chunks {s['chunks']}"


def a3_knowledge(query: str) -> str:
    hits = db.search(query)
    if not hits:
        return "Keine Treffer (zuerst 'index' ausführen?)."
    cites = "\n".join(f"- [{h['chunk_id']}] {h['path']} · {h['heading']} ({h['layer']}): {h['snip']}" for h in hits)
    summary = llm.chat(f"Frage: {query}\nQuellen:\n{cites}\nAntworte kurz, zitiere Chunk-IDs.",
                       "Nutze ausschließlich die Quellen.")
    return (summary + "\n\n" if summary else "") + "Quellen:\n" + cites


def a0_route(msg: str, state: dict) -> tuple[str, str]:
    low = msg.lower().strip()
    if low.startswith(("index", "scan")):
        return "A2 Pipeline", a2_pipeline()
    if low.startswith("skills"):
        return "A4 Gate", "\n".join(f"{s['name']}: {s['status']}" for s in skills.scan())
    if low.startswith("stack"):
        return "A0", f"{len(stack.catalog())} Bausteine im Katalog (Tab 4)."
    if low.startswith(("suche", "?", "frage")):
        return "A3 Knowledge", a3_knowledge(re.sub(r"^(suche|frage|\?)\s*", "", msg, flags=re.I))
    if state.get("step", 0) >= len(ONBOARDING) - 1:
        return "A3 Knowledge", a3_knowledge(msg)
    return "A1 Onboarding", a1_onboarding(state, msg)
