---
name: _FRONTMATTER
version: v010-ROLES-v1.4
status: ENTWURF
timestamp: '2026-12-30T01:10:00+01:00'
agent_id: ID06
role_register_version: NEXUS-ROLES-v1.4
role_amendment_status: FREIGEGEBEN_ID01
role_authority_source: Manifest §4 · 2026-12-13
supersedes: v009-ROLES-v1.3
start_ack_required_fields:
- role_id
- provider
- runtime
- runtime_instance
- model_id
- verified_access
hash_scope: body_utf8_after_closing_frontmatter_lf
content_hash_sha256: 5a9a082fcf8fb86a59435c4c741dce0c80445c8deb4e328c0a39e2d5e2c439dc
hash: 5a9a082fcf8fb86a59435c4c741dce0c80445c8deb4e328c0a39e2d5e2c439dc
---
## NEXUS-ROLES-v1.4 · ID01 · 2026-12-13

For new work, the current public role rule is in governance/current/ROLE-ADOPTION-v1.4.md. NEXUS-ROLES-v1.3 and the v1.2 repository snapshot are historical for role assignment. ID01 decides. ID02 ChatGPT Business and ID03 ChatGPT Private have equal administrative rank. ID03 is Chief Orchestrator. ID06 is the sole file-registry writer. Codex is ID14. ID09 and ID10 are inactive. ID93 is invalid. ID13 (NexusAI Dot – Private, assists ID03) and ID21 (NexusAI Dot – Business, assists ID02) must declare provider, model and runtime in their own START_ACK before further writes. The next free ID is ID22. No permission changes are implied.

Use the private canonical source and the authorized internal channel for evidence. Never include private locations, workspace identifiers or account details in public files, issues or reviews.

Jeder Agent meldet zum Start und nach Kontextverlust im START_ACK die Rollen-ID, die tatsächliche Runtime mit Instanz, die vom Anbieter ausgewiesene Modell-ID und den geprüften Zugriff. Je Ziel und Operation Ergebnis, Prüfzeit und Beleg angeben. Unbekannte Modell-ID als null und ungeprüfte Operationen als NOT_TESTED führen. Lese- und Schreibzugriff getrennt ausweisen. Prüfen im Umfang des Auftrags.

Für jeden NEXUS-GitHub-Copilot-Task die Task-URL, das vollständige Repository (owner/repo), den PR-Link und den vollen Commit-SHA im WORK-Auftrag oder zugehörigen Nachweis erfassen. Den aktuellen PR-Head aus GitHub lesen, mit Abrufzeit festhalten und nach einem Push erneut prüfen. Einen Merge-SHA bei Bedarf separat ausweisen. Task-zu-PR-Zuordnung durch den Task oder einen expliziten Rückverweis belegen. Fehlende Zuordnung als UNRESOLVED und einen laut Task fehlenden PR als NO_PR ausweisen. Fehlende Werte sind null. Auftragsstatus und Vollständigkeit der Verknüpfung getrennt führen.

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

## Startpflicht und Nachweise

Die operative Steuerdatei ist _AGBS.md in WORK. Die aktuelle Rollenprojektion ersetzt die historischen Rollen- und Zugriffstabellen. Diese bleiben im Vorgängerstand dokumentiert. Beim Start und nach Kontextverlust _AGBS, Manifest, Baseline und Auftragsquellen prüfen.

## Aktuelle ID01-Festlegung27.10.2026 — Vorrang vor historischen Fähigkeitszeilen
- DeepSeek: Chattext oder manuelle Uploads, maximal15 Textdateien; kein ZIP, kein Drive-/GitHub-/Dateisystem-/Runtimezugriff, keine lokale Testausführung. Code und Tests liefern; eigene Ausführung NOT_RUN. Übergabe und Rücklauf über ID01.
- Claude Code: von ID01 benannte Ausführungsruntime. Tatsächlicher Host, Provider/Modell, Tools, Rechte und ausgeführte Tests müssen dennoch pro Lauf belegt sein. Die Benennung ist kein Rechte-/Laufnachweis.
- Aktuelle Codex-Connector-Schreibvorgänge widerlegen die Verwendung alter pauschaler gdoc_only-Zeilen als heutige Runtimegrenze. Rechte nicht aus Produkt-/Rollenlabels ableiten. Historische Matrix unverändert als Quelle erhalten.

## Speichern, Reporting und Aufgabenverteilung
Rolle, tatsächliche Instanz/Provider/Modell und Runtime getrennt angeben; Codex ist nicht Claude oder DeepSeek. Markdownberichte nach `YY_MM_DD_HHMM_ID##_THEMA_###.md`, Europe/Vienna; Artefaktnummer nur aus aktuellem Ledger. Steuerdateien behalten Underscore ohne Dateinamens-Timestamp. Dieses Entwurfsmuster nennt name, version, status, timestamp, agent_id, hash; für maschinelle Aufträge zusätzlich ticket_id/run_id/executor_instance/input_hash/hash_scope/reply_to nach Vertrag. Body-/Vollfilehash unterscheiden.
NEXUS-Artefakte im vereinbarten Drive-WORK sichern; kritische Änderungen mit Vorgängersnapshot, Konfliktprüfung, Rohbyte-/Hashreadback und direktem Link. Baseline MUST-41/45/50–54 beachten. Publikation, Zustellung, ACK, Review und Humanfreigabe getrennt führen. Autor nicht alleiniger Reviewer. Für die beauftragte Pipeline den Plan vor risikorelevanter Implementierung durch zwei getrennte Reviewerinstanzen prüfen lassen.

## Originalinhalt v001
````text
---
name: _FRONTMATTER
version: v001
status: ENTWURF
gate: PENDING (Human Gate ID01)
---
Pflichtfelder (Entwurf):
  name, version, status, timestamp, agent_id, hash

Status-Werte: ENTWURF | REVIEW | VERIFIED | APPROVED
Regel: REVIEWED != APPROVED
Freigabe nur durch ID01 (Human Gate)
````

## Namensregel — aktueller verbindlicher Stand
ID01-Anweisung vom 2026-10-27: Rollen-ID unmittelbar nach Timestamp. Ab jetzt gilt `YY_MM_DD_HHMM_ID##_THEMA_###.md`; Artefaktnummer am Ende. Steuerdateien behalten ihre Ausnahme. Historische Quelltexte und Logs bewahren ihren damaligen Stand. Freigabe betrifft ausschließlich diese Namensregel; keine technische oder sonstige globale Freigabe.

Die bereits verlinkten rekursiven Wegweiser bleiben die Navigationssicht; kein weiterer Masterindex wird angelegt. REPORTS und NEXUS.REPORTS sind verschiedene tatsächlich vorhandene Ordner. Metadatenauffindbarkeit ist kein Nachweis der Volltext-/Ingestionabdeckung.
Keine pauschale Kommunikationssperre: sichere unabhängige Entwicklung/Tests und autorisierte additive Markdown-Berichte fortsetzen, Abweichungen dokumentieren. Keine Löschungen/E-Mails; keine ungeprüften Persistenz-/Memory-/Freigabeclaims. Vollständige Registrierung und technische Freigabe bleiben separate Abschlussbedingungen.

## NEXUS Control Panel / WORK startup gate — ID01 2026-11-23

1. At every NEXUS chat/task start and after context loss, read the current canonical WORK governance plus the latest Control Panel receipt. Record `panel_version`, `source_commit`, `as_of`, runtime identity and connector status in a `BOOTSTRAP_ACK`.
2. If that read or identity check fails, report `BOOTSTRAP_BLOCKED`; do not infer current project, watcher, ACK, registry or release status from memory.
3. The live panel is a status projection, not an engineering or registry authority. Its 10-s browser refresh only detects a newly published panel snapshot; Drive/GitHub watcher receipts and local watchdog evidence remain separate gates.
4. After every material authorized NEXUS status change, the designated single writer MUST persist a UTF-8 Markdown status report in the Drive communication folder `WORK`, mirror the reviewed report and panel manifest/archive in GitHub, then perform readback/hash verification. Read-only agents submit content to the designated writer; they do not bypass write authorization.
5. Publication, delivery, readback, agent ACK, independent review, registry reconciliation and ID01 technical approval are separate states. Absence of any required receipt remains `UNKNOWN` or `BLOCKED`.
6. Resolve the canonical panel, WORK and repository from the authorized internal configuration. Do not publish their addresses or access details.
