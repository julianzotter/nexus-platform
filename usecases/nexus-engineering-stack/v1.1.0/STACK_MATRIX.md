---
title: NEXUS AI Engineering Works Automation - API and Context Protocol Stack
version: 1.1.0
provider: OpenAI
status: PROPOSED
release: NO_RELEASE_GO
---
# NEXUS-AI | ENGINEERING WORKS AUTOMATION

```text
NEXUS-AI | ENGINEERING WORKS AUTOMATION
======================================
API & CONTEXT PROTOCOL STACK MATRIX
Version    = v1.1.0
Authority  = Human reviewer
Author     = NEXUS architecture candidate
Mode       = DETERMINISTIC-FIRST
Status     = PROPOSED / NO_RELEASE_GO
Scope      = AEC | ENGINEERING | AI | RAG | AUTOMATION

  [LLMs / AI-AGENTS / MoE-ROUTER]
                 |
       [CONTEXT-DISTILLER]
                 |
       [NEXUS MCP / API CORE]
                 |
    +------------+------------+
    |            |            |
  MCP/HTTP    gRPC/RPC     REST/SDK
    |            |            |
  Knowledge   Engineering   External
  Retrieval   Computation   Services
    |            |            |
    +------------+------------+
                 |
       [VERIFICATION ENGINE]
                 |
       [HUMAN GATE]
                 |
       [SSOT / REGISTRY / LOG]

L1 = KNOWLEDGE & RETRIEVAL
L2 = DETERMINISTIC COMPUTATION
L3 = VERIFICATION & QUALITY CONTROL
L4 = ORCHESTRATION & AUTOMATION
P0 = PRIORITY INTEGRATION
P1 = CONDITIONAL EXPANSION
```

## 1. TOP10 HTTP / gRPC / MCP TOOL CONNECTIONS
```text
01 | NEXUS MCP CORE / FastMCP
   - Protocol = MCP / HTTP / JSON-RPC
   - Function = Central Tool Gateway
   - Features = Routing, Auth, Policy, Tool Discovery
   - Layer    = L1-L4 | P0
02 | DLUBAL RFEM 6 / RSTAB 9
   - Protocol = gRPC / SDK / MCP-Adapter
   - Function = FEM, Structural Analysis, Load Cases
   - Features = Model Access, Results, Verification
   - Layer    = L2-L3 | P0
03 | IFCOPENSHELL / IFC / IDS
   - Protocol = Python SDK / MCP-Adapter
   - Function = BIM, Model Parsing, Quantity Takeoff
   - Features = Geometry, Properties, IDS Validation
   - Layer    = L1-L3 | P0
04 | PYTHON COMPUTATIONAL KERNEL
   - Protocol = HTTP / FastAPI / MCP-Adapter
   - Function = Deterministic Engineering Computation
   - Features = NumPy, SciPy, SymPy, eurocodepy
   - Layer    = L2-L3 | P0
05 | SQLITE / FTS5 / PGVECTOR
   - Protocol = SQL / HTTP / MCP-Adapter
   - Function = Knowledge Retrieval, Registry, Cache
   - Features = BM25, WAL, Hybrid Search
   - Layer    = L1-L4 | P0
06 | GOOGLE DRIVE CONNECTOR
   - Protocol = MCP / HTTPS / OAuth
   - Function = SSOT, Document Access, WORK
   - Features = File-ID, Metadata, Revision Lookup
   - Layer    = L1-L4 | P0
07 | OPENALEX
   - Protocol = MCP / HTTP / REST
   - Function = Scientific Knowledge Discovery
   - Features = DOI, Publications, Citation Graph
   - Layer    = L1-L3 | P0
08 | CONTEXT7
   - Protocol = MCP
   - Function = Technical Documentation Retrieval
   - Features = SDK/API Docs, Library Context
   - Layer    = L1-L3 | P0
09 | FREECAD / EZDXF / ODA SDK
   - Protocol = Python / SDK / MCP-Adapter
   - Function = CAD/BIM Geometry Automation
   - Features = DXF, STEP, DWG via supported backend
   - Layer    = L1-L2 | P1
10 | CHROME DEVTOOLS MCP
   - Protocol = MCP / CDP
   - Function = Browser & WebUI Automation
   - Features = DOM, Diagnostics, E2E Testing
   - Layer    = L1-L3 | P1
```

## 2. TOP10 API-CALLS / THIRD-PARTY SOFTWARE / PLUGINS
```text
01 | GOOGLE DRIVE / DOCS / SHEETS
   - Access   = REST API / OAuth / Workspace Plugins
   - Use Case = SSOT, Reports, Engineering Matrices
   - Layer    = L1-L4 | P0
02 | GITHUB
   - Access   = REST / GraphQL / gh CLI / Plugin
   - Use Case = Versioning, PR, CI/CD, Backup
   - Layer    = L3-L4 | P0
03 | MULTI-LLM PROVIDER APIs
   - Access   = OpenAI / Anthropic / Gemini / Ollama
   - Use Case = MoE Routing, Tool Calls, Structured Output
   - Layer    = L4 | P0
04 | OPENALEX API
   - Access   = REST / SDK / Connector
   - Use Case = Scientific Search, Citation Graph
   - Layer    = L1 | P0
05 | CROSSREF / UNPAYWALL
   - Access   = REST / DOI Resolution
   - Use Case = Source Identity, OA Discovery
   - Layer    = L1-L3 | P0
06 | OEKOBAUDAT
   - Access   = Data Service / Dataset Exchange
   - Use Case = EPD, LCA, GWP, Lifecycle Modules
   - Layer    = L1-L3 | P0
07 | BUILDINGSMART bSDD
   - Access   = REST API
   - Use Case = BIM Semantics, Classification, Properties
   - Layer    = L1-L2 | P0
08 | MICROSOFT GRAPH
   - Access   = REST / OAuth / M365 Connectors
   - Use Case = SharePoint, OneDrive, Excel, Project Data
   - Layer    = L1-L4 | P1
09 | WOLFRAM
   - Access   = API / Plugin / MCP where available
   - Use Case = Symbolic Math, Independent Cross-Checks
   - Layer    = L2-L3 | P1
10 | LANGFUSE
   - Access   = REST / SDK
   - Use Case = Traces, EVAL, Cost and Token Control
   - Layer    = L3-L4 | P1
```

## 3. TOP20 AI ENGINEERING METHODS
```text
M01 | EXTERNAL MoE / MODEL-EFFORT ROUTING
    - Keys = Domain, Risk, Capability, Budget
    - Goal = Task-specific Model/Tool Assignment
M02 | DETERMINISTIC DAG / STATE MACHINE
    - Keys = Dependencies, States, Retries, Stop Gates
    - Goal = Reproducible Process Execution
M03 | SELF-REFINE / BOUNDED ITERATION
    - Keys = Observe, Evaluate, Improve, Verify, Stop
    - Goal = Measured Quality Improvement
M04 | PROCEDURAL LONG-CONTEXT INJECTION
    - Keys = Progressive Disclosure, Skill Loading
    - Goal = Just-in-time Rules and Task Knowledge
M05 | CONDITIONAL PATTERN MEMORY LOOKUP
    - Keys = Task, Material, Norm, Edition, Applicability
    - Goal = Reuse Validated Patterns, Not Old Conclusions
M06 | CONTEXT DISTILLER / NOISE REDUCTION
    - Keys = Deduplication, Compression, Prompt Synthesis
    - Goal = Preserve Constraints, Exceptions, Provenance
M07 | MVC / TL;DR / SIMPLEST-ML-READABLE
    - Keys = Minimum Viable Context, Key-Values, JSON/YAML
    - Goal = Maximum Signal per Token
M08 | INDEX-FIRST / HYBRID RETRIEVAL
    - Keys = Exact IDs, SQL, FTS5/BM25, Vector, RRF
    - Goal = Structured Retrieval before Semantic Fallback
M09 | MMR / CROSS-ENCODER RERANKING
    - Keys = Relevance, Diversity, Redundancy Penalty
    - Goal = Relevant, Nonredundant Evidence Selection
M10 | KNOWLEDGE GRAPH / GRAPHRAG
    - Keys = KO-ID, Typed Relations, Scoped Traversal
    - Goal = Traceable Engineering Knowledge Networks
M11 | CLAIM-LEVEL EVIDENCE GROUNDING
    - Keys = Claim-ID, Source-ID, Locator, Version, Status
    - Goal = NO_SOURCE_NO_CLAIM
M12 | NORMATIVE CONSTRAINT-AWARE RAG
    - Keys = Norm Edition, National Annex, Clause, Scope
    - Goal = Valid Normative Applicability and Abstention
M13 | DETERMINISTIC COMPUTATIONAL KERNEL
    - Keys = N-mm-MPa, Python, FEM, CAS, Tolerances
    - Goal = Solver-owned Numerical Results
M14 | SCHEMA-CONSTRAINED TOOL CALLING
    - Keys = JSON Schema, Pydantic, Protobuf, Unit Checks
    - Goal = Validated Input/Output and Error Contracts
M15 | RULE ENGINE / FAIL-CLOSED / HUMAN GATE
    - Keys = Decision Tables, Permissions, Abstention
    - Goal = No Unauthorized or Unvalidated Promotion
M16 | GOLDEN SLICE / MVP / TEST-DRIVEN EVAL
    - Keys = Regression, Property Tests, Metamorphic Tests
    - Goal = Measured Accuracy and Acceptance Criteria
M17 | INDEPENDENT VERIFICATION / FALSIFICATION
    - Keys = Separate Reviewer, Solver Cross-Check
    - Goal = Detect Errors, Conflicts and Missing Evidence
M18 | CONTENT-ADDRESSED IDENTITY / PROVENANCE
    - Keys = SHA-256, Canonical IDs, Versions, Audit Logs
    - Goal = Traceability and Representation Identity
M19 | INCREMENTAL INGESTION / CACHE / DEDUP
    - Keys = SQLite WAL, Checkpoints, Idempotency, TTL
    - Goal = Scalable, Repeatable Data Processing
M20 | LLM OBSERVABILITY / BUDGET CONTROL
    - Keys = Run-ID, Traces, Token Cost, Latency, Limits
    - Goal = Controlled Runtime and Measured Reliability
```

## Control key-values
- MAX_ACTIVE_MCP = 5 task-relevant server connections (proposal; prefer one gateway with narrowly scoped tools).
- HTTP = transport; MCP = application protocol; gRPC = typed RPC, typically over HTTP/2. These are not mutually exclusive.
- DB = SQLite/FTS5 for local exact/full-text retrieval; PostgreSQL/pgvector for optional vector service; no claim that pgvector runs on SQLite.
- COMPUTE = Python/SDK/CLI direct for local batch; MCP is a thin interface only if needed. Validate code editions, units, tolerances and solver benchmarks before engineering use.
- SECURITY = scoped identity, least privilege, read-only default, no public tunnel, secrets outside WORK, approval before mutation.
- EVAL = retrieval recall@k; claim/locator accuracy; numerical error vs trusted golden reference; tool success rate; cost and latency; targets must be specified per task.
- CONFIDENCE = no measured ranking or live vendor verification in this run; architecture priorities are qualitative.
- ACCESS = All adapter capabilities must be verified per runtime. RFEM gRPC/SDK compatibility, ODA and Wolfram licensing, and IDS validator support require qualification. Proposed adapters are not assertions of native vendor MCP support. LLM output is not deterministic at temperature zero.
- PROTOCOL_SOURCES = https://modelcontextprotocol.io/ ; https://grpc.io/docs/ ; https://fastapi.tiangolo.com/ ; https://github.com/jlowin/fastmcp
- TOOL_SOURCES = https://www.dlubal.com/ ; https://github.com/IfcOpenShell/IfcOpenShell ; https://numpy.org/ ; https://scipy.org/ ; https://www.sympy.org/ ; https://github.com/pcachim/eurocodepy ; https://sqlite.org/fts5.html ; https://github.com/pgvector/pgvector ; https://developers.google.com/drive/api/reference/rest/v3 ; https://help.openalex.org/access/connector/ ; https://github.com/upstash/context7 ; https://www.freecad.org/ ; https://ezdxf.readthedocs.io/ ; https://www.opendesign.com/ ; https://github.com/ChromeDevTools/chrome-devtools-mcp
- API_SOURCES = https://docs.github.com/en/rest ; https://platform.openai.com/docs/ ; https://docs.anthropic.com/ ; https://ai.google.dev/ ; https://ollama.com/ ; https://docs.openalex.org/ ; https://www.crossref.org/documentation/retrieve-metadata/rest-api/ ; https://unpaywall.org/products/api ; https://www.oekobaudat.de/ ; https://github.com/buildingSMART/bSDD ; https://learn.microsoft.com/en-us/graph/ ; https://www.wolfram.com/ ; https://langfuse.com/docs
- QA_STATUS = 10 + 10 + 20 entries; vendor links documentation pointers, not live verified (web disabled); architecture proposal not installed stack; independent review pending; no deployment or changes to prior release.
#EOF
