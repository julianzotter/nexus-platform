---
name: CONTROL_PANEL_KEYMATE_REVIEW
version: "1.5.0"
created_at: "2026-11-30T06:36:36+01:00"
role_id: ID03
status: REVIEW_PENDING
release_status: NO_RELEASE
registration_status: REGISTRATION_PENDING
source_commit: "8700db29f16e4252a4e85d677497f28d2b8ed659"
classification: PUBLIC_SAFE_REVIEW
---
# KeyMate Control Panel — integration and reproducibility review v1.5.0

Documentation-only successor to the v1.4.0 review in this directory. The internal implementation protocol and source archives remain in their authorized document storage; no private source links, chat history, registry records, credentials, project payloads or private repository inventory are copied here.

## Verified repository delta

At the inspected main revision, PR #155 (report ledger), #162 (work-order datapoint v2 and polling), #163 (local SSE and standalone export), and #164 (command layer and adaptive panel consolidation) are merged. UI-surface registry v1.3.0 still specifies exactly one canonical display (UI-01) and one local backend (UI-02); UI-04 is archived. Merge is evidence of repository integration, not deployment or local Windows acceptance.

Reuse the existing `apps/control-panel/`, `tools/build_control_data.py`, `schemas/control-data.schema.json`, `local_stack/nexus_local/panel_sync.py` and `registry/ui-surfaces.json`. The collector uses a content hash, atomic snapshot writes and change-triggered export. Preserve the separation between observation time, data age, transport status and approval. Do not create a competing registry, writer or production panel.

## Version and test evidence

- v0.1: shared Python retrieval, context and deterministic skill modules.
- v0.2.0 / v0.3.0: three HTML review views, status, knowledge and skill workbench.
- v1.4: three HTML5/CSS/JS review surfaces (visual, terminal-style and API/skill client), shared local HTTP harness, CLI and retrieval capsules. Labels referencing Streamlit/Rich/FastMCP do not establish native framework deployment.
- v2.0.0: additional review HTML based on an embedded local-panel snapshot. Static inspection finds FILE_MODE=true, and a link to the local live panel; this is not a continuously connected live page.
- Current local recheck: archive ZIP CRC passed; 38/38 archived payload hashes matched; 24/24 Python MVP tests passed; five inline scripts across the v1.4 trio and v2.0.0 passed Node syntax checks. The previous HTTP/CLI test record contains ten successful scoped tests and four blocked browser navigations; zero page errors without navigation is not a browser pass. Browser interactions, Windows deployment, live MCP/SSE and independent review remain unverified.
- A source filename ending in .html is not proof of a runnable HTML file. Require actual MIME, bytes, syntax and runtime tests. No benchmark or normative design is promoted by a green status alone.

## Reuse candidates for the next implementation slice

1. `skills/interactive-html-dashboard/SKILL.md`: accessible tables and filters, deterministic dataset provenance, import/export, reduced motion, explicit offline and live modes.
2. `plugins/nexus-aec-engineering/skills/aec-dashboard-engineering/references/dashboard-contract.md`: run ID, source, input fingerprint, units, result hash and invalidation when inputs change; DEMO and LIVE separated from human acceptance.
3. Public repository [NEXUS-AI-AEC-ENGINEERIN-KNOWLEDGE-GRAPH](https://github.com/julianzotter/NEXUS-AI-AEC-ENGINEERIN-KNOWLEDGE-GRAPH): inspect `src/components/connectors/LlmCookbookModule.tsx` and `src/components/mcp/McpBridgeView.tsx` as UI patterns. Its `src/services/mcpBridge.ts` directly invokes imported TypeScript kernels; do not infer authenticated MCP transport or approved normative calculations from class names or success flags. Validate cookbook source editions and rules separately.

## Next True Runs / acceptance

| Priority | Slice | Acceptance |
|---|---|---|
| P0 | UI-02 collector -> UI-01 display | actual same-origin refresh, unchanged ETag, SSE reconnect, stale/missing data, no cached success, receipt for real runtime |
| P0 | Retrieval / capsule / evidence | exact-ID before FTS5; null-hit abstention; full SHA-256 and revision; persisted checkpoint; replay rejects drift; independently prepared golden queries |
| P1 | Cookbook and skill workbench | reusable template IDs, typed inputs/outputs, allowlisted deterministic Python solver, input change invalidates results, real browser tests and accessibility |
| P0 | Release gate | frozen commit, CI evidence, independent implementation/evidence/adversarial review, human approval, registered artifact readback |

No new scheduler, workflow, HTML surface registry entry, production code or deployment is introduced by this document. The existing monitor/build workflows should be reused after integration. Private sources stay outside public Git.
