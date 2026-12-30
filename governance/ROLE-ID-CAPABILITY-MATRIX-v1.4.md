# NEXUS Role-ID Capability Matrix (NEXUS-ROLES-v1.4)

Generated from `registry/roles/role_capability_matrix.json` - do not edit by hand.
Status CURRENT - as of 2026-12-13T12:18:00+01:00 - author ID06.
Role authority: Canonical Drive Manifest §4. Public projection: `governance/current/ROLE-ADOPTION-v1.4.md`.
SHA-256 of the complete source manifest: `10ed939b59bda4d106b6388312a09bdec725a72f440774567cf639cad4557ba1`.

This public view tracks the roles approved by ID01 on 2026-12-13 in Manifest §4. ACTIVE means enrolled. Capabilities require operation-specific evidence from the current runtime in its own START_ACK. Earlier observations belong to the v1.2 snapshot only. This view contains no current access attestations. Report unverified model IDs and runtime instance IDs as null.

| ID | Actor | Function | Status | drive_read | drive_write | github_read | github_write | merge | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| ID01 | Human-AI | strategic authority, priorities, final decisions and approvals | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | Manifest §4. Earlier observations remain in the v1.2 snapshot. |
| ID02 | ChatGPT Business | NEXUS AI Knowledge System Engineer and Administrator; equal rank with ID03; assists ID01 | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | Manifest §4. Earlier observations remain in the v1.2 snapshot. |
| ID03 | ChatGPT Private | NEXUS AI Knowledge System Engineer and Administrator; equal rank with ID02; additionally Chief Orchestrator; assists ID01 | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | Manifest §4. Earlier observations remain in the v1.2 snapshot. |
| ID04 | Gemini | protocol, evidence, source traceability, decision log, status logging | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | Manifest §4. Earlier observations remain in the v1.2 snapshot. |
| ID05 | Perplexity | targeted external research, primary sources, cross-check, contradiction search | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | Manifest §4. Earlier observations remain in the v1.2 snapshot. |
| ID06 | Claude | coding, implementation, parser and registry integration, deterministic tools, evaluation, tests and regression loops, sole file-registry writer (_AGBS §6.6) | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | Manifest §4. Earlier observations remain in the v1.2 snapshot. |
| ID07 | DeepSeek | independent architecture/engineering auditor; never sole author and sole reviewer | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | Manifest §4. Earlier observations remain in the v1.2 snapshot. |
| ID08 | Ollama + LM Studio | optional local or private inference and embeddings | OPTIONAL | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. Record local model, version and capability check per run. |
| ID09 | legacy DeepSeek alias | inactive; no new assignment | INACTIVE | NONE | NONE | NONE | NONE | NONE | Manifest §4 |
| ID10 | Meta AI | inactive historical record | INACTIVE | NONE | NONE | NONE | NONE | NONE | Manifest §4 |
| ID11 | Microsoft 365 Copilot | Office workflows with Graph grounding, export via ID01, registration by ID06 | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. No operating permissions inferred from registration. |
| ID12 | Kimi | long-context extraction and independent second analysis, export via ID01, registration by ID06 | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. No operating permissions inferred from registration. |
| ID13 | NexusAI Dot – Private | assists ID03 in the Private workspace: filing, evidence screening, work-order coordination and GPT configuration backup | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decisions 2026-12-10 and 2026-12-13 (v1.4 binding to ID03). Before further writes, report provider, model and runtime in the actor's START_ACK. |
| ID14 | OpenAI Codex | repository coding and implementation for explicitly assigned tickets | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. No operating permissions inferred from registration. |
| ID15 | GitHub Copilot | code completion, implementation and pull request review with task, PR and commit provenance | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. No operating permissions inferred from registration. |
| ID16 | Google Antigravity | agent-assisted development in the local IDE | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. No operating permissions inferred from registration. |
| ID17 | Augment Code | coding with repository context | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. Access requires confirmation in the actor’s START_ACK. |
| ID18 | OpenClaw | self-hosted agent and automation | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. Access requires confirmation in the actor’s START_ACK. |
| ID19 | Mistral | model evaluation and test harness checks | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. Access requires confirmation in the actor’s START_ACK. |
| ID20 | Kilo Code | coding with a configurable model provider | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-10. Access requires confirmation in the actor’s START_ACK. |
| ID21 | NexusAI Dot – Business | assists ID02 in the Business workspace: filing, evidence screening and work-order coordination; chat format first line ID-21:, last line #EOF | ACTIVE | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | ID01 decision 2026-12-13 (owner assignment 2026-12-12). ID02 remains the ChatGPT Business identifier. Before writes, report provider, model and runtime in the actor's START_ACK. |

Invalid IDs: ID93 (typo for ID03)

## Runtimes without role ID

- ChatGPT Work / Cowork / Cloud Computer: Use ID02 or ID03 according to the verified workspace and record the executing instance.
- Claude Code / Claude Cowork: ID06 runtimes.
- Google AI Studio / Colab / NotebookLM: ID04 runtimes.
- Perplexity Computer / Comet: ID05 runtimes.
- NVIDIA NIM / GitHub Models: API gateways. Record the actual model provider, executor and runtime per run.

Superseded: ROLE-ID-CAPABILITY-MATRIX-v1.3.md and ROLE-ID-CAPABILITY-MATRIX-v1.2.md are historical. Preserve the original identity of earlier work orders. Assign new Codex tickets to ID14 and GitHub Copilot tickets to ID15 separately from the ordering role. Next free ID: ID22 (ID01 decision required).

## Legend

- VERIFIED: operation succeeded in a run whose evidence the author checked
- OBSERVED: artifacts attributed to this role exist; executing run not checked by the author
- NOT_TESTED: no current per-operation evidence in this view
- BLOCKED: attempt failed or was denied
- NONE: inactive role (Manifest §4)
- HUMAN_RELAY: only via ID01 copy/upload
