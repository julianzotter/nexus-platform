---
name: 26_12_10_2330_ID06_STATUSREPORT_OIB-PARSER-UTF8-v0.2.1_0283
doc_type: STATUSREPORT
role_id: ID06
runtime: Claude (claude.ai cloud session, Linux, Python 3.13) + Claude desktop bridge (Linux VM, read-only)
model_id: claude-opus-5-5
timestamp: '2026-12-10T23:30+01:00'
timezone: Europe/Vienna
ticket_id: WO-OIB-UTF8-20261210
authority: ID01 P0-GO 2026-12-10 23:17
ledger_number: '0283'
status: REVIEW_REQUIRED
branch: id06/oib-table-utf8-20261210
pull_request: https://github.com/julianzotter/nexus-platform/pull/230 (draft)
commits: [7f851e1, dcaa1e9, 458d801]
base: 2f77ec351d196f1c5c4b182c730b00e958c2e382
tasks_done: Tabellenparser, UTF-8, Regressionstests, Skill v0.2.1 BETA + ZIPs, EC5-OCR vorbereitet
tasks_open: Recall/MRR auf echten PDFs (ID03), nativer Windows-Lauf, Gegenprüfung ID03, Freigabe ID01
---

# ID06 · OIB-Parser + UTF-8 · v0.2.1 BETA

**TL;DR:** Tabellenzeilen ersetzen keine Überschriften mehr, jeder Quellblock ist genau einmal nachweisbar, die Ausgabe ist unter cp1252 und bei Umleitung UTF-8, Exitcodes bleiben unverfälscht. 30 neue Regressionstests grün. Vier ZIPs (v0.2.0 + v0.2.1) mit SHA-256 in WORK. Kein Merge, keine Freigabe.

## 1 Befund → Korrektur

| # | Befund (Stand 2f77ec3) | Korrektur | Nachweis |
|---|---|---|---|
| B1 | `1 Decke A` in Tabelle wird Abschnitt `#1`, echte Überschrift fällt weg (ID03-Fall: 6 Blöcke → 4 Clauses, 2 Hashes fehlen) | Tabellenkontext: Zeilen gehören zu `#<sec>:tab(N)`; Ende bei Markdown-Überschrift, Nachfolger-Abschnitt, Anhang, `(n)`, Anmerkung, Formel, neuer Tabelle, Fließtext > 160 Zeichen | r01, r02 |
| B2 | mit 2.1/2.2 entstehen Schein-Abschnitte | Nachfolgerregel `is_successor` (2.2 → 2.2.1, 2.3, 3) | r02, r03 (13 Fälle) |
| B3 | doppelte Überschrift: frühere Clause wird verworfen (Blockverlust) | Blöcke werden übernommen, Anker der späteren | r06 |
| B4 | mehrseitige Tabelle ohne Seitenende | `anchor.page_end`, Fortsetzung + wiederholter Spaltenkopf in derselben Tabelle | r05 |
| B5 | keine Messung von Strukturverlust | `block_coverage` → Manifest `coverage` (`missing`, `duplicated`) | r01, r05, r07 |
| B6 | `query` mit γ unter cp1252: `UnicodeEncodeError`, **Exit 1** statt 0 (reproduziert) | stdout/stderr immer UTF-8, `--json-out` (UTF-8 ohne BOM) | r08, r09 |
| B7 | `source_check_validate.py`: Umlaut/γ → Absturz Exit 1 = nicht unterscheidbar von „Befund“ | UTF-8-Ausgabe | r13 (schlägt auf altem Stand fehl) |

## 2 Tests

| Lauf | Ergebnis |
|---|---|
| `tests/test_nexus_l1.py` (Bestand) | 20/20 |
| `tests/test_nexus_l1_regression.py` (neu) | 30/30 (r14 OCR läuft nur mit Tesseract) |
| `tests/test_build_skill_zip.py` (neu) | 2/2 |
| parallele Testdatei aus dem lokalen Worktree (5 Fälle t01–t05, fremder Autor) gegen ID06-Code | 25/25 |
| Gesamtsuite | 2 Fehler in `test_data_dashboard.py`, identisch auf 2f77ec3 (flacher Clone), nicht betroffen |
| Gate positiv/negativ als echter Subprozess unter cp1252 | PASS→0, G1/G2/G4→2, G5 BLOCK, Format→12, Governance→11, Qualität→13 |

Windows: simuliert mit `PYTHONIOENCODING=cp1252`, `PYTHONUTF8=0` und Unicode-Pfad `Prüfung_γ_Ordner`. Nativer Lauf offen → `powershell -ExecutionPolicy Bypass -File tools\windows\nexus_l1_utf8_check.ps1` (Datei UTF-8 mit BOM für PowerShell 5.1).

## 3 Skill-ZIPs (deterministisch, `tools/build_skill_zip.py`)

| ZIP | SHA-256 | Inhalt |
|---|---|---|
| nexus-rag-gate_v0.2.0.zip | `182855df46b7340fbc1a543af5493a7926f1eaafbd1099968af412ca317ac52c` | Stand 2f77ec3, 20 Tests grün entpackt |
| nexus-source-check_v0.2.0.zip | `d242c74050e3c06bc0b5742a65b7492584a11575fef4d7fdc927b7edbca01357` | Stand 2f77ec3, 4 Tests grün entpackt |
| nexus-rag-gate_v0.2.1.zip | `033f1fb5e0c343594fa77ca301fb311dfa5513afce0d31f4167a992af754b8dc` | dcaa1e9, 48 Tests grün entpackt |
| nexus-source-check_v0.2.1.zip | `d1ba98bb980fed24b23f3b1ec9ce3215facb3e66e469a6c607de18c0231f3c67` | dcaa1e9, 52 Tests grün entpackt |

- Jede ZIP enthält `MANIFEST.sha256` (sha256sum-Format); `sha256sum -c` OK für alle vier.
- SKILL.md v0.2.0 bytegleich mit den von ID03 geprüften GitHub-Originalen (`75c2810b…`, `cf7a4b74…`).
- v0.2.1 liegt in `artifacts/skill-releases/<skill>/0.2.1/SKILL.md`; `skills/*/SKILL.md` v0.2.0 unverändert.
- Gekürzte Claude-Konto-Karten nicht angefasst.
- Reproduktion: Kommandos im Dateimanifest in WORK.

## 4 EC5-OCR (vorbereitet, 0.2.2.dev0, nicht im ZIP)
`ingest <pdf> --ocr`: pdftoppm 300 dpi + Tesseract `deu+eng`. Die Engine-Version geht in den root_hash ein; fehlt die Engine → Exit 13 mit Hinweis. Ein synthetisches PDF wurde per OCR erkannt (`#6.1.2(1)`). Nächster Schritt: auf dem Windows-Rechner Tesseract + `deu` prüfen, dann EN 1995-1-1 lokal ingestieren und ein Gold-Set anlegen.

## 5 Offen / Risiken
- Recall@5/MRR vor/nach auf echten EC2/OIB-PDFs nicht gemessen (PDFs hier nicht zugänglich; laut WO Aufgabe ID03). Erwartung: Clause-IDs von Tabellen-Pseudo-Sections fallen weg → Gold-Fragen auf Tabellenzeilen prüfen.
- Grenze: Vorwärtssprung ohne Markdown (3.1 → 6) direkt nach einer Tabelle wird als Tabellenzeile gelesen. Der parallele lokale Entwurf erlaubt Vorwärtssprünge über eine Zeilennummer-Regel → Zusammenführung durch ID03 entscheiden.
- Im lokalen Worktree `nexus-platform-oib-parser` liegen ungesicherte Änderungen eines anderen Bearbeiters (`structured.py`, `audit.py`, `test_nexus_l1.py`, 22:13–22:17). ID06 hat nur gelesen, nichts überschrieben.
- Ledger 0283 auf dem PR-Branch vergeben; die Nummernkonflikte 0280–0282 mit #221/#223 (ID03-Hinweis) sind noch nicht aufgelöst.

## 6 Nächster Schritt
ID03: Gegenprüfung (ZIP-Hashes, Tests, Diff gegen eigenen Branch) + Recall/MRR-Lauf · ID01: Entscheidung über Merge von #230.

ID06 over and out
