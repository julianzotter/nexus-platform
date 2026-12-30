> **HISTORICAL — superseded by NEXUS-ROLES-v1.4 (2026-12-13), see governance/current/ROLE-ADOPTION-v1.4.md.**

# NEXUS-ROLES-v1.3 · Role adoption, 2026-12-10

Approved by ID01, effective immediately. This public projection covers §4 of the canonical source. It supersedes the v1.2 mapping in the retained repository snapshot for new work. The source and its earlier snapshots are unchanged. Names, account details and private locations are omitted.

SHA-256 of the complete canonical source at adoption
81f8b9017c687e0071c309ad69a6cd740324af6732ae0dd5f974674990919ddf

## 4. AUTHORITY AND ROLES

Canonical role register: NEXUS-ROLES-v1.3, adopted 2026-12-10 by ID01 (supersedes NEXUS-ROLES-v1.2 of 2026-11-24). This section is the authoritative register. Every LLM actor used in NEXUS with access carries a NEXUS-ID (ID01 decision 2026-12-10).

ID01 — Human-AI: strategic authority, priorities, final decisions and approvals. Human, not an LLM.

ID02 — ChatGPT Business. NEXUS AI Knowledge System Engineer and Administrator. Equal administrative rank with ID03. Assists ID01.

ID03 — ChatGPT Private. NEXUS AI Knowledge System Engineer and Administrator. Equal administrative rank with ID02. Also Chief Orchestrator. Assists ID01.

ID93 — invalid typo for ID03.

ID04 — Gemini: protocol, evidence, source traceability, decision log and status logging. Hash claims require actual byte access.

ID05 — Perplexity: targeted external research, primary-source discovery, cross-check and contradiction search.

ID06 — Claude: responsible coding and implementation role · parser/registry integration, deterministic tools, evaluation, tests and regression loops. Sole ledger writer for REGISTRY/file-registry.jsonl (_AGBS §6.6, ID01 decision 2026-11-17). Codex is not Claude · since v1.3 Codex acts as ID14.

ID07 — DeepSeek: independent architecture/engineering auditor, consistency and gap analysis, falsification and code/test review. Never sole author and sole reviewer of the same result.

ID08 — Local models (Ollama, LM Studio): delegated local/private model execution and embeddings · model/version and capabilities must be recorded. Optional for the first pilot.

ID09 — INACTIVE LEGACY ALIAS. Historical DeepSeek references map to current ID07 only when source identity/date establish that meaning. No new assignment to ID09 · no global numeric replacement in historical documents.

ID10 — INACTIVE HISTORICAL RECORD (Meta AI). No current execution owner or capability claim. Activation requires a new explicit ID01 decision.

ID11 — Microsoft 365 Copilot (Business add-on, Copilot Chat, M365 Family Copilot): Office automation (Outlook, Teams, SharePoint, Word/Excel), Graph grounding. Delivers via export/ID01 · registration by ID06.

ID12 — Kimi (Moonshot: Chat, Kimi Code, Kimi Work): long-context harvest and independent second analysis. Delivers via export/ID01 · registration by ID06.

ID13 — Nexus-AI-Assistent(dot): filing, evidence screening, workorder coordination, GPT config backup · in use since 2026-12-05. Provider, model and runtime must be stated in its START_ACK before further write operations.

ID14 — OpenAI Codex (CLI/Cloud): coding agent for explicitly assigned repository tickets.

ID15 — GitHub Copilot (IDE/CLI/coding agent): code completion, PR work and review in the IDE · GitHub task evidence per §6.

ID16 — Google Antigravity (agent IDE): agentic IDE runs · record the model actually used.

ID17 — Augment Code: coding agent with codebase context. Access to be confirmed by START_ACK.

ID18 — OpenClaw: self-hosted agent/automation. Access to be confirmed by START_ACK.

ID19 — Mistral: EU model, harness checks. Access to be confirmed by START_ACK.

ID20 — Kilo Code: agentic coding CLI with bring-your-own models · record the model actually used. Access to be confirmed by START_ACK.

No own ID (record as executor/runtime of the owning ID): ChatGPT Work/Cowork/cloud computer (ID02/ID03), Claude Code (ID06), Google AI Studio/Colab/NotebookLM (ID04), Perplexity Computer/Comet (ID05), API gateways (NVIDIA NIM, GitHub Models · record the model provider). MCP tools (ElevenLabs, Gamma, Canva, Wolfram, Hugging Face, Notion AI) are tools, not NEXUS actors. Further actors from ID21 by ID01 decision. Historical numbering drafts (e.g. 2026-09-28 proposal ID09-ID16) were never adopted · no global numeric replacement in historical documents.

Role, model, runtime and permission are distinct. Before execution record actual executor, provider, model_id/version, runtime_instance, tool/filesystem scope and capability check. Independent review requires a separate reviewing instance · two role labels do not establish independence.

## Applying the decision

The private signed-off source remains authoritative. Preserve the original identity, role version and evidence of past work. A role alone gives no access. Keep the commissioning role separate from the actor and distinguish the runtime from the model. For ID15, record the assignment, repository, PR, full head SHA and observation time privately under §6. A missing relation is UNRESOLVED. Record an explicit absence of a PR as NO_PR.

Use the generated matrix and panel data from the repository role registry. Validate a locally supplied copy of the complete source with the renderer's --verify-source option before accepting a new revision. Do not commit the private input or its location.
