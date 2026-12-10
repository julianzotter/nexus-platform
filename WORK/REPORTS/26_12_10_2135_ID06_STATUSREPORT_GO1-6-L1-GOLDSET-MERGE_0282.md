---
report_id: 0282
role_id: ID06
thema: GO1-6-L1-GOLDSET-MERGE
created_vienna: 2026-12-10 21:35
trigger: ID01 GO 1-6 (2026-12-10 21:27)
status: DONE_WITH_PENDING
---
# Statusreport 0282 – GO 1–6: Dashboard, L1-Härtung, Gold-Set, Skills, Merge, Registry

## TL;DR
- Dashboard-Fakten E1–E5 eingearbeitet: V3-HTML in Drive, SHA-Readback identisch (FILE_VERIFIED).
- Pipeline an echten Normen gehärtet; Gold-Set + Evaluator: EN 1992-1-1 Recall@5 0,955 / MRR 0,845; OIB-RL 2:2023 1,000 / 0,977.
- Skills nexus-rag-gate und nexus-source-check v0.2.0 evaluiert und verfeinert; Validator fand 1 Regelverstoß (korrigiert).
- PR #227 nach main (ID01-GO „ohne weiter fragen“); Merge nach grünem CI.
- file-registry: 5 Einträge als Append-Kandidaten (REGISTRATION_PENDING), da Connector Registry-Datei nicht überschreiben kann.

## 1 Dashboard (GO-Punkt 1)
| Artefakt | Wert |
|---|---|
| Datei | AI-AEC-STRUCTURAL-ENGINEERING-KNOWLEDGE-SYSTEM_V3.html (Drive, Ordner AI-ENGINEERING-MATERIAL-KNOWLEDGE) |
| SHA-256 | 90cf888aa54174ec38d57cdb5b22e0c0f9eef02e3947a516d1b27d217c317f2b |
| Prüfung | `node --check` JS OK; Drive-Readback-SHA identisch |
| Änderungen | Emissionen → VER (Chatham House 2018; ESSD 17:2231, 2025); Abfall → VER (Eurostat 2024: 38,2 % von 2 196 Mt); Aspdin-Patent präzisiert; Aspdin-Relevanz bleibt CHK; Hetzer-Daten 21./22.06.1906 |
| Offen | Demo-Zähler „VER 5 · CHK 4“ im HTML unverändert |

Hinweis: Statusreport 0281 meldete den Direkt-Edit als BLOCKED; gelöst über V2-HTML in Drive → V3.

## 2 Pipeline an echten Normen (GO-Punkt 4)
| Norm | Klassifikation | Ergebnis |
|---|---|---|
| EN 1992-1-1 (DE) | restricted | 1 857 Clauses, 746 Kopf-/Fuß-/Wasserzeichenzeilen entfernt, 0 Duplikate |
| OIB-RL 2:2023 | public | 290 Clauses, 0 Duplikate; Tabellenzeilen teils Pseudo-Sections (bekannt) |
| EN 1995-1-1 | restricted | Exit 13 QualityError: 135/142 Seiten font-kodiert → OCR nötig |

Härtungen: Wiederholzeilen-Filter, Glyph-Platzhalter, TOC-Erkennung, Formelzeilen als eigener Block, Plausibilitätsfilter Abschnittsnummern, OIB-Nummernabsätze, Qualitäts-Exitcode 13. Normtext und Lizenznehmer-Zeile nicht im Repo.

## 3 Gold-Set + Evaluator (GO-Punkt 5)
- `tests/gold/nexus_l1/EN1992-1-1.jsonl`, `OIB-RL2-2023.jsonl`: je 22 Fragen, nur Frage + erwartete Section-ID.
- `tools/nexus_l1/evaluate.py`: Recall@k, MRR, `--min-recall`.
- Miss: EN1992-1-1-Q19 (Imperfektionen §5.2).
- Bias: Fragen von ID06 nach Sichtung der Section-Liste → optimistisch. Unabhängiges Gold-Set offen.

## 4 Skills (GO-Punkt 6)
| Skill | Version | Änderung |
|---|---|---|
| nexus-rag-gate | 0.2.0 BETA | Evaluationspflicht, Baseline, Exitcodes |
| nexus-source-check | 0.2.0 BETA | Validator `tools/source_check_validate.py`; M1824-RELEVANZ KORR → CHK (nur P4) |
Skill-Karten in claude.ai: knowledge-ingestion gespeichert; nexus-source-check und nexus-rag-gate liegen als SKILL.md im Repo (Karte nicht erneut angeboten).

## 5 Merge (GO-Punkt 2)
- PR #227 `id06/nexus-l1-source-check` → main. CI-Lauf 1: naming_gate-Verstoß (Datendatei mit Datumspräfix) → umbenannt `knowledge/source-checks/dashboard-milestones.jsonl`.
- Lokal: `pytest tests` 610 passed, 2 failed (vorbestehend, test_data_dashboard, flacher Klon); CI: 611 passed.
- Kein Produktions-Release: AGENTS.md §8 Drei-Perspektiven-Review nicht durchgeführt.

## 6 Registry (GO-Punkt 3)
Append-Kandidaten (Datei `…_0282_REGISTRY-APPEND.jsonl` in WORK), Status REGISTRATION_PENDING:
| Name | Drive-ID | SHA-256 (Anfang) |
|---|---|---|
| …_0280.md | 1o2LlD4YRvmITKSRUhLI38ekxFmJ90_KS | 66c1bd3d |
| …_0280.zip | 1HvvdXkclPRpzN5CBP24cbWf45izitd9m | 73feaaba |
| …_0281.md | 1E7omN2LFunmhh68p1mtIpUwZucg5XCya | 51ad5436 |
| Dashboard V3 html | 10zWHzGmZ1y4w9_qnhUh-hkF_O30PGIVU | 90cf888a |
| dieser Bericht 0282 | nach Upload | nach Readback |
Grund: Drive-Connector kann file-registry.jsonl nicht überschreiben. Anwendung lokal per Run-Kit (idempotent nach artifact_id + content_sha256).

## Offen
1. Registry-Append lokal ausführen (ID01).
2. EN 1995-1-1 OCR-Lauf.
3. OIB-Tabellenzeilen-Parser.
4. Unabhängiges Gold-Set; §8-Review vor Release.
