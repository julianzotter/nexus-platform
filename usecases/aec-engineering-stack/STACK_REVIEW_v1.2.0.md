# AEC engineering automation stack — public review snapshot v1.2.0
Status: PROPOSED / REVIEW_PENDING / NO_RELEASE. Qualitative architectural priorities, not measured rankings. External documentation links are pointers, not live verification. P0 = core MVP; P1 = conditional expansion. Named bridge operations are proposed, not claimed native vendor MCP tools.

## A. TOP10 protocol/tool connections
| ID | Integration | Interface | Task / control | Priority | Documentation pointer |
|---|---|---|---|---|---|
| T01 | NEXUS gateway / FastMCP | MCP stdio / Streamable HTTP | discover tools/resources; allowlist, identity, schema, R/W separation | P0 | https://modelcontextprotocol.io/ ; https://github.com/jlowin/fastmcp |
| T02 | RFEM 6 / RSTAB 9 | vendor gRPC/API SDK; custom adapter | model read, load/result mapping; sandbox write/solve gated; release/license probe | P0 | https://www.dlubal.com/ |
| T03 | IfcOpenShell / IDS | local Python / MCP adapter | IFC GUID/property/geometry queries, IDS checks | P0 | https://docs.ifcopenshell.org/ |
| T04 | Python engineering kernel | local function / FastAPI REST / optional gRPC | NumPy/SciPy/SymPy/eurocodepy; units, validation, golden tests | P0 | https://fastapi.tiangolo.com/ ; https://scipy.org/ ; https://github.com/pcachim/eurocodepy |
| T05 | SQLite FTS5 / PostgreSQL pgvector | SQL / narrow MCP adapter | exact IDs, BM25, hybrid retrieval, ACL prefilter; separate databases | P0 | https://sqlite.org/fts5.html ; https://github.com/pgvector/pgvector |
| T06 | Google Drive | HTTPS REST / connector | SSOT lookup, version, byte readback; append-only artifacts | P0 | https://developers.google.com/drive/api/reference/rest/v3 |
| T07 | OpenAlex | HTTPS REST / adapter | scholarly retrieval, DOI/citation graph; metadata not normative authority | P0 | https://docs.openalex.org/ |
| T08 | Context7 | MCP | version-aware software docs; validate installed version | P1 | https://github.com/upstash/context7 |
| T09 | FreeCAD / ezdxf | local SDK/CLI / MCP adapter | CAD geometry, STEP/DXF; DWG only supported licensed backend | P1 | https://www.freecad.org/ ; https://ezdxf.readthedocs.io/ |
| T10 | Chrome DevTools | MCP / CDP | UI smoke tests and diagnostics; isolate browser, no credential capture | P1 | https://github.com/ChromeDevTools/chrome-devtools-mcp |

## B. TOP10 third-party API calls / software / plugins
| ID | System | Representative operation | AEC application / check | Priority | Documentation pointer |
|---|---|---|---|---|---|
| A01 | Drive / Docs / Sheets | GET /drive/v3/files; GET /drive/v3/files/{fileId}; Sheets values.get | SSOT, report/matrix inputs; pin revision/hash | P0 | https://developers.google.com/workspace |
| A02 | GitHub | GET /repos/{owner}/{repo}/contents/{path}; PR/CI | code provenance, version, review; public-safe only | P0 | https://docs.github.com/en/rest |
| A03 | OpenAI / Anthropic / Gemini / Ollama | provider-specific inference/tool call; adapter | model routing; structured response; data egress policy | P0 | https://platform.openai.com/docs/ ; https://docs.anthropic.com/ ; https://ai.google.dev/ ; https://ollama.com/ |
| A04 | OpenAlex | GET /works?search=... | literature discovery; resolve DOI, edition, full text separately | P0 | https://docs.openalex.org/ |
| A05 | Crossref / Unpaywall | GET /works/{doi}; GET /v2/{doi} (email per API) | DOI identity, OA discovery, source access rights | P0 | https://www.crossref.org/documentation/retrieve-metadata/rest-api/ ; https://unpaywall.org/products/api |
| A06 | ÖKOBAUDAT | provider dataset/export service; discover version | EPD/GWP, declared unit, modules, geography, validity | P0 | https://www.oekobaudat.de/ |
| A07 | buildingSMART bSDD | dictionary/class lookup; version-specific API | IFC semantics, properties, classification | P0 | https://github.com/buildingSMART/bSDD |
| A08 | Microsoft Graph | GET /v1.0/drives/{drive-id}/items/{item-id} | SharePoint/OneDrive, Excel sources, access scope | P1 | https://learn.microsoft.com/en-us/graph/ |
| A09 | Wolfram | symbolic/numeric query (license/API dependent) | independent sanity check, never sole design authority | P1 | https://www.wolfram.com/ |
| A10 | Langfuse | SDK trace/span/score | run ID, latency, cost, evaluation; redact confidential payloads | P1 | https://langfuse.com/docs |

## C. TOP20 AI engineering methods
- M01 | RULE-BASED EXTERNAL MoE ROUTING | task/risk/capability/cost -> eligible model; no claim of model-internal MoE.
- M02 | DAG / FINITE STATE MACHINE | explicit dependencies, bounded retry, STOP, replay.
- M03 | SELF-REFINE | independent measurable evaluator; max 2 iterations by default; stop on no improvement.
- M04 | PROCEDURAL CONTEXT INJECTION | mandatory policies always loaded; task skills and evidence progressively disclosed.
- M05 | CONDITIONAL PATTERN MEMORY LOOKUP | keyed by task/material/norm/edition/NA/unit/applicability; stale or mismatched pattern rejected.
- M06 | CONTEXT DISTILLER / PROMPT SYNTHESIS | deduplicate; preserve exceptions, equations, source locators, units; reversible evidence references.
- M07 | MVC / TL;DR / ML-READABLE | minimum viable context, YAML/JSON, ASCII, key-values; never omit required evidence.
- M08 | INDEX-FIRST HYBRID RETRIEVAL | exact ID/metadata/FTS -> vectors -> RRF; ACL and edition filters first.
- M09 | MMR / CROSS-ENCODER | relevance + diversity; rerank on bounded candidates; evaluate recall and redundancy.
- M10 | KNOWLEDGE GRAPH / GRAPHRAG | typed nodes/edges, explicit relation provenance; graph is derived, not SSOT.
- M11 | CLAIM-LEVEL GROUNDING | claim -> immutable source version/locator -> evidence; abstain for missing citations.
- M12 | NORMATIVE CONSTRAINT RAG | jurisdiction, edition, NA, clause, applicability, license; latest != applicable.
- M13 | DETERMINISTIC COMPUTE | typed Python/solver; N-mm-MPa; units, sign, boundaries, numerical convergence.
- M14 | SCHEMA-CONSTRAINED CALLS | JSON Schema/Pydantic/Protobuf, reject extras, finite numbers, authorization before execution.
- M15 | RULE ENGINE / FAIL-CLOSED / HUMAN GATE | policy outside LLM, allowlist, scope validation; fail only affected step.
- M16 | GOLDEN SLICE / MVP / TDD | reference cases, property tests, metamorphic tests; small end-to-end before scale.
- M17 | INDEPENDENT FALSIFICATION | separate reviewer/solver, different failure modes; no self-approval.
- M18 | CONTENT-ADDRESSED PROVENANCE | stable source ID, revision, SHA-256, parser version, audit log; hash != authority.
- M19 | INCREMENTAL INGESTION | checkpoints, idempotency keys, cache invalidation, dedup by bytes + provenance.
- M20 | OBSERVABILITY / BUDGETS | trace, token/time limits, failure class, exact input/output hashes; redact secrets.


## Portable activation profile
- Read authoritative policy and task context; identify source revision and actual runtime capabilities; block only dependent operations if missing.
- Typed request -> deterministic task routing -> exact registry/FTS -> optional vector/RRF/MMR -> evidence/applicability gate -> approved compute -> QA -> bounded refinement -> independent review -> human approval -> additive artifact/readback.
- Eight route contexts: normative (jurisdiction, edition, national annex, clause, limit state); FEM (geometry, material, stiffness, supports, loads, units); BIM/CAD (model revision, coordinates, units, schema, GUID); matrix (workbook revision, ranges, formulas, catalog IDs); LCA (EPD revision, declared unit, quantity, modules, geography); ingestion (source identity, revision, rights, ACL, raw hash, parser version); office (project, document, scope, deliverable); skill development (existing skill, version, contracts, golden cases).
- Deployment: Markdown skill plus JSON schemas and knowledge chunks; local Python kernel, optional FastAPI REST/SDK MCP stdio adapters. Remote integration requires authorized authenticated bridge; no public localhost tunnel. gRPC, external vendor adapters, live source APIs are target contracts only.
- Numeric computation in N/mm/Nmm/MPa. Preserve sign, boundaries, source locators, scope and units; use independent numerical benchmarks. No unsupported normative claims. Never treat similarity or SHA-256 as proof of truth.
- Synthetic data only in the public package. No private evidence, credentials, source locations or internal operational state. Independent review, vendor API smoke tests, security tests and explicit approval are required before promotion.
- Acceptance: schema checks, reproducible Golden Cases, traceability, bounded retries, no unauthorized writes. Report actual executed tests separately from proposed tests.
