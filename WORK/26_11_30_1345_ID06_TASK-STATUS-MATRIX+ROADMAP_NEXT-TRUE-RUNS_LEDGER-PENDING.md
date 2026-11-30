---
name: 26_11_30_1345_ID06_TASK-STATUS-MATRIX+ROADMAP_NEXT-TRUE-RUNS_LEDGER-PENDING
description: Task-, Implementierungs- und Abschlussmatrix (Baseline-Eval, Reporting, GitHub, FAQ, Ledger) mit Ampel und priorisierter Roadmap der nächsten echten Läufe
version: v1.0
status: SNAPSHOT
role_id: ID06
created_at_measured: "2026-11-30T13:45+01:00"
bewertungsbasis: "Ampel nach ID03 §5 (G38); Zahlen nur aus Zählung: _GAP.md jüngster Eintrag je GAP-ID per Skript"
quellen: [_GAP.md sha256 1b117235…, GH REST 2026-11-30, 26_11_30_1343_ID06_STATUS_WIEDERAUFNAHME…]
---
## 1 Task-Matrix
| # | Task | Owner | Status | Ampel | Beleg | Blocker |
|---|---|---|---|---|---|---|
| T01 | Baseline-Selbsttest ID06 (T1–T4) | ID06 | DONE | 🟢 | 49774f0, gdrive:12HB6noY… | – |
| T02 | Baseline-Selbsttest ID02/04/05/07/08 | je ID | OPEN | 🔴 | keine ACK/Tests | v3.1-Verteilung |
| T03 | Baseline-Selbsttest ID03 | ID03 | PARTIAL | 🟠 | T1a/T2/T3a PASS, T3b BLOCKED | Mount |
| T04 | Prüfvorlage v3.1 | ID03→ID01 | PROPOSED | 🟠 | ID03-Review | Freigabe |
| T05 | Basic Instructions Kern + ID-Profile | ID06→ID01 | PROPOSED | 🟠 | 26_11_23_2039_ID06_PROPOSAL… | Freigabe |
| T06 | FAQ konsolidiert | ID01 | PARTIAL | 🟠 | 7 Fassungen | FAQ-SSOT-Entscheid |
| T07 | _GAP.md Register | alle | AKTIV | 🟠 | 54 IDs: 12 CLOSED, 36 OPEN, 4 BLOCKED, 2 IN_PROGRESS | – |
| T08 | Drive-Ledger-Merge 0212–0257 | ID06 | DONE | 🟢 | sha256 0bdceff0…, ID03-Review PASS | – |
| T09 | Nummernregister vereinheitlichen | ID01 | OPEN | 🔴 | 44 Kollisionen (Kollisionsmap) | G53 |
| T10 | Registrierung ID06-Artefakte 23.11. | ID06 | BLOCKED | 🔴 | – | G53, PR #180 |
| T11 | OAuth / Drive↔GitHub-Workflows | ID01 | DONE | 🟢 | Läufe 11:01Z, 12:10Z | – |
| T12 | GitHub-Sync ID06-Branch | ID06 | DONE | 🟢 | 14bcbf9 | – |
| T13 | PR/Merge ID06-Branch | ID01 | OPEN | 🟠 | kein PR | G30 |
| T14 | Chat-Protokoll 23.11. | ID06 | DONE | 🟢 | 26_11_23_2042_ID06_PROTOKOLL… | – |
| T15 | Steuerdateien _CAPABILITIES, _FUNKPROTOKOLL, _FRONTMATTER v007 | ID01 | OPEN | 🔴 | nicht angelegt/Entwurf | Freigabe |
| T16 | T5 EC5-Referenzfall + Review | ID01/ID07 | OPEN | 🔴 | 2 Rechenfälle | Normausgabe |
| T17 | WORK-Duplikate/Cleanup (Move-only, _ALT) | ID01→ID06 | OPEN | 🟠 | G21, G27 | Freigabe |

## 2 Roadmap nächste echte Läufe
| Lauf | Wer | Inhalt | Eingang | Abnahme (binär) |
|---|---|---|---|---|
| R1 | ID01 | Entscheid G53 (Empfehlung: GitHub report-ledger kanonisch) + Merge PR #180 | Kollisionsmap | Entscheid in WORK dokumentiert |
| R2 | ID06 | Drive-00_ID_LEDGER.csv → HISTORICAL, nach _ALT verschieben; Mapping-Datei; 23.11.-Artefakte via report_ledger.py allocate registrieren, Move-only umbenennen; Draft-PR ID06-Branch | R1 | report_ledger.py check grün; Readback Hash |
| R3 | ID01 | Sammelfreigabe: BI-Kern (T05), v3.1 (T04), Steuerdateien (T15), FAQ-SSOT (T06) | T04, T05 | Freigabevermerk |
| R4 | ID06 | Umsetzung R3: Baseline-Nachtrag-Datei, _FRONTMATTER v007 final, _FUNKPROTOKOLL.md, _CAPABILITIES-Ablage; alte Versionen nach _ALT | R3 | Readback + _GAP-Einträge geschlossen |
| R5 | ID02 | v3.1 an ID02/04/05/07/08 mit ACK-Pflicht | R3 | ACK-Dateien in WORK |
| R6 | ID07 | Review T5-Skript + Ledger-Merge | R3 | ID07-Befund archiviert |
| R7 | ID06 | WORK-Cleanup Duplikate nach _ALT (G21, G27) | R3 | Move-Log, keine Löschung |
