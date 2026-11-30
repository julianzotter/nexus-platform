---
name: NEXUS_CONTROL_PANEL_ROADMAP_REVIEW
version: "3.2.0"
timestamp: "2026-11-30T10:46:45+01:00"
role_id: ID03
source_commit: "d412f931c2202ef8d10156261a06fd4d5e4cbb9f"
status: REVIEW_PENDING
registration_status: REGISTRATION_PENDING
release_status: NO_RELEASE
classification: PUBLIC_SAFE_REVIEW
---
# NEXUS Control Panel — roadmap v3.2.0 (public review projection)

One canonical display UI-01, one existing Local Stack UI-02, one status generator and one data contract. This review is a continuation of #158 and the v1.5.0 technical review. Full source inventory, original artifacts, private evidence and operational work reports remain in authorized document storage. No private data, tokens, project paths or source archives included here.

## Version progression
v0.1 Python MVP; v0.2/v0.3 three HTML views; v1.4 visual, terminal and API review interfaces; v2.0 offline snapshot; v2.1 standalone file refresh; v2.2 HTTP review bridge; v2.3 shared read-only test package. These version numbers are independent from the canonical panel schema. Native Google Docs with HTML-like names are not executable evidence.

## Current slice CP32-01
Three versioned review paths: A single-file JS import/poll/export; B authenticated loopback snapshot and MCP HTTP adapter with SSE change signal and polling fallback; C MV3 selection-capture companion plus offline HTML preview. B uses 8784 in review mode, existing MCP remains 8766, Control Tower 8770, Ollama 11434. No production change. Only fixed read-only MCP tool contracts: panel_state, nexus_status, work_list. No autonomous registration, shell, arbitrary path/URL, provider or normative solver call. Browser sidepanel opens the local tab; no host permissions or CORS bypass. Source timestamps never advance from 304 or SSE heartbeat. Review TTL max 2 h, not a canonical policy change.

Tests: 32/32 real loopback HTTP contract tests against synthetic fixtures; 21/21 Node checks; actual Chromium navigation BLOCKED by administrator policy. Windows, installed extension, real MCP, Docker, independent review and release NOT_TESTED/PENDING. See test_report.json and tests. Do not claim measured production latency or normative accuracy.

## Work package continuity
| WP | Scope | Next acceptance |
|---|---|---|
| R01 | CI/scheduler/delivery | 3 scheduled cycles, CAS/receipt and consumer ACK |
| R02 | Windows supervisor/Sites | actual ports, auth, SSE/304, target browser and export readback |
| R03 | Registry/ledger/governance | designated writer reconciliation, identity/versions/hashes, no duplicates |
| R04 | Control UI / decision center | integrate reviewed features into UI-01/UI-02, source/ACK/review/release separate |
| R05 | Source Atlas/index | scope crosswalk and provider ID/byte hashes |
| R06 | Team and budget | actual measured tokens/costs or unknown, bounded retries |
| R07 | KeyMate/TR02/TR04/skills | independent Golden Queries, persistent source-bound capsules, typed I/O |
| R08 | Knowledge Graph/Cookbooks | evidence-based identities/relations, table fallback |
| R09 | TR07 engineering | approved normative input and independently tested deterministic kernel |
| R10 | Visual add-ons | accessibility, SVG/graph only for demonstrable utility |
| R11 | MAS/worker | one proven workflow before lease/fencing/retry/DLQ scaling |
| R12 | Release/refinement | separate CI, review, human gate, rollback and registered receipt |
| R13 | Three wrappers | local contract tests plus actual target browser acceptance |
| R14 | MCP/plugins/OAuth | existing gateway, explicit capabilities, fail-closed schema/auth, read-only pilots |
| R15 | OpenAI-compatible adapter | authenticated models/completions, streaming and error contract; reuse existing orchestrator |
| R16 | Open WebUI/Docker | pinned image, isolated network/credentials, health/restart and real approved call |

## Sequential True Runs
CP32-01 local wrappers/contract tests; CP32-02 Windows/G-drive/browser; CP32-03 tool discovery + OAuth + architecture-gate reuse and read-only plugin pilots; CP32-04 exact-first retrieval/FTS5, capsule resume and independent golden checks; CP32-05 authenticated OpenAI-compatible adapter; CP32-06 optional isolated Open WebUI/Docker; CP32-07 registry/CI/reviewer/ID01 acceptance. One bounded slice per run, at most two same-error retries, measured token/cost values or unknown, checkpoint/report/byte verification before continuation. Never simulate deployment or engineering evidence.

## Release recommendation
Review candidate only. Existing integrated PRs #162–164/#176–179 are not repeated. Cross-ledger reconciliation remains a blocker for #180, and #181 is a conditional documentation review, not runtime acceptance. No merge, new registry writer, production service, schedule or public private-data sync. Review the current exact head and CI independently; ID01 decides promotion.
