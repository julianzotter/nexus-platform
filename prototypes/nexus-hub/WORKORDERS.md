# WORKORDERS (Entwurf, nichts davon ist schon ausgeführt)

Status: ☐ offen · ◐ begonnen · ☑ fertig. Gates: G1 nach WO-04, G2 nach WO-08.

| ID | Auftrag | Ziel-Ort | Status | Abnahme |
|---|---|---|---|---|
| WO-01 | Ist-Stand abgleichen: nexus_hub vs. `C:\Users\julia\nexus-platform` vs. Drive-`WORK` (nur lesen, Diff-Bericht) | Bericht in `nexus_hub/reports/` | ☐ | Bericht, keine Änderungen an Fremdordnern |
| WO-02 | Eigene .md-Daten in `knowledge_base/{fast,medium,slow}` einordnen | nexus_hub | ☐ | `index` ohne Fehler |
| WO-03 | Eval-Set auf 30 Fälle erweitern (Suche, Routing, Gate) | evals/ | ☐ | alle grün |
| WO-04 | Delta-Refine-Loop v0: Run N vs. N-1 vs. N-2 als JSONL speichern, Metriken vergleichen | core/ | ☐ | Regressionen werden gemeldet |
| WO-05 | LLM-Routing mit Tool-Calling (Pydantic-Schemas, Env-Slot-Modell) | agents/ | ☐ | Routing-Evals ≥ Keyword-Routing |
| WO-06 | Peer-Review/QA-Check: prüft Änderungen gegen `prompts/orchestrator.md` und Manifest | agents/ | ☐ | Check schlägt bei Regelverstoß an |
| WO-07 | Hintergrund-Tasks: Daten-Refresh, Fehler-/Pending-/PR-Meldung (GitHub CLI `gh`, nur lesend) | scripts/ | ☐ | Testlauf mit Meldung |
| WO-08 | Voice: Browser-Durchlauf verifizieren, dann Duplex-Client (Gemini Live) hinter Provider-Schnittstelle | agents/ + frontend/ | ☐ | Round-Trip-Test |
| WO-09 | RAG-Vergleich FTS5 vs. Embeddings (Chroma) mit Evals | core/ | ☐ | Recall@k-Tabelle |
| WO-10 | Resilience-Score (optionale Refine-Strategie, siehe unten) | core/ | ☐ | Formel von Ihnen freigegeben |
| WO-11 | Frontend: Admin-/Control-/Studio-Layout wählbar | frontend/ | ☐ | Layout-Auswahl im Browser |
| WO-12 | Tauri-Wrapper | später | ☐ | nach G2 |

## Delta-Refine-Loop (Skizze)
Pro Lauf: Metriken (Eval-Quote, Recall@k, Latenz, Gate-Verstöße) speichern. Vergleich N gegen N-1 und N-2. Bei Verschlechterung: Änderung zurückstellen, Review auslösen. Der Abgleich gegen den Systemprompt ist ein eigener Check (WO-06). Grundlegende Richtlinien ändert nur der Mensch.

## SILOFEM+++ / NEXUS-Resilience-Algorithmus
Offen: Die Formulierung (Best-Fit-Formel) ist mir nicht bekannt. Ich erfinde sie nicht. Ich brauche von Ihnen die Zielgrößen. Als Platzhalter dient ein gewichteter Score über Metrikabweichungen, den Sie durch die SILOFEM-Best-Fit-Idee ersetzen können.
