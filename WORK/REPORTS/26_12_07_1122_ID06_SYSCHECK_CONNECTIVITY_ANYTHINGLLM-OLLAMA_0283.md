---
name: 26_12_07_1122_ID06_SYSCHECK_CONNECTIVITY_ANYTHINGLLM-OLLAMA_0283
description: "ID06 Systemcheck + Connector-Test (Cloud-Session) und Umsetzung Report 0282 §9: Privacy dev_open (ID01), RAG-Eval-Harness, Windows-Systemcheck-Skripte, Device-/Claim-Register"
version: 1.0.0
status: ENTWURF
timestamp: "2026-12-07T11:22+01:00"
tasks_done: [Connector-Identitaetsabfragen 8/8, GitHub Auth+PR+CI, Privacy dev_open + 4 Tests, nexus_rag_eval + 4 Tests, nexus_syscheck/Test-NexusSystem.ps1/.cmd + 5 Tests, devices.jsonl + claims.jsonl, Ledger-Kollision 0280 aufgeloest -> 0282]
tasks_open: [Test-NexusSystem.cmd auf DEV-JUL und DEV-LEGION-LT (ID01), OAuth-Refresh Drive-Sync-Workflows, Reconnect PayPal/Wolfram/Slack/BigQuery/Datadog, Review Branch claude/compassionate-keller-j0eikn (nicht ID06), PR nur auf ID01-Auftrag]
problems: ["Cloud-Session hat keinen Zugriff auf JUL (Remote Control: not_available)", "CI main: Drive-Workflows rot (OAuth)", "Ledger ohne Mehrschreiber-Sperre -> Kollision 0280", "2 vorbestehende Fehler tests/test_data_dashboard.py"]
open_questions: ["E1 Syscheck JUL jetzt?", "E2 Laptop-Runbook 0282 §6.1 jetzt?", "E3 Ledger-Lock einfuehren?", "E4 PR oeffnen?"]
result_check: "pytest: neue Tests 9 passed; orchestrator 63 passed/2 skipped; Gesamtsuite 587 passed/2 failed (vorbestehend, per stash verifiziert)/2 skipped; ledger check 86 OK; Windows NICHT getestet"
ts_utc: "2026-12-07T10:22Z"
agent_id: ID06
executor: "Claude (claude.ai Cloud-Session, Linux-Sandbox), Connectoren Drive/Gmail/Calendar/Notion/HF/Dropbox/M365/OpenAlex, gh CLI"
wo_id: "Chat-Auftrag ID01 2026-12-07 (Naechste Schritte 0282 §9 + Systemcheck + Privacy-Entscheid)"
agbs_gelesen: "v007.3 governance/current/_AGBS.md; WORK/Folder.md gdrive:1nDjF78dq3l8PGpXsauzBz1bzHescDSwv"
ledger_nr: "0283"
persistence: WRITTEN_UNVERIFIED
---
# ID06 · Systemcheck + Connectivity · AnythingLLM/Ollama-Folgeschritte

## TL;DR
- 8/8 Cloud-Connectoren antworten. Die Drive-Sync-Workflows auf main sind rot (OAuth-Refresh). Lokale Geräte konnte ich nicht prüfen, weil diese Cloud-Session sie nicht erreicht.
- Neu im Repo: ein Windows-Systemcheck (`Test-NexusSystem.cmd`), ein Messwerkzeug für die RAG-Treffergüte, der Privacy-Modus `dev_open` (ID01-Entscheid) sowie ein Geräte- und Claim-Register.
- Nächster Schritt (ID01): `Test-NexusSystem.cmd DEV-JUL` und `DEV-LEGION-LT` ausführen und die Reports in WORK ablegen.

## 1 Statustabelle (nur dieser Lauf)
| Komponente | Status | Detail | gemessen um (UTC) |
|---|---|---|---|
| Google Drive | OK | Suche/Lesen/Anlage, WORK-Ordner lesbar | 10:15 |
| Gmail | OK | list_labels (nur lesend) | 10:15 |
| Google Calendar | OK | 2 Kalender | 10:15 |
| Notion | OK | Workspace erreichbar; memory-search 0 Treffer | 10:15 |
| Hugging Face | OK | ZOTTERCONSULT; OAuth läuft 14:15Z ab | 10:15 |
| Dropbox | OK | who_am_i | 10:15 |
| Microsoft 365 | OK | get_me | 10:15 |
| OpenAlex | OK | Konto ohne beanspruchtes Autorenprofil | 10:15 |
| PayPal, Wolfram | RECONNECT | needs_reconnect | 10:15 |
| Slack, BigQuery, AngelList | RECONNECT | connect_incomplete | 10:15 |
| Datadog, BigQuery (Plugin) | RECONNECT | OAuth nötig | 10:20 |
| Plugin-MCPs (amplitude, figma, github, linear, atlassian, nimble u. a.) | FAIL | Proxy 403: Host nicht erlaubt (Sandbox-Netz) | 10:20 |
| GitHub `gh` | OK | Login julianzotter, 4 offene PRs | 10:16 |
| CI main „NEXUS GitHub to WORK“ | FAIL | Schritt „Check Drive credentials…“ | 10:16 |
| CI main „NEXUS Drive to GitHub“ | FAIL | „Poll Drive changes“ / „Assert initialization“ | 10:16 |
| Remote Control JUL (3 Ordner) | NICHT GEPRÜFT | `not_available` für Cloud-Sessions | 10:17 |
| DEV-JUL Ollama/AnythingLLM/MCP 8766/Tower 8770 | NICHT GEPRÜFT | kein Gerätezugriff → Skript bereitgestellt | – |
| DEV-LEGION-LT | NICHT GEPRÜFT | ungemessen (Claim C04 UNVERIFIED) | – |
| Sandbox (Linux, 4 vCPU, 15 GB) | OK | Python 3, pytest, gh; kein Docker, kein Ollama | 10:18 |
| Smoke-Lauf `nexus_syscheck.py` (Sandbox) | OK (Funktion) | PASS 2 / WARN 1 / FAIL 3 / NOT_RUN 3 / NOT_INSTALLED 2. Erwartbar, weil kein Windows | 10:18 |

## 2 Delta zum Vorlauf (0282, 10:58 Vienna)
- Neu: Connector-Messwerte (0282 hatte keine).
- Neu: Orchestrator `local.model` = `nexus-q35-9b-16k`. Vorher `qwen2.5:7b`, das auf JUL nicht installiert ist (C13 → C16).
- Neu: Privacy-Modus `dev_open` aktiv (C15).
- Ledger: Report 0282 wurde von 0280 umnummeriert, weil 0280/0281 bereits von PR #221 belegt waren.

## 3 Umgesetzt (Branch `claude/compassionate-keller-j0eikn` @3bbb73b)
| Artefakt | Zweck | Test |
|---|---|---|
| `orchestrator/nexus_orch/core.py`, `config/routing.json` | `privacy.mode = dev_open` bis zum Release nach der Beta (ID01). Marker werden weiter erkannt und auditiert (`privacy_marker_hit`). `NEXUS_PRIVACY_MODE=enforce` stellt das Gate sofort wieder her | 4 neue Tests; 63 passed |
| `integrations/anythingllm/nexus_rag_eval/` | hit@k, MRR und Enthaltungsrate über `/vector-search`, deterministisch, ohne LLM; Gold-JSONL | 4 Tests (Fake-Server); gegen echte Instanz NOT_RUN |
| `local_stack/windows/nexus_syscheck.py` + `Test-NexusSystem.ps1/.cmd` | Systemcheck, nur lesend, Prüfungen S01–S11 (siehe unten) | 5 Tests; Windows NOT_RUN |
| `USECASES/OLLAMA_AnythingLLM/registers/devices.jsonl`, `claims.jsonl` | 4 Geräte, 18 Claims mit Evidenz und Status | ledger/JSON valide |

Die Prüfungen S01–S11 decken ab:
- System und Ollama-Umgebungsvariablen (Soll/Ist), GPU, Ollama-Modelle und CPU-Offload.
- Ports, AnythingLLM, MCP-Gateway (erwartet 401 ohne Token) und Control Tower.
- Drive G:, `_AGBS.md`/`Folder.md` mit SHA-256, Werkzeuge und die geplante Aufgabe.
- Secrets werden nur als SET/NOT_SET ausgegeben.

**Ausführen (ID01, lokal):**
```bat
local_stack\windows\Test-NexusSystem.cmd DEV-JUL
```
```powershell
.\local_stack\windows\Test-NexusSystem.ps1 -Device DEV-LEGION-LT -DeepLocal -PublishToDrive
```
- Report: `%LOCALAPPDATA%\NEXUS\local\reports\syscheck_*.json|.md|.json.sha256`.
- Mit `-PublishToDrive` wird zusätzlich nach `USECASES\OLLAMA_AnythingLLM\syscheck\` kopiert, mit SHA-256-Readback.
- Exit-Code 1 bei mindestens einem FAIL.

## 4 Risiken
- `#P1 --> Drive-Sync OAuth rot --> Refresh-Token in GitHub Secrets erneuern (ID01), dann Workflow manuell starten`
- `#P1 --> Ledger ohne Sperre (Kollision 0280) --> vor allocate Remote-Branches prüfen (heute manuell gemacht); Lock-Datei oder Vergabe nur auf main`
- `#P2 --> dev_open vergessen vor Release --> Release-Checkliste: NEXUS_PRIVACY_MODE=enforce plus Test test_env_enforce_overrides_dev_open`
- `#P2 --> AnythingLLM-API-Key ohne Scope (C08) --> Key nur lokal, nie in WORK/Drive; nur 127.0.0.1 binden`
- `#P2 --> Lokale Geräte ungeprüft --> Syscheck JUL/Laptop ausführen`
- `#P3 --> 2 vorbestehende Dashboard-Testfehler --> eigenes Ticket; nicht durch diesen Branch verursacht (stash-Vergleich)`
- `#P3 --> HF-OAuth läuft heute 14:15Z ab --> bei Bedarf neu verbinden`

## 5 Top-3 nächste Schritte
1. **Haftung/Sicherheit:** OAuth der Drive-Sync-Workflows erneuern (ID01). Ohne das gibt es keinen Drive↔GitHub-Abgleich.
2. **Projekte:** Syscheck auf DEV-JUL und DEV-LEGION-LT laufen lassen, danach Runbook 0282 §6.1 auf dem Laptop (Ollama, Modelle, Benchmark).
3. **Auftrag:** Unabhängiges Review des Branches (nicht ID06), danach PR nur auf ID01-Auftrag. Anschließend `nexus_rag_eval` gegen einen AnythingLLM-Workspace mit 10–20 Gold-Fragen.

## 6 Offene Entscheide ID01
- E1 Syscheck JUL: **JETZT / SPAETER**
- E2 Laptop-Runbook: **JETZT / SPAETER**
- E3 Ledger-Lock: **JA / NEIN**
- E4 PR öffnen: **JA / NEIN**
- E5 Reviewer: **ID02 / ID03 / ID05**

## 7 Belege
- Report 0282 (Drive `14Sn63lL04Fa8gFoVpDbocwxG0Nql59_-`, Repo `USECASES/OLLAMA_AnythingLLM/…_0282.md`).
- Commits `0f45c13` (Ledger 0282), `3bbb73b` (Code, Tests, Register).
- AGENTS.md Punkte 6, 7 und 10: Status nur mit Beleg. Kein Gerätewert in diesem Report stammt aus einer Schätzung.

LOG: Repo `WORK/REPORTS/26_12_07_1122_ID06_SYSCHECK_CONNECTIVITY_ANYTHINGLLM-OLLAMA_0283.md` + Drive WORK (Readback-Hash siehe Chat)
