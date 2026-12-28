---
name: nexus-rag-gate
description: "Retrieval-Regeln und NO_SOURCE_NO_CLAIM-Gate für Norm-Wissen (EC2/EC5/OIB): jede Aussage muss auf eine indexierte Clause-ID mit passendem Wert verweisen, sonst BLOCK. Bei RAG-Antworten, Norm-Zitaten, Kennwerten aus Knowledge Packages."
version: "0.2.0"
status: BETA
owner: ID06
depends_on: [knowledge-ingestion, source-governance]
code: tools/nexus_l1/gate.py
---

# nexus-rag-gate

## Zweck
Query-Zeit-Schranke zwischen Knowledge Package und LLM-Antwort. Ergänzt `knowledge-quality-gate` (prüft Pakete vor Aufnahme) um die Prüfung jeder einzelnen Antwort.

## Retrieval-Regeln
| Regel | Inhalt |
|---|---|
| R1 | Clause-ID in der Frage (z. B. `EN1995-1-1#6.1.2(1)`) → exakter Lookup zuerst |
| R2 | BM25 über Clause-Text, Tie-Break Clause-ID lexikografisch (deterministisch) |
| R3 | Treffer < MIN_SCORE verworfen; normative vor informativen (Anmerkung, informativer Anhang, Überschrift) |
| R4 | Querverweise des Top-Treffers als Kontext, nicht als Beleg |

## Claim-Gate (alle Bedingungen, sonst BLOCK)
| Code | Bedingung |
|---|---|
| G1_NO_SOURCE | mindestens eine zitierte Clause-ID |
| G2_UNKNOWN_CLAUSE | jede zitierte ID existiert im Paket |
| G3_INFORMATIVE_SOURCE_ONLY | normative Aussage braucht normative Quelle |
| G4_NUMBER_NOT_IN_SOURCE | jede Zahl der Aussage steht in einer zitierten Clause |
| G5_POLICY_DENY | Klassifikation erlaubt das Ziel (git/third_party nur public) |
| G6_LOW_SUPPORT | Token-Überdeckung Aussage↔Quelle ≥ 0,3 |
| G0_* | Paket stimmt mit Manifest überein (Datei-Hash, Root-Hash, Bezüge) |
| G7–G11 | Einheit, Zuordnung der Zahl, Vergleich/Verneinung, muss/soll/darf, Formelzeichen passen zur Quelle |
| R1–R4 | nicht entscheidbar → `REVIEW_REQUIRED`: ein Mensch liest die Fundstelle |

`PASS` = kein Widerspruch gefunden, kein Beweis. `W1_CONDITION_OMITTED` = Bedingung der Quelle in die Antwort übernehmen.

## Ablauf für den Agenten
1. `python -m tools.nexus_l1.cli query <pkg> "<Frage>"` → Treffer mit Clause-ID, Anker (Seite/Zeile).
2. Antwort nur aus Treffertext formulieren; jede Aussage mit `[Clause-ID]`.
3. `python -m tools.nexus_l1.cli check <pkg> "<Aussage>" --cite <ID>` je Aussage; Exit 2 = BLOCK oder REVIEW_REQUIRED → Aussage streichen, Fundstelle prüfen lassen oder als `HYP` kennzeichnen.
4. Kein Treffer → Antwort `NO_SOURCE: Norm-PDF nicht geladen / Clause nicht gefunden`, keine Ersatzwerte aus Modellwissen.

## Evaluation (Pflicht vor Freigabe eines Pakets)
`python -m tools.nexus_l1.evaluate <pkg> tests/gold/nexus_l1/<DOC>.jsonl --min-recall 0.9` → Recall@5, MRR. Gold-Set enthält nur Frage + erwartete Section-ID, nie Normtext.

| Paket | n | Recall@5 | MRR | Miss |
|---|---|---|---|---|
| EN1992-1-1 (DE-Fassung) | 22 | 0,955 | 0,845 | Q19 Imperfektionen §5.2 |
| OIB-RL2-2023 | 22 | 1,000 | 0,977 | – |

Bias: Gold-Fragen von ID06 nach Sichtung der Section-Liste formuliert → optimistisch; unabhängiges Gold-Set (ID01/Fachperson) offen.

## Qualitäts-Exitcodes Ingestion
0 ok · 2 BLOCK · 11 Governance · 12 Format · 13 Qualität/OCR nötig (> 50 % Seiten font-kodiert, z. B. EN1995-1-1-PDF).

## Grenzen (MVP)
Lexikalisch (BM25), kein Embedding; Zahlenabgleich exakt (1,25 ≠ 1,250 wird als gleich erkannt, Einheitenumrechnung nicht). Semantische Suche als spätere Stufe mit gleichem Gate.

## Log
- 2026-12-10 ID06: MVP aus IMPROVEMENT#11, 17 Tests auf synthetischer Fixture.
- 2026-12-10 ID06: v0.2.0 – Härtung an echten Normen (Wasserzeichen/Kopfzeilen, Glyphen, TOC, Formelzeilen, OIB-Nummernabsätze, QualityError), Gold-Set + Evaluator, 20 Tests. Tabellenzeilen in OIB-Tabellen teils noch als Pseudo-Sections (bekannt).
