"""ADK-Anbindung (ungetestet; benötigt `pip install google-adk` und GOOGLE_API_KEY).
Start: adk web   (im Ordner nexus_hub/adk_agents)
Der Orchestrator bekommt dieselben Funktionen als Tools wie der MCP-Hub.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import db, semantic


def kb_search(query: str) -> list:
    """Durchsucht die Knowledge Base und liefert Treffer mit Chunk-IDs."""
    return db.search(query)


def cable_golden(q: float, L: float, f: float) -> dict:
    """Berechnet das Parabelseil mit Nachweisebenen."""
    return semantic.golden(q, L, f)


try:
    from google.adk.agents import Agent

    root_agent = Agent(
        name="nexus_orchestrator",
        model=os.getenv("ADK_MODEL", "gemini-2.5-flash"),  # Modell = Env-Slot
        instruction=(Path(__file__).resolve().parent.parent / "prompts" / "orchestrator.md").read_text("utf-8"),
        tools=[kb_search, cable_golden],
    )
except ImportError:
    root_agent = None  # google-adk nicht installiert
