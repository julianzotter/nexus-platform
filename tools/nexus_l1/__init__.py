"""NEXUS L1 ingestion: preparse -> structured parse -> semantic parse -> clause index -> RAG gate.

Deterministic, stdlib-only (pypdf optional for PDF). No network, no LLM.
Rule: NO_SOURCE_NO_CLAIM - every claim must resolve to an indexed clause with matching evidence.
"""
__version__ = "0.2.2.dev0"
