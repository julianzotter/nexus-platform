# nexus_l1 · L1-Ingestion + RAG-Gate (v0.2.1 BETA)

Deterministische CoT-Ingestion für Norm-PDFs/MD: **Preparse → Structured → Semantic → Index → Gate**. Stdlib, `pypdf` optional. Kein Netz, kein LLM.

```bash
python -m tools.nexus_l1.cli ingest norm.pdf --doc-id EN1995-1-1 --classification internal --informative-annex B
python -m tools.nexus_l1.cli query  data/packages/pkg-<hash> "Bemessungswert Biegefestigkeit kmod"
python -m tools.nexus_l1.cli check  data/packages/pkg-<hash> "γM = 1,25 für BSH" --cite "EN1995-1-1#2.4.1(1)"
```
Exit: 0 ok/PASS · 2 BLOCK, REVIEW_REQUIRED oder Paketintegrität · 11 Governance · 12 Format. Tests: `pytest tests/test_nexus_l1.py`.
Skills: `skills/knowledge-ingestion` (v0.2.0), `skills/nexus-rag-gate`. Lizenzierte Norm-Volltexte nie committen (`data/` ist gitignored).

## Evaluation (v0.2)
`python -m tools.nexus_l1.evaluate <pkg> tests/gold/nexus_l1/<DOC>.jsonl --min-recall 0.9`
Baseline 2026-12-10 (`tests/gold/nexus_l1/baseline_26_12_10.json`): EN1992-1-1 Recall@5 0.955 / MRR 0.845; OIB-RL2-2023 1.000 / 0.977.
Norm PDFs are not in the repo (licence); gold files hold questions + section IDs only.
Exit 13 = quality gate (>50 % font-encoded pages, OCR required).

## v0.2.1 BETA (2026-12-10, WO-OIB-UTF8-20261210)
- Tabellenkontext: nach `Tabelle N`/`Table N` werden nummerierte Zeilen (`1 Decke A`) der Tabelle zugeordnet,
  nie als Abschnitt. Tabelle endet bei Markdown-Überschrift, Nachfolger-Abschnitt (`is_successor`: 2.2 → 2.2.1 | 2.3 | 3),
  Anhang, `(n)`, Anmerkung, Formel, neuer Tabelle oder Fließtext > 160 Zeichen. Mehrseitig: `anchor.page_end`.
- Provenienz-Invariante `block_coverage`: jeder Nicht-TOC-Quellblock genau einmal (Manifest `coverage`).
  Doppelte Überschrift: Blöcke werden übernommen, nicht verworfen.
- UTF-8: stdout/stderr immer UTF-8 (cp1252-Konsole, Umleitung, Pipe); `--json-out <datei>` schreibt UTF-8 ohne BOM.
  Exitcodes bleiben unverfälscht (vorher: `UnicodeEncodeError` → Exit 1).
- Windows-Prüfung: `tools\windows\nexus_l1_utf8_check.ps1`. Tests: `tests/test_nexus_l1_regression.py`.
- Grenze: Vorwärtssprünge ohne Markdown (`3.1` → `6`) beenden eine offene Tabelle nicht; Recall/MRR auf echten PDFs offen.

## EC5-OCR (vorbereitet, 0.2.2.dev0 – nicht Teil des v0.2.1-ZIP)
- `ingest <pdf> --ocr`: Poppler `pdftoppm` (300 dpi, grau) + Tesseract `deu+eng`, `--psm 4`; danach normale Bereinigung.
- Engine-Versionen, Sprache, dpi stehen in `config.ocr` → Teil des root_hash (reproduzierbar je Engine-Stand).
- Fehlt Tesseract/Poppler → Exit 13 mit Installationshinweis. OCR-Text bleibt lokal (`data/`, gitignored).
- Nächste Schritte: (1) Tesseract + `deu` auf dem Windows-Rechner prüfen, (2) EN 1995-1-1 lokal mit `--ocr` ingestieren,
  (3) Gold-Set EN1995-1-1 (nur Fragen + Section-IDs) anlegen, (4) Recall@5/MRR + `coverage` berichten, (5) erst dann Freigabe-Antrag.

## Gate-Härtung (2026-12-23, RM26/TR-004) – KANDIDAT, Review offen
- **Paketintegrität:** `Package()` vergleicht Datei-Hashes, Root-Hash, Ordnername, Zähler, eindeutige Clause-IDs und Index-Bezüge.
  Abweichung → `PackageIntegrityError` mit Code `G0_*`, CLI Exit 2. `ingest` verwendet einen vorhandenen Ordner nur, wenn er unverändert ist.
  Vertrauensanker von außen: `--root <root_hash>` bzw. `Package(dir, expected_root=...)`. Ohne ihn ist nur Unversehrtheit belegt, nicht Herkunft.
- **Aussagebindung (`claimcheck.py`):** G7 Einheit, G8 Zahl gehört zu anderer Größe, G9 Vergleich/Verneinung, G10 muss/soll/darf,
  G11 fremdes Formelzeichen → BLOCK. R1 fremder Begriff, R2 Zuordnung unklar, R3 fremde Bedingung, R4 „ohne/nur“ weggelassen → REVIEW_REQUIRED.
  W1 = Bedingung der Quelle fehlt in der Aussage. Der Lauf geht weiter (Exit 0). Hinweis auf stderr und Eintrag im Protokoll (ID01, 27.12.2026).
- **Protokoll:** `check` schreibt jede Entscheidung mit Grund oder Hinweis nach `gate-notices.jsonl` neben dem Paket (`--notice-log`).
  Die Datei enthält Aussagen und kurze Bedingungstexte aus der Quelle, daher lokal halten.
- **PASS heißt:** kein Widerspruch nach diesen Wortregeln gefunden. Es ist kein Beweis, dass die Quelle die Aussage trägt.
- **Grenzen:** Rollentausch ohne Zahl, Umrechnung außer MPa = N/mm² und kPa = kN/m², Zahlwörter (→ R1), Tausendertrennzeichen.
  Freie Umschreibungen landen oft in REVIEW_REQUIRED. An echten Normpaketen nicht gemessen.
