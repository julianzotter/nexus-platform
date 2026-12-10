---
name: nexus-rag-gate
description: "Retrieval-Regeln und NO_SOURCE_NO_CLAIM-Gate für Norm-Wissen (EC2/EC5/OIB): jede Aussage muss auf eine indexierte Clause-ID mit passendem Wert verweisen, sonst BLOCK. Bei RAG-Antworten, Norm-Zitaten, Kennwerten aus Knowledge Packages."
version: "0.1.0"
status: MVP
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

## Ablauf für den Agenten
1. `python -m tools.nexus_l1.cli query <pkg> "<Frage>"` → Treffer mit Clause-ID, Anker (Seite/Zeile).
2. Antwort nur aus Treffertext formulieren; jede Aussage mit `[Clause-ID]`.
3. `python -m tools.nexus_l1.cli check <pkg> "<Aussage>" --cite <ID>` je Aussage; Exit 2 = BLOCK → Aussage streichen oder als `HYP` kennzeichnen.
4. Kein Treffer → Antwort `NO_SOURCE: Norm-PDF nicht geladen / Clause nicht gefunden`, keine Ersatzwerte aus Modellwissen.

## Grenzen (MVP)
Lexikalisch (BM25), kein Embedding; Zahlenabgleich exakt (1,25 ≠ 1,250 wird als gleich erkannt, Einheitenumrechnung nicht). Semantische Suche als spätere Stufe mit gleichem Gate.

## Log
- 2026-12-10 ID06: MVP aus IMPROVEMENT#11, 17 Tests auf synthetischer Fixture.
