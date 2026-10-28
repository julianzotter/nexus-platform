---
name: WO-01-DIFFBERICHT
version: 0.1.0
status: ENTWURF (nur lesend erstellt, nicht gegengeprüft durch Mensch/ID01)
erstellt: 2026-10-28
quellen:
  - nexus_hub (Workspace, dieses Projekt)
  - C:\Users\julia\nexus-platform (lokal, git main = 78ce229, kein git fetch ausgeführt)
  - G:\Meine Ablage\_developement\LLM-LOCAL-SSOT\WORK (Drive, 1765 Dateien, 37 Ordner)
---

# WO-01 Diff-Bericht: nexus_hub ↔ nexus-platform ↔ Drive-WORK

> Methode: nur Auflistungen, `git status/log/branch` und das Lesen der Kopfzeilen einzelner Dateien. Es wurde nichts geändert, kein `git fetch`, keine Dateien außerhalb von `nexus_hub/` geschrieben. Aussagen ohne Beleg sind als *Annahme* markiert.

## 1. Kurzfazit
1. **Es gibt bereits ein größeres NEXUS-System.** `nexus_hub` ist ein kleiner, eigenständiger Prototyp daneben und kein Ersatz.
2. **Mehrere "Fehlt noch"-Punkte meiner Status-Matrix sind in den anderen Quellen schon vorhanden:** LLM-Routing, Live-Voice (TypeScript), Skills-Verzeichnis, Evaluierungsbogen, Vektorindex.
3. **Das Drive-Dokument `26_10_16_FEEDBACK+PLAN_CONTROL-PANEL_LIVE-VOICE-STUDIO.md` enthält dieselben P1–P7-Punkte** wie dieser Chat (Autor-Kürzel `CLA`, Status CANDIDATE, wartet auf Human Gate ID01). Es gibt also bereits einen parallelen Strang mit gleichem Inhalt.
4. **Governance-Regeln gelten vorrangig** (siehe 5). Sie begrenzen, was ich schreiben darf.

## 2. Bestandsaufnahme

| Quelle | Umfang | Inhalt (belegt) |
|---|---|---|
| `nexus_hub` | ca. 40 Dateien | Gradio 7 Tabs, SQLite/FTS5, Skill-Gate, Stack-Check, Golden-Fall Seilstatik, MCP-lite (FastAPI), React/TS-Mockup, 15 Evals (grün) |
| `nexus-platform` (lokal) | 60 Dateien, 29 Commits, Remote `github.com/julianzotter/nexus-platform` | `orchestrator/` (Multi-LLM-Routing, Fallback, Privacy-Gate, Model Council, OCR, Lessons-Layer, Audit, Workflow-Registry mit 17 Workflows, `pyproject.toml`, Befehl `nexus`), `tests/`, `tools/`, `registry/`, `reports/…parsing-pipeline` (inkl. TF-IDF-Vektorindex 8 MB), `evaluation/` (Bogen v1.0 + Auswertungsskript), `prototypes/vibe-coder-v2.3`, `docs/concepts/2026-10-13` |
| Drive WORK | 1765 Dateien (773 .md, 259 .jsonl, 211 .json, 86 .zip, 60 .pdf, 28 .py), älteste 26.05.2026, neueste 28.10.2026 | Governance (`_AGBS.md`, Frontmatter, Ledger), ID-Rollen (ID01–ID05), Run-/Rollout-Logs, `_COMMS` (190), `REPORTS` (87), Live-Voice-Statusberichte, Skill-Dateien (`nexus-chief-orchestrator_SKILL.md`, `google-drive_SKILL.md`), MCP-Dokumente, SILO-BESTFIT-WP1 |

Weitere Beobachtung (Drive): Live-Voice-Workbench v2.0.0 laut Statusdatei `26_10_14_STATUS_IOD.01…`: TypeScript, 33 TS/TSX-Dateien, rund 3 992 LOC, 9 Skills, 4 Agents, 45 Tests bestanden, 3 übersprungen (Live-Modus), Gemini-Live über WebSocket. **Fundort des Codes nicht geprüft.**

## 3. Abgleich je Thema

| Thema | nexus_hub | nexus-platform | Drive-WORK | Bewertung |
|---|---|---|---|---|
| LLM-Routing mit Tool-Calling | nur Env-Slot | Routing nach Aufgabentyp, Fallbacks, Privacy-Gate, Council (Tool-Calling nicht belegt) | Orchestrator-Skill | **Vorhanden, nicht neu bauen.** nexus_hub sollte `nexus_orch` nutzen |
| Live-Voice / Duplex | Browser-STT/TTS (ungetestet) | nicht belegt | TS-Workbench v2.0.0 mit Gemini Live | **Vorhanden außerhalb.** Gemini-Live-Entscheidung ist faktisch gefallen |
| Skills-Hub | 3 Skills + Human-Gate | Workflow-Registry (17) | Skill-Dateien, Skill-Inventar (PR23), Capability-Gate-Workorder | **Überschneidung.** Formate prüfen, bevor ein zweites Register entsteht |
| RAG / Vektor | FTS5 | TF-IDF-Vektorindex v1.0 | Chroma/Qdrant-Konzepte | **Unterschiedliche Technik.** FTS5-vs-Vektor-Vergleich (WO-09) sinnvoll |
| Evaluation | 15 Evals | Evaluierungsbogen (4 Kriterien, Noten 1–5), `tests/` | Evidenz-Dateien | **Zusammenführen** statt parallel führen |
| Semantic Layer / Evidenz | objects/relations/evidence_join (1 Fall) | Registry | 10-Layer-Modell mit EVIDENCE_JOIN, Status-Stufen | **nexus_hub ist Teilmenge** des Drive-Konzepts |
| Delta-Refine-Loop | nur Plan | Lessons-Layer (Status PROPOSED), Audit | Run-/Rollout-Logs, CPLM-Audit, Circular-Runs | **Weit fortgeschritten im Drive.** WO-04 prüfen und anbinden |
| SILOFEM / BestFit-FE | nichts | nichts | `26_10_28_0153_ID02_SILO-BESTFIT-WP1_0129.md` (Status NEW_REVIEW_CANDIDATE, P0) | **Quelle vorhanden.** Resilience-Algorithmus nicht erfinden, sondern WP1 abwarten |
| GitHub-Anbindung | kein Git | Remote origin, PR-Strang | PR-Konfliktautomation, Lieferbelege | siehe 4 |

## 4. Befunde nexus-platform (Git, lesend)
- Lokal `main` = `origin/main` (Stand letzter Abruf, **kein fetch**). Letzter Commit `78ce229`.
- Das WP1-Dokument nennt als GitHub-Basis `a739797c…`. Das stimmt nicht mit lokal `78ce229` überein. *Annahme:* Remote oder ein anderer Klon ist weiter. **Vor jeder Arbeit `git fetch` (mit Ihrer Freigabe) prüfen.**
- Ungetracktes Verzeichnis `orchestrator/UsersjuliaAppDataLocalTempnexus_pytest/`: Windows-Temp-Pfad ohne Trennzeichen wurde als Ordnername genutzt. Ursache vermutlich pytest-`basetemp` aus einer Umgebungsvariable. Sollte in `.gitignore` oder die Testkonfiguration korrigiert werden.
- `registry/file-registry.jsonl` ist 0 Byte groß, obwohl `tests/test_inventory_completeness.py` und `tools/validate_registry.py` existieren. *Annahme:* Registry nicht befüllt oder nur lokal geleert. Prüfen.
- `__pycache__` und `.pytest_cache` liegen im Arbeitsverzeichnis, ihr Ausschluss ist nicht verifiziert.
- Remote-Branches u. a.: `codex/voice-normen-concept-review`, `feat/multi-llm-orchestrator`, `config/local-qwen25-7b`, `copilot/…`. Der Offen-/Merge-Status der Pull Requests wurde **nicht** geprüft.

## 5. Governance-Konflikte mit meinem bisherigen Vorgehen
Laut WP1 (Zitat aus den Steuerquellen):
- **Dateiname:** `YY_MM_DD_HHMM_ID##_THEMA_###.md` (AGB v003, Vorrang). `nexus_hub`-Dateien folgen dem nicht.
- **Ledger:** Artefakt-IDs werden in `00_ID_LEDGER.csv` geführt. Dieser Bericht hat keine ID und ist daher nur ein **Entwurf**.
- **Drive-Policy:** "anyone:writer / Runtime-Identität BLOCKED". Ich habe deshalb nichts ins Drive geschrieben.
- **GitHub:** nur Review-Snapshots über Branch plus Draft-PR, kein direkter Merge. Hintergrundtasks für Pull-Requests dürfen nur lesen.
- **Begriffstrennung:** `BESTFIT-AI` (Routing) und `BestFit-FE` (FE-Methode) nicht vermischen. Mein Begriff "Resilience-Algorithmus" muss dazu eingeordnet werden.

## 6. Empfohlene Änderungen am Arbeitsplan (zur Freigabe)
| WO | Änderung |
|---|---|
| WO-05 (LLM-Routing) | **Streichen als Neubau.** Stattdessen Adapter `nexus_hub` → `nexus_orch` (Tool-Calling prüfen) |
| WO-08 (Voice) | Auf bestehende TS-Workbench aufsetzen: Fundort klären, MCP-Tools von `nexus_hub` anbinden |
| WO-04 (Delta-Refine) | Zuerst vorhandene Run-/Audit-Logs und `lessons.jsonl` lesen, dann Mindestschnitt definieren |
| WO-10 (Resilience) | **Zurückstellen** bis SILO-BESTFIT-WP1 geprüft ist |
| WO-07 (Hintergrundtasks) | Nur lesend (`gh pr list`, Statusprüfung). Voraussetzung: `gh` installiert und authentifiziert, nicht geprüft |
| Neu WO-13 | Dateinamen und Frontmatter von `nexus_hub` an AGB v003 anpassen |
| Neu WO-14 | `nexus_hub` entweder in `nexus-platform` als Review-Branch/Draft-PR einbringen oder bewusst getrennt lassen |

## 7. Offene Prüfpunkte (nicht erledigt)
1. `git fetch` und Stand der Pull Requests von `julianzotter/nexus-platform`.
2. Fundort und Lauffähigkeit der TS-Workbench.
3. Inhalt der Dokumente `_AGBS.md`, `_FRONTMATTER.md`, `_INDEX.MASTER.txt` (nur Namen gesehen).
4. Ob `nexus_orch` Tool-Calling kann (`core.py`, `providers.py` nicht gelesen).
5. Ledger-Eintrag für diesen Bericht (Human Gate ID01).
