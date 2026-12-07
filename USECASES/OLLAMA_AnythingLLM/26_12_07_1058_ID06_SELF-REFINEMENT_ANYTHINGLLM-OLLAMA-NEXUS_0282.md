---
name: "26_12_07_1058_ID06_SELF-REFINEMENT_ANYTHINGLLM-OLLAMA-NEXUS_0280"
description: "Konsolidierte Kontext-/Roadmap-Analyse aller AnythingLLM-/Ollama-Artefakte (ID03, ID05, ID06) und Self-Refinement-Strategie fuer Scope, Intent, Main Goals und CoT-Workflow"
tasks: "erledigt: 7 Quellen geparst, 18 Befunde konsolidiert, Claim-Register, Roadmap P0-P5, Self-Refinement-Loop, CoT-Template, Eval-Harness-Skizze | offen: alle Geraetetests (NOT_RUN), ID01-Entscheide E1-E12"
probleme: "Keine Laufzeitevidenz auf JUL/Legion/Android; 9 Vorgaenger-Reports WRITTEN_UNVERIFIED bzw. UNREGISTERED; MCP-Gateway-Token fehlt in allen bisherigen AnythingLLM-Konfigs"
offene_fragen: "E1-E12 (Abschnitt 8)"
pruefstatus: "Quellenpruefung DONE; Literatur 10/10 via OpenAlex exakt aufgeloest; Repo-Fakten Datei:Zeile geprueft (d254412); Laufzeittests NOT_RUN; kein unabhaengiger Review"
version: "1.0"
artifact_type: ANALYSIS_STRATEGY
agent_id: ID06
runtime: "Claude Code (claude.ai/code Cloud-Session) + Google-Drive-Connector + git/gh (nexus-platform)"
model_id: "claude-opus-5-5 (konfiguriert; ausliefernde Modell-ID nicht separat geprueft)"
timestamp: "2026-12-07T10:58:00+01:00"
status: PROPOSED
registration_status: REGISTRATION_PENDING
ledger_nr: "0280 (registry/report-ledger.jsonl, ALLOCATED)"
agbs_gelesen: "_AGBS v007.3, Repo-Spiegel governance/current/_AGBS.md @ d254412 (Drive-Kanon 10TzHQ... nicht neu gelesen)"
folder_md_gelesen: "gdrive:1nDjF78dq3l8PGpXsauzBz1bzHescDSwv, Abruf 2026-12-07 10:5x"
ablage_ziel: "USECASES/OLLAMA_AnythingLLM (gdrive:1CgL31Hr_iclym9qFxGBpmV7cBqR2VfW4); Repo-Spiegel Branch claude/compassionate-keller-j0eikn"
ersetzt: null
nicht_ueberschrieben: "26_12_07_Claude-AnythingLLM-mit-Ollama-einrichten.md (gdrive:1xssphWg2_1HbQXUGKZ2Ue0NOVKRI3O81) bleibt unveraendert (R1)"
---
# AnythingLLM + Ollama im NEXUS AI AEC: Kontextanalyse, Roadmap, Self-Refinement-Strategie (ID06)

## 0 TL;DR
- **Stand:** 9 Artefakte in 2 Tagen (ID03 ×3, ID06 ×6), 0 Geräteläufe. Architektur konvergiert (Docker-Hub am PC JUL, Browser am Legion-Laptop, Android per QR), Evidenz stagniert bei `NOT_RUN`.
- **Kernproblem:** Analyse-Schleife ohne externes Feedback. Iteriert wird an Dokumenten, nicht an Messwerten → Self-Refinement ohne Verifier (laut Huang 2024, Kamoi 2024 wirkungslos).
- **3 neue Blocker-Befunde:** (F4) MCP-Gateway 8766 verlangt Bearer-Token, alle bisherigen AnythingLLM-MCP-Konfigs ohne `headers` → 401 zu erwarten. (F5) `OLLAMA_HOST=127.0.0.1` vs. Docker-Topologie B (`host.docker.internal`) ungetestet. (F17) Query-Mode enthält sich nur bei 0 Treffern → ID03-Abnahme „10/10 Enthaltungen" per Konfig allein nicht erreichbar.
- **Strategie:** Closed Loop `PLAN → RUN → MEASURE → CRITIQUE → REFINE → REGISTER` mit ausschließlich **extrinsischen Verifiern** (ollama ps, nvidia-smi, vector-search hit@5, SHA-256, pytest). Ein Claim-Register statt neuer Reports; Report nur bei Metrik-Delta.
- **Nächster Schritt (30 min, ID01 am Legion-Laptop):** Runbook §6.1 → liefert erste echte Messung (T-L1…T-L4).

## 1 START_ACK / Quellenstand
| # | Quelle | Typ | Stand / Beleg |
|---|---|---|---|
| Q1 | `26_12_07_ChatGPT-AnythingLLM_Integration_Guide.md` (ID03-Chat) | Upload | Export 07.12. 10:46 |
| Q2 | `26_12_05_2127_ID03_REPOANALYSE_ANYTHINGLLM_LEDGER-PENDING.md` | Upload | ZIP = Commit `b014470`, SHA-256 `deec270c…d99a` (laut ID03) |
| Q3 | `26_12_05_2104_ID03_ANYTHINGLLM-MULTIDEVICE-AEC-CAD_v0.1.md` | Upload | PROPOSED, NOT_RUN |
| Q4 | `26_12_05_2057_ID03_ANYTHINGLLM-NEXUS-INTEGRATION_v0.1.md` | Upload | PROPOSED, NOT_RUN |
| Q5 | `NEXUS_OLLAMA_TESTS_ChatHistory.json` (PowerShell-Log, ID05-Chat) | Upload | hwbench `20261125_014609` |
| Q6 | `26_12_07_Claude-AnythingLLM-mit-Ollama-einrichten.md` (ID06-Chat, 05.–07.12.) | Drive `1xssphWg…O81` | 80,4 KB, SHA-256 `05e7a7d5…7ced` (Download dieses Laufs) |
| Q7 | Repo `julianzotter/nexus-platform` | git | `d254412` (Merge PR #218, 06.12.) |
| Q8 | `local_stack/README.md`, `local_stack/MEASUREMENTS.md`, `mcp_gateway.py`, `orchestrator/config/routing.json` | Repo | @ `d254412` |
| Q9 | WORK `Folder.md`, `_AGBS v007.3` (Repo-Spiegel) | Drive / Repo | gelesen; Drive-Kanon `_AGBS.md` nicht neu gelesen |
| Q10 | 10 Fachpublikationen Self-Correction / RAG-Evaluation | OpenAlex | 10/10 exakt aufgelöst (§10) |

Zugriff dieses Laufs: Drive lesen OK, Drive schreiben = diese Datei; Repo lesen/schreiben OK (Branch); Windows-PC, Legion, Android: NOT_TESTED (keine Maschine angebunden). Persönliches Memory/History-Log: nur über Q1/Q6 (Chatexporte) erfasst; LLM-HISTORY-LOG-Ordner in diesem Lauf nicht gelesen.

## 2 Scope · Intent · Main Goals (konsolidiert)
| Feld | Inhalt |
|---|---|
| **Scope** | AnythingLLM (Desktop/Docker/Mobile) als RAG- und Agenten-Frontend über lokalem Ollama-Stack in NEXUS AI AEC; Geräte: PC JUL, Legion-Laptop, Android. Wissen: freigegebene Exporte aus Drive-SSOT (DATAHOLZ, CAD-Graph, ezdxf-Doku). |
| **Out of Scope** | Normaussagen/Bemessung durch LLM (EC2-Probe 25.11. fachlich falsch, Q5 Z. 331–343) – Bemessung nur deterministische Kerne (`ec5_core`, Solver) + ID01. |
| **Intent** | Integrationsentscheidung auf **gemessene** Evidenz stützen; Wissensabfrage mit Fundstelle + Enthaltung; Agenten-Vernetzung über MCP/API. |
| **MG1** | Lokales Modell je Gerät GPU-fit + reproduzierbar (Device-/Model-Register). |
| **MG2** | Quellengebundenes RAG: Fundstelle `source_id|revision|locator`, hit@5 ≥ 0,8, Enthaltung bei fehlender Evidenz. |
| **MG3** | Anschluss NEXUS: MCP-Gateway 8766 (Tools hinein), Developer-API (Abfrage hinaus), Control Tower (Status). |
| **MG4** | Audit-fähige Persistenz: Report → Readback → Register; Autor ≠ Reviewer. |
| **MG5 (neu)** | Selbstverbesserung des Workflows: jede Iteration erzeugt Metrik-Delta oder wird verworfen. |

## 3 Claim-Register (verdichtet, Status nach AGBs §7 / Baseline)
| ID | Aussage | Beleg | Status |
|---|---|---|---|
| C01 | JUL = Lenovo 90Q900D0GF (Legion **T5 Desktop**), i9-11900K, 31,7 GB, RTX 3080 10240 MiB, Treiber 610.60, Ollama 0.40.11 | MEASUREMENTS.md, Q5 | VERIFIED (Messung) |
| C02 | `nexus-q35-9b-16k`: 80,5 tok/s, 100 % GPU, 9533 MiB GPU gesamt (inkl. ~2,8 GB Desktop), Reserve 707 MiB | Q5 Z. 25, MEASUREMENTS | VERIFIED, n = 1 |
| C03 | `qwen3.5:9b` ohne Kontextgrenze → 262144 ctx, 13 GB, 42/58 CPU/GPU, 7,99 tok/s | Q5 Z. 294–304 | VERIFIED |
| C04 | Legion-Laptop RTX 4080 (Laptop-GPU, Herstellerangabe 12 GB) | ID01-Angabe Q1 | UNVERIFIED (kein hwbench) |
| C05 | AnythingLLM sendet `num_ctx = min(Nutzerwert, Modellmax)`, Default ≤ 16384 | ID06-Code-Analyse Q6, `server/utils/AiProviders/ollama/index.js:189-216` | CODE-BELEGT, NOT_RUN |
| C06 | AnythingLLM sendet `keep_alive` je Anfrage (Default 300 s) | Q6 B2 | CODE-BELEGT; Vorrang vor `OLLAMA_KEEP_ALIVE=30m` ungetestet |
| C07 | Query Mode verweigert nur bei 0 Kontext-Chunks; Schwelle 0,25; topN 4 | Q6 B4/B8 | CODE-BELEGT |
| C08 | API-Key ohne Scope = Vollzugriff | Q6 B9 | CODE-BELEGT |
| C09 | Websuche (You.com, Fallback DuckDuckGo) Standard-Skill | Q1, Q6 B13 | DOC+CODE-BELEGT |
| C10 | Kein Parser für XML/DXF/IFC | Q2, Q6 B15 | CODE-BELEGT |
| C11 | Drive-ZIP = Commit `b014470`; `master 0448b83` ändert nur `server/index.js` (Body-Limit) | Q2 | ID03-VERIFIED (Blob-Hash), von ID06 nicht nachgeprüft |
| C12 | MCP-Gateway 8766 verlangt Token (`require_token` Default `True`) | `local_stack/nexus_local/mcp_gateway.py:436`, README „Authorization: Bearer" | CODE-BELEGT (dieser Lauf) |
| C13 | Orchestrator Privacy-Route nutzt `qwen2.5:7b` – auf JUL nicht installiert | `orchestrator/config/routing.json:33`, Q5 `ollama list` | CODE-BELEGT + LOG → RISIKO |
| C14 | Ollama-Env final: `HOST=127.0.0.1:11434`, `MAX_LOADED_MODELS=2`, `CONTEXT_LENGTH=16384` | MEASUREMENTS.md | DOKUMENTIERT; Wirksamkeit am Gerät nicht re-geprüft |

## 4 Befunde (Widersprüche, Lücken, Risiken) – agentenübergreifend
| # | Befund | Quelle | Wirkung | Korrektur |
|---|---|---|---|---|
| F1 | „Legion" mehrdeutig: Legion **T5** = Desktop JUL (RTX 3080); Legion-**Laptop** (RTX 4080). ID03 übertrug PC-Benchmark auf Laptop; ID06-K1 verwechselte umgekehrt (später korrigiert). | Q1, Q6, MEASUREMENTS | Falsche Parameter auf falschem Gerät | Device-Register mit IDs `DEV-JUL`, `DEV-LEGION-LT`, `DEV-ANDROID`; jede Aussage trägt Device-ID |
| F2 | ID03-Kurzanleitung Schritt 1 `ollama run qwen3.5:9b` reproduziert C03 (256K-Fehlstart) | Q1 Z. 105–108 | 8 tok/s, CPU-Offload | Runbook §6.1 (erst 16K-Variante anlegen) – bereits ID06-K7 |
| F3 | Messstatistik n = 1; 32K (44,2) < 64K (62,1) tok/s als „Rauschen" erklärt; MEASUREMENTS nennt 115 Tokens, Chat 256 | Q5, MEASUREMENTS | Nicht reproduzierbar, Ursache offen | n ≥ 5 je Variante, Median + IQR, fixe `num_predict`, Warmup-Lauf verwerfen |
| F4 | MCP-Konfig in Q4 und Q6 ohne `headers.Authorization` | C12 | Handshake 401 → T-A6 FAIL by design | `"headers":{"Authorization":"Bearer <token.txt>"}`; Header-Support in AnythingLLM-Hypervisor verifizieren (T-B2) |
| F5 | `OLLAMA_HOST=127.0.0.1` (Härtung) vs. Topologie B (Container → `host.docker.internal:11434`) und Laptop-Variante „braucht `OLLAMA_HOST=0.0.0.0`" (Q6 §3) | C14, Q2, Q6 | Docker-Hub evtl. ohne Modell; 0.0.0.0 öffnet Ollama ins LAN | Test T-B3 vor Docker-Install; Ollama nie auf 0.0.0.0, Zugriff nur über AnythingLLM (Q6 §4 bestätigt) |
| F6 | `keep_alive` 300 s (AnythingLLM) vs. 30 m (Env) | C06 | Häufiges Entladen → Ladezeit 8 s je Kaltstart | In AnythingLLM Keep-Alive explizit setzen; T-B4 |
| F7 | Abnahme „10/10 Enthaltungen" (Q4) vs. Code: Enthaltung nur bei 0 Treffern | C07 | Kriterium unerfüllbar per Konfig | NEXUS-Adapter mit Score-Gate (CRAG-Prinzip, Yan 2026): Antwort nur wenn top-1-Score ≥ kalibrierte Schwelle, sonst Enthaltung |
| F8 | Top-5-Abnahme bei Default topN 4 | C07 | hit@5 nicht messbar | Workspace topN ≥ 5 setzen (Q6 B4) |
| F9 | Embedder Default `all-MiniLM-L6-v2` (englisch) für deutsche Normtexte | Q6 B3 | Recall-Verlust wahrscheinlich, nicht gemessen | T-A7 Dreiervergleich vor erstem Produktivimport (Re-Embedding bei Wechsel) |
| F10 | Desktop ab v1.2x: eingebaute Engine (Lemonade/llama.cpp) – ID03 empfiehlt sie am Laptop, ID06 bleibt bei Ollama | Q1, Q2, Q6 | Zwei Engines → hwbench nicht übertragbar | Ollama = Referenz-Engine (gemessen, Gateway-gebunden); Built-in nur als eigene Variante mit eigenem Bench |
| F11 | Privacy-Route → `qwen2.5:7b` fehlt (E8 offen) | C13 | Vertrauliche Anfragen scheitern hart (HTTP 404) | `local.model = nexus-q35-9b-16k` (E8) + Test „VERTRAULICH" → `provider=local` |
| F12 | API-Key = Vollzugriff | C08 | Adapter-Kompromittierung = Instanz-Kompromittierung | Key nur in `%LOCALAPPDATA%\NEXUS\local\`, nie Drive; eigener Key je Adapter; Rotation im Runbook |
| F13 | Websuche Standard-an | C09 | Suchbegriffe verlassen Gerät | Vor Pilot Websuche + Scraping-Skill deaktivieren, `DISABLE_TELEMETRY=true` (T-A3) |
| F14 | CAD-Bridge `knowledge.temporal_check` festes Datum `2026-10-03` | Q2, Q3 | Zeitabhängige Aussagen falsch | Datum als Parameter; Test mit Bezugsdatum |
| F15 | 9 Reports, 0 Laufzeitevidenz; 6 × WRITTEN_UNVERIFIED, alle REGISTRATION_PENDING; ID03-/ID06-Dateinamen ohne Ledger-Nr. (AGBs §4) | Q1–Q6 | Prozessschuld wächst schneller als Evidenz | Report-Budget (§7.4), ein lebender Statusbericht je Themenordner (R3) |
| F16 | Format-Duplikate (Antwort → „als Tabelle" → Top-10 → Top-20) erzeugen keinen Informationsgewinn | Q6 | Artefakt-Sprawl, Retrieval-Rauschen im eigenen Korpus | Dedup-Regel: neue Datei nur bei neuem Claim oder Metrik-Delta |
| F17 | MCP-Gateway enthält `local_llm` + optional `web_search` | `mcp_gateway.py:110`, README | Agent in AnythingLLM könnte Websuche über Umweg nutzen | `suppressedTools` in AnythingLLM für `web_search`; nur Lese-Tools freigeben |
| F18 | AnythingLLM-Index als potenzielle zweite Wahrheit | Q4, Q6 | SSOT-Drift | Index = abgeleitet, Rebuild aus Hash-Manifest jederzeit; nie Rückschreiben nach Drive |

## 5 Roadmap (Phasen mit binären Gates)
| Phase | Ziel | Gate (alle PASS) | Owner | Status |
|---|---|---|---|---|
| **P0** Baseline-Hygiene | Device-Register, Claim-Register, Konfig-Fixes F4/F11 | Register-Dateien existieren; E8 entschieden | ID06 (Doku), ID01 (Entscheid) | OFFEN |
| **P1** Laptop-Modell | `DEV-LEGION-LT` GPU-fit | T-L1…T-L4 | ID01 am Gerät | NOT_RUN |
| **P2** Einzelplatz-RAG (JUL oder Laptop) | Quellenchat mit Fundstelle | T-A1, T-A3, T-A8 (hit@5 ≥ 8/10), T-A9, T-B1 | ID01 + ID06 (Harness) | NOT_RUN |
| **P3** Embedder-/Schwellen-Kalibrierung | Recall + Enthaltung | T-A7, T-B5 (Enthaltung ≥ 9/10 negativ, ≤ 1/10 falsch-negativ) | ID06 | NOT_RUN |
| **P4** NEXUS-Anschluss | MCP rein, API raus | T-A6, T-B2, T-B3; Control-Tower-Kachel | ID06/ID05 | NOT_RUN |
| **P5** Mehrgeräte | Docker-Hub + Android | T-A4, T-A5, Passwort aktiv, kein offener Port außer 3001 im LAN | ID01 | NOT_RUN |
| Gate je Phase | – | unabhängiger Review (ID03 oder ID07) + ID01-Freigabe | – | – |

**Neue Tests (Ergänzung zu T-A1…T-A9 aus Q6):**
| ID | Test | PASS wenn |
|---|---|---|
| T-L1 | `nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv` am Laptop | Name/VRAM/Treiber in Device-Register |
| T-L2 | `nexus-q35-9b-16k` anlegen, `ollama ps` | CONTEXT 16384, 100 % GPU |
| T-L3 | 5 × `--verbose`, `num_predict` fix | Median eval ≥ 15 tok/s; IQR dokumentiert |
| T-L4 | `Test-NexusHardware.ps1` am Laptop | JSON `hwbench_*` vorhanden, 0 FAIL |
| T-B1 | Chat aus AnythingLLM, danach `ollama ps` + `curl 127.0.0.1:11434/api/ps` | ctx 16384, `size_vram == size` |
| T-B2 | MCP-Handshake mit Bearer-Header | `tools/list` liefert nur Lese-Tools; ohne Header 401 |
| T-B3 | `docker run --rm curlimages/curl -s http://host.docker.internal:11434/api/version` bei `OLLAMA_HOST=127.0.0.1` | Version zurück → Topologie B ohne Ollama-Öffnung möglich; sonst E10 |
| T-B4 | 6 min Idle nach Chat, `ollama ps` | Modell geladen gemäß gewähltem Keep-Alive |
| T-B5 | 10 positive + 10 negative Fragen über NEXUS-Adapter mit Score-Gate | ≥ 8/10 korrekt mit Fundstelle, ≥ 9/10 Enthaltung |

## 6 Runbooks (minimal, deterministisch)
### 6.1 Legion-Laptop: Ollama + AnythingLLM Desktop (P1/P2)
```powershell
# 1 Hardware erfassen (T-L1)
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
# 2 Ollama-Env identisch zu JUL (C14), danach Ollama im Tray beenden + neu starten
setx OLLAMA_FLASH_ATTENTION 1; setx OLLAMA_KV_CACHE_TYPE q8_0; setx OLLAMA_NUM_PARALLEL 1
setx OLLAMA_MAX_LOADED_MODELS 2; setx OLLAMA_KEEP_ALIVE 30m; setx OLLAMA_HOST 127.0.0.1:11434; setx OLLAMA_CONTEXT_LENGTH 16384
# 3 16K-Variante anlegen (T-L2) – NICHT zuerst 'ollama run qwen3.5:9b' (F2)
ollama pull qwen3.5:9b
"FROM qwen3.5:9b`nPARAMETER num_ctx 16384" | Set-Content "$env:TEMP\Modelfile-q35-16k" -Encoding ascii
ollama create nexus-q35-9b-16k -f "$env:TEMP\Modelfile-q35-16k"
ollama run nexus-q35-9b-16k "Antworte nur: OK" --verbose --think=false
ollama ps
```
- AnythingLLM Desktop → LLM-Provider **Ollama**, `http://127.0.0.1:11434`, Modell `nexus-q35-9b-16k`, Kontextfenster **16384** (nie höher, C05), Keep-Alive explizit (F6).
- Agent-Skills: **Web Search + Web Scraping aus**, Telemetrie aus (F13).
- Workspace: Chat-Modus **Query**, topN **5**, Schwelle zunächst Default 0,25 (Kalibrierung P3).
- Dokument-Titel = `source_id|revision` (T-A9); Fundstelle als Text im Abschnitt.
- Kontrolle: nach erstem Chat `ollama ps` → CONTEXT 16384, PROCESSOR 100 % GPU (T-B1).

### 6.2 MCP-Gateway in AnythingLLM (P4, korrigiert F4/F17)
```json
{ "mcpServers": { "nexus-local": {
    "type": "streamable",
    "url": "http://127.0.0.1:8766/mcp",
    "headers": { "Authorization": "Bearer <Inhalt von %LOCALAPPDATA%\\NEXUS\\local\\token.txt>" },
    "anythingllm": { "suppressedTools": ["web_search", "local_llm"] } } } }
```
- Token nie nach Drive/WORK (AGBs §7). Feldnamen `headers`/`suppressedTools` gegen AnythingLLM-Version am Gerät prüfen (T-B2), Status bis dahin UNVERIFIED.

## 7 Self-Refinement-Strategie
### 7.1 Leitsatz (literaturgestützt)
- Intrinsische Selbstkorrektur ohne externes Signal verbessert Reasoning nicht zuverlässig, teils verschlechtert sie es (Huang et al. 2024; Survey Kamoi et al. 2024).
- Wirksam: Korrektur mit **Tool-/Umgebungs-Feedback** (CRITIC, Gou et al. 2024), verbales Lernen aus **Episoden mit Erfolgssignal** (Reflexion, Shinn et al. 2023), iteratives Feedback→Refine mit Abbruch (Self-Refine, Madaan et al. 2023).
- Für RAG: Retrieval-Qualität separat bewerten und bei schwacher Evidenz korrigieren/enthalten (Self-RAG, Asai et al. 2024; CRAG, Yan et al. 2026); Metriken Faithfulness/Context-Relevance (RAGAS, Es et al. 2023; ARES, Saad-Falcon et al. 2024).
- Kontextlänge ≠ Nutzen: Information in der Mitte langer Kontexte wird schlechter genutzt (Liu et al. 2024) → 16K + gutes Retrieval vor 32K/64K.
- **Konsequenz für NEXUS:** Jeder Refine-Schritt braucht einen deterministischen Verifier. Ohne Verifier → Ergebnis bleibt `PROPOSED`, keine weitere Iteration.

### 7.2 Regelkreis (pro Iteration)
```mermaid
flowchart LR
  P["PLAN: Hypothese + PASS-Kriterium"] --> R["RUN: Skript am Gerät"]
  R --> M["MEASURE: JSON-Evidenz + SHA-256"]
  M --> C["CRITIQUE: Verifier + unabh. Reviewer"]
  C -->|Delta >= Schwelle| F["REFINE: Konfig/Prompt/Chunking"]
  C -->|kein Delta 2x| S["STOP: Lesson + Entscheidung ID01"]
  F --> G["REGISTER: Claim-Register, Ledger, Readback"]
  G --> P
```

### 7.3 Ebenen, Verifier, Metriken
| Ebene | Gegenstand | Verifier (extrinsisch) | Metrik | Schwelle |
|---|---|---|---|---|
| L1 Hardware/Modell | Device-, Model-Register | `nvidia-smi`, `/api/ps`, hwbench | tok/s (Median, n ≥ 5), GPU-Anteil, VRAM-Reserve | ≥ 15 tok/s, 100 % GPU, Reserve ≥ 500 MiB |
| L2 Retrieval | Chunking, Embedder, topN | `vector-search` (ohne LLM) | hit@5, MRR | hit@5 ≥ 0,8 |
| L3 Antwort | Query-Mode + Adapter | Fundstellen-Abgleich gegen Hash-Manifest | Zitat-Präzision, Enthaltungsrate, Falsch-Enthaltung | ≥ 0,9 / ≥ 0,9 / ≤ 0,1 |
| L4 Integration | MCP, API, Docker | Handshake-Skript, Portscan | PASS/FAIL | 100 % PASS |
| L5 Prozess | Reports, Register | `report_ledger.py check`, Readback-Hash | Evidenzquote = Claims VERIFIED / Claims gesamt; Report-Schuld | Quote steigt je Woche; Schuld ≤ 3 |
| L6 Strategie | Scope/Goals | ID01-Review | erledigte MG / geplante MG | je Phase |

### 7.4 Prozessregeln (gegen F15/F16)
1. **Claim-first:** Jede Aussage als Zeile im Claim-Register (Schema 7.5) mit Status; Reports referenzieren Claim-IDs statt Fakten zu wiederholen.
2. **Report-Budget:** Neuer Report nur bei (a) neuem Claim-Status, (b) Metrik-Delta, (c) ID01-Entscheid. Umformatierungen (Tabelle, Top-N) → im Chat, kein Artefakt.
3. **Report-Schuld:** Anzahl Reports mit WRITTEN_UNVERIFIED/REGISTRATION_PENDING ≤ 3; darüber zuerst Readback + Registrierung.
4. **Ein lebender Statusbericht** je Themenordner (R3), Deltas append-only.
5. **Autor ≠ Reviewer:** Critique-Schritt durch anderen Agenten (ID03/ID07) mit identischen Eingaben (Hash-gepinnt).
6. **Stop-Regel:** 2 Iterationen ohne Metrik-Delta → Stop, Lesson schreiben, ID01-Entscheid.
7. **Lessons (Reflexion-Prinzip):** append-only `_LESSONS`-Zeile je Iteration: Hypothese, Ergebnis, Ursache, Regeländerung. Vorhandene Orchestrator-Lessons nutzen, kein Parallelregister.

### 7.5 Claim-Register-Schema (JSONL)
```json
{"claim_id":"C02","device":"DEV-JUL","statement":"nexus-q35-9b-16k 80.5 tok/s 100% GPU",
 "evidence":[{"uri":"local_stack/measurements/hwbench_20261125_014609.json","sha256":null}],
 "method":"Test-NexusHardware.ps1","n":1,"status":"VERIFIED","verified_by":"ID05",
 "reviewed_by":null,"valid_until":"Treiber-/Ollama-Major-Wechsel","superseded_by":null}
```
Status-Enum: `PROPOSED | DOC_BELEGT | CODE_BELEGT | NOT_RUN | VERIFIED | FAIL | SUPERSEDED`.

### 7.6 CoT-Workflow-Template (für jeden Agenten-Lauf)
1. **BOOTSTRAP:** `_AGBS`, `Folder.md`, letzter Statusbericht lesen → START_ACK (Rolle, Runtime, Modell-ID, Zugriffe getrennt).
2. **SCOPE-CHECK:** Auftrag ↔ MG1–MG5 ↔ Phase; außerhalb → melden, nicht ausweiten.
3. **PIN:** Quellen mit Commit/Drive-ID/Hash/Abrufzeit fixieren.
4. **CLAIMS:** Aussagen extrahieren, gegen Claim-Register diffen → nur neue/änderte Claims bearbeiten.
5. **VERIFY:** je Claim Primärquelle (Code Datei:Zeile, Messung, Hersteller-Doku); Drittquelle ≠ Beleg.
6. **DECIDE:** PASS/FAIL/NOT_RUN binär; Unbekanntes = `null`.
7. **OUTPUT:** TL;DR, Befunde, Entscheidungsbedarf ID01, Status je Claim.
8. **PERSIST:** Ledger-Nr. → Datei → Readback SHA-256 → Register → Statusbericht-Delta.
9. **REFLECT:** eine Lesson-Zeile; Stop-Regel prüfen.

### 7.7 Eval-Harness-Skizze (P2/P3, NOT_RUN)
```python
"""hit@k über AnythingLLM vector-search (ohne LLM). Gold: JSONL {q, expected_source_id}."""
from __future__ import annotations
import json, os, urllib.request
from pathlib import Path

BASE = os.environ.get("ALLM_BASE", "http://127.0.0.1:3001/api/v1")

def vector_search(slug: str, query: str, top_n: int, key: str) -> list[dict]:
    """POST /workspace/{slug}/vector-search -> results[] mit metadata + score."""
    body = json.dumps({"query": query, "topN": top_n}).encode()
    req = urllib.request.Request(f"{BASE}/workspace/{slug}/vector-search", data=body,
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("results", [])

def source_id(hit: dict) -> str:
    """title = 'source_id|revision' (T-A9) -> source_id."""
    title = str(hit.get("metadata", {}).get("title", ""))
    return title.split("|", 1)[0]

def hit_at_k(gold: Path, slug: str, key: str, k: int = 5) -> dict:
    rows = [json.loads(l) for l in gold.read_text(encoding="utf-8").splitlines() if l.strip()]
    hits, rr = 0, 0.0
    for row in rows:
        ids = [source_id(h) for h in vector_search(slug, row["q"], k, key)]
        if row["expected_source_id"] in ids:
            hits += 1
            rr += 1.0 / (ids.index(row["expected_source_id"]) + 1)
    n = len(rows)
    return {"n": n, "hit_at_k": hits / n if n else None, "mrr": rr / n if n else None, "k": k}
```
- Key aus `%LOCALAPPDATA%\NEXUS\local\`, nie im Code. Response-Feldnamen (`results`, `metadata.title`) gegen OpenAPI der installierten Version prüfen. Ausgabe-JSON + SHA-256 = Evidenz für L2.

## 8 Entscheidungen ID01 (konsolidiert, offen)
| ID | Frage | Empfehlung ID06 |
|---|---|---|
| E1 | Topologie: Desktop-Hub (A) oder Docker-Hub (B) | A am Laptop/JUL bis P3; B erst nach T-B3 |
| E2/E6 | Embedder | nach T-A7 (all-MiniLM vs. multilingual-e5-small vs. nomic) |
| E3 | Android-Sync im Heimnetz | ja, erst P5 |
| E4 | Telegram-Bot | nein (P205, Normtexte) |
| E5 | Laptop als zweiter lokaler Knoten | ja (P1) |
| E7 | Drive-Kopie `anything-llm-master` | behalten, Commit `b014470` im Register referenzieren |
| E8 | Privacy-Route `local.model` | `nexus-q35-9b-16k` |
| E9 | Cloud-Modell-IDs in `routing.json` aktualisieren | ja, gegen Anbieter-Doku |
| E10 (neu) | Falls T-B3 FAIL: Ollama an Docker-Gateway-IP binden statt 0.0.0.0 | ja, mit Firewall-Regel |
| E11 (neu) | Claim-Register + Report-Budget (§7.4) als Arbeitsregel | ja |
| E12 (neu) | Built-in-Engine (Lemonade) als zweite Variante messen | später, nach P2 |

## 9 Nächste 5 Schritte
1. ID01 am Legion-Laptop: Runbook §6.1 (T-L1–T-L4), Konsolenausgabe + `hwbench_*.json` in den Use-Case-Ordner.
2. ID06: Device-Register + Claim-Register (Schema 7.5) aus §3 anlegen; Ledger-Eintrag.
3. ID01: E8 entscheiden → ID06 ändert `routing.json` per PR, Test „VERTRAULICH".
4. ID06: Eval-Harness §7.7 mit Tests ins Repo (`integrations/anythingllm/`), Gold-Set 10 + 10 aus ezdxf-Quellenkarte.
5. ID03 oder ID07: unabhängiger Review dieses Dokuments (Autor ≠ Reviewer).

## 10 Quellen
- #1 Q1–Q6 Uploads/Drive wie §1; Use-Case-Ordner https://drive.google.com/drive/folders/1CgL31Hr_iclym9qFxGBpmV7cBqR2VfW4
- #2 Repo `julianzotter/nexus-platform` @ `d254412`: `local_stack/README.md`, `local_stack/MEASUREMENTS.md`, `local_stack/nexus_local/mcp_gateway.py:110,436`, `orchestrator/config/routing.json:33`, `governance/current/_AGBS.md`
- #3 WORK `Folder.md` https://drive.google.com/file/d/1nDjF78dq3l8PGpXsauzBz1bzHescDSwv/view
- #4 Madaan et al. (2023) Self-Refine. NeurIPS 36. doi:10.52202/075280-2019
- #5 Shinn et al. (2023) Reflexion. NeurIPS 36. doi:10.52202/075280-0377
- #6 Gou et al. (2024) CRITIC. ICLR. arXiv:2305.11738
- #7 Huang et al. (2024) Large Language Models Cannot Self-Correct Reasoning Yet. ICLR. arXiv:2310.01798
- #8 Kamoi et al. (2024) When Can LLMs Actually Correct Their Own Mistakes? TACL. doi:10.1162/tacl_a_00713
- #9 Asai et al. (2024) Self-RAG. ICLR. arXiv:2310.11511
- #10 Yan et al. (2026) Corrective Retrieval Augmented Generation. Findings IJCNLP-AACL. doi:10.18653/2026.findings-aacl.151 (Preprint arXiv:2401.15884)
- #11 Es et al. (2023) RAGAS. arXiv:2309.15217
- #12 Saad-Falcon et al. (2024) ARES. NAACL. doi:10.18653/v1/2024.naacl-long.20
- #13 Liu et al. (2024) Lost in the Middle. TACL. doi:10.1162/tacl_a_00638
- Literatur #4–#13: Metadaten via OpenAlex `resolve_references` 2026-12-07 (10/10 exact); Inhalte nicht volltextgeprüft, Aussagen in §7.1 entsprechen den Kernaussagen der Abstracts.

## 11 Abweichungen von den AGBs
- Ablage im Use-Case-Ordner statt WORK (Auftrag ID01 nennt `USECASES/OLLAMA_AnythingLLM`); Hinweisdatei in WORK nicht angelegt.
- Kein START-Eintrag im LLM-HISTORY-LOG; `file-registry.jsonl` nicht fortgeschrieben (REGISTRATION_PENDING).
- `_AGBS.md` aus Repo-Spiegel v007.3 gelesen, Drive-Kanon nicht in diesem Lauf.
- Die vom Auftrag genannte Zieldatei `26_12_07_Claude-AnythingLLM-mit-Ollama-einrichten.md` existiert bereits (Chatexport) und wurde nicht überschrieben (R1); Ergebnis daher unter ledgerkonformem Namen.
- Kein unabhängiger Review.

LOG: 2026-12-07 10:58 ID06, Ledger 0280, Ablage Use-Case-Ordner + Repo-Spiegel; Persistenzstatus siehe Ablagemeldung.
