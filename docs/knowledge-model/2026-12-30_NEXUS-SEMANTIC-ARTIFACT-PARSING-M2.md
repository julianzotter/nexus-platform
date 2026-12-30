---
name: 2026-12-30_NEXUS-SEMANTIC-ARTIFACT-PARSING-M2
version: 0.1.0
status: PROPOSED
run_id: 2026-12-30-ARTIFACT-DISCOVERY-M2
role_id: ID03
---

# Semantic Artifact Parsing M2

## Ranking

1. CONTROL TOWER v0.3 — PRIMARY FRONTEND BASELINE
   - React + TSX + Three.js/WebGL + module scripts + SSE/API patterns.
   - Strong candidate for reusable Control Plane UI components.
   - Not yet canonical or production-verified.

2. NEXUS AI STACK DASHBOARD v002 — INTEGRATION REFERENCE
   - High-density integration: API, WebSocket, SSE, MCP, SQLite, graph, voice, CAD.
   - Very large embedded/external dependency surface.
   - Use as capability/reference source; do not copy wholesale as master implementation.

3. ENGINEERING WORKBENCH IMPLEMENTATION LIBRARY v1.0 — ENGINEERING BASELINE
   - React, API, MCP, SQLite, MOE/BOSS signals, CAD and engineering context.
   - Candidate for Engineering Workbench component extraction.

4. MATERIAL ATLAS v2.1C — DOMAIN UI BASELINE
   - Large standalone explorer with data/UI patterns and graph-like semantic content.
   - Candidate for Atlas component/data-contract extraction.

5. DASHBOARD REGISTRY P3 — REGISTRY BASELINE
   - Registry-oriented UI with embedded data/runtime patterns.
   - Candidate for artifact/variant registry projection, not the canonical registry itself.

6. FOCUS 3D ORBIT v2 / ID06 ORBIT v2.0.0 — NAVIGATION BASELINE
   - 67-node, 9-cluster map in ID06 version; interactive canvas/orbit behavior.
   - Source metadata explicitly declares G:/Meine Ablage/ and 24 external nodes.
   - Use for visualization/navigation, not as the backend runtime.

7. AEC-KNOWLEDGE DASHBOARDS — KNOWLEDGE UI BASELINE
   - High-density embedded knowledge/application content.
   - Good source for domain-card, expert, graph and engineering UI patterns.

8. PARSER REPORT + PARSE DASHBOARDS — INGESTION BASELINE
   - Source parser, SQLite/indexing and structural/semantic pipeline evidence.
   - Required input layer for the Knowledge Object pipeline.

## Detection dimensions
- runtime_type
- framework
- UI_components
- visualization
- data_model
- registry
- graph
- MCP/API
- storage
- agent/MOE/BOSS
- domain capabilities
- dependencies
- test evidence
- source provenance
- lineage

## Decision
- Build a modular source/template library from extracted components and patterns.
- Preserve original artifacts as immutable reference sources.
- Never replace source bytes with extracted snippets.
- Treat embedded examples as non-authoritative until tested and sourced.
- Connect extracted component IDs to source IDs and later Knowledge Objects.

## M2 state
SEMANTIC_PROFILE = COMPLETED FOR REPRESENTATIVE SET
FULL_LIBRARY_PARSE = NOT_COMPLETED
CANONICAL_SELECTION = NOT_ADOPTED