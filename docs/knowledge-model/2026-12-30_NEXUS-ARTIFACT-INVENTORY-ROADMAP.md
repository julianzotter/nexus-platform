---
name: 2026-12-30_NEXUS-ARTIFACT-INVENTORY-ROADMAP
version: 0.1.0
status: PROPOSED
run_id: 2026-12-30-ARTIFACT-DISCOVERY-M1
role_id: ID03
---

# NEXUS Artifact Inventory + Roadmap

## Evidence scope
- Quick-status matrix: Drive file 1aXVqoLz9ZH6t0agzKQwU9w6BI7zk5UZG.
- Development index: Drive file 19C4FWd6ODaEIswkrmgZqX0gWam2o_9FO.
- Focus Orbit v2: Drive file 1twLIPNeYuwIcH2E-s-jiIAdfjdmIXkA6.
- ID06 watcher: Drive file 1z5pJbc3s_RsmyOBAOrZKhHKpsK1s4L7C.
- Current NEXUS main: 21ffcbaca194f1ee5f0d347f0faa48b90cb9f5c8.
- Existing local-generated inventory artifacts were available in the runtime workspace.
- Direct Windows G: byte access: NOT_TESTED / unavailable.

## Current artifact families

| Family | Representative locations / artifacts | Status | Role |
|---|---|---|---|
| Control Plane | USECASES/CONTROL-PANEL; Control Panel v2.x; Control Tower; Control Plane; Control Workbench | HIGH | orchestration/governance |
| 3D Orbit | Interactive-AI-Studio-Apps; Focus Orbit v2; Master Builder 3D Orbit | HIGH | visualization/navigation |
| Engineering Studio | NEXUS-ENGINEERING-WORKBENCH_IMPLEMENTATION-LIBRARY_v1.0; Master Engineering Studio candidates | HIGH | engineering application layer |
| Dashboard Registry | registry.html; registry-p3.html; copies/variants | HIGH | artifact/variant registry |
| Material Atlas | Nexus-Material-Atlas v2.0/v2.1B/C/E/F; Material Loop Atlas | HIGH | domain knowledge application |
| Source / Knowledge Atlas | Source Atlas; AEC Knowledge Atlas; Knowledge Framework; Knowledge Graph | HIGH | knowledge/data plane |
| Parser | AI-PYTHON-PARSE; Scientific Parser v1/v2; Parse Dashboard; L1 ingestion | HIGH | structural + semantic ingestion |
| Master Builder / MOE | MASTER-BUILDER 3D ORBIT; Master Builder Team; MOE Experts | HIGH | orchestration/expert routing |
| Skills Factory | nexus-skills-factory; AEC Knowledge Graph skills | HIGH | capability/skill layer |
| Engineering CAD/FEM | FT_TRÄGER_MATRIX; RFEM Python; CAD-EZDXF; FEM matrix solver; IFC/OpenIFC | HIGH | engineering solver/tool layer |
| GPT migration | GPT registers, migration inventories, historical expert exports | MEDIUM/HIGH | expert/source reconstruction |
| Prompt Hub | PROMPT_BIBLIOTHEK_NEXUS_AI_OS; prompt-generator; domain prompts | HIGH | behavior/workflow layer |
| Legacy | Aletheia, NEXUS_KERN, old Vibe Coder/Control Tower variants | REFERENCE | lineage/benchmark |

## Known Drive anchors
- Interactive-AI-Studio-Apps: 1sNPiZgSOL2g-RQgOdVzBShWaF5sIlni2.
- CONTROL-PANEL: 1t7T-KWn2s9HUctXGg-HY04z3xLamRJ5g.
- CAD-EZDXF: 1m85Lkqetq1IVf7-Sf8VBlumyftQHu-MY.
- FT_TRÄGER_MATRIX: 1STCwWk7pewkqpDb-9QaRav-VmKK9Z.
- AI-PYTHON-PARSE: 1nbSlOQkCQ7Yhro3RxtIXW3QLP5yj9nBc.
- NEXUS platform Drive folder: 1TsO6yCjpLACgJ7BPdyLQZeevM74BtxW8.
- NEXUS dashboards: 1a7m_tiYOngMzyBQcNOerwr7E8yO99jis.
- Engineering Workbench index: 13sMpbFwZtD_Poy99jH4sEKEbtbc-mTfn.
- Master Builder Team: 1l12SPI3xZ5jS82hy1H2n-Y-qpsDG7YT_.
- Source/Index root: 1okgsbzTD2QuHZqPGYTrzmf_NESmkkaqD.

## Representative high-value artifacts already identified
- 26_12_30_NEXUS · Fokus-Artefakte · 3D Orbit (v2).html
- 26_12_28_NEXUS-ENGINEERING-WORKBENCH_IMPLEMENTATION-LIBRARY_v1.0.html
- 26_11_22_NEXUS-MATERIAL-ATLAS_V2.1C_Explorer.html
- registry.html / registry-p3.html
- 26_12_06_NEXUS-AI-STACK-DASHBOARD_v002.html
- 26_12_27_NEXUS AEC-KNOWLEDGE Dashboards.html
- Scientific Parser Pipeline v1/v2
- AI-Python-Parse variants
- FT-Träger Matrix + Python ULS Check + EZDXF
- Master Builder 3D Orbit / SignalMatrix
- Skills Factory AEC Knowledge Graph

## Coordination evidence
- ID06 watcher reports no open ID03↔ID06 messages in its latest checked window.
- ID06 has recorded 0307 scheduled tasks, 0308 SignalMatrix/G1-G10 review, 0309 status, 0310 roles v1.4 and later A2A artifacts.
- ID03 status file reports implementation-library sync work exists but registry write remains constrained.
- No independent role result is treated as canonical without source readback.

## Roadmap

### M1 Inventory
- DONE: scoped source families identified.
- DONE: Drive anchors resolved.
- DONE: current/legacy/registry/application/parser families separated.
- DONE: role coordination evidence read.
- BLOCKER: direct Windows G: byte scan unavailable.

### M2 Artifact semantic parsing
- Parse HTML structure, embedded JS, React/JSX/TSX, Three.js/WebGL, data blobs, APIs, MCP/SSE/WebSocket, dependency references.
- Parse MD/YAML/JSON schema, prompts, skills, registries, test reports.
- Extract implementation capabilities and source relations.
- Produce artifact fingerprints and lineage.

### M3 Variant consolidation
- Classify: CANONICAL_CANDIDATE / DERIVATIVE / FORK / WRAPPER / PROTOTYPE / LEGACY / DUPLICATE.
- Map supersedes/derived_from/related_to.
- Rank by completeness, runtime viability, data integrity, tests, maintainability.

### M4 Source-library core
- Preserve original bytes and source identity.
- Store normalized metadata sidecars.
- Store implementation excerpts as non-authoritative derivatives.
- Keep source, representation, semantic artifact, KO and graph identities distinct.

### M5 Knowledge integration
- Artifact → KO classification.
- Domain/subdomain/labels.
- Relation candidate detection.
- Evidence-backed relation confirmation.
- Graph projection.

### M6 Production library
- source-library registry
- implementation pattern library
- UI component library
- prompt/skill library
- expert registry
- golden test fixtures
- deployment-ready templates.

## Definition of DONE for the big source library
- Every included artifact has immutable source identity.
- Path + provider ID + version + hash where available.
- Runtime type detected, not guessed from filename.
- Variant lineage recorded.
- Provenance and license/access status recorded.
- Semantic classification available.
- Related artifacts resolvable.
- No duplicate master truth.
- Library can deterministically rebuild inventory and graph views.

## Safety / governance
- Read-only discovery by default.
- No canonical promotion from inventory presence.
- No deletion.
- No production deployment.
- Existing registry remains authoritative until explicit adoption.