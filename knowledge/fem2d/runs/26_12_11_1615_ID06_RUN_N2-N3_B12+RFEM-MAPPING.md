---
name: RUN_N2-N3_B12+RFEM-MAPPING
description: Run-Protokoll N2 (B12 Fremdcode-Vergleich PyNite/calfem) und N3 (RFEM-Mapping-Schicht + Einheiten, Entscheide QA/QB)
version: 1.0.0
status: N2 PASS 9/9 / N3 PASS 5/5 (dokumentbasiert, RFEM-Lauf offen)
timestamp: 2026-12-11T16:15+01:00
tasks_done: N2 b12_crosscheck.py (6 Fälle PyNite, 3 Fälle calfem); N3 rfem_mapping.py + test_rfem_mapping.py; SKILL/theory/benchmarks aktualisiert; Regression 46/46
tasks_open: RFEM-Lauf-Abgleich (Mapping gegen echte RFEM-Ausgabe); Review der neuen Module durch Dritten
problems: 1. Lauf N2 6/9 wegen Normierung nahe-null Größen (kein Solverfehler); 1. Lauf N3 3/5 wegen zwei falscher Test-Erwartungen (kein Mappingfehler)
open_questions: keine
result: Kern stimmt mit zwei unabhängigen MIT-Lösern auf ≤6.1e-14 überein; RFEM-Vorzeichenregeln aus Dlubal-Doku implementiert und getestet
agent: ID06
---

# RUN N2 + N3

## N2 · B12 Fremdcode-Vergleich
Orakel: PyNiteFEA 3.2.2, calfem-python 3.6.16 (beide MIT, nur installiert, nicht eingebunden).

| Fall | Inhalt | PyNite | calfem |
|---|---|---|---|
| C1 | Zweifeldträger 6+8 m, q + Einzellast | 4.1e-16 PASS | 4.3e-16 PASS |
| C2 | Rahmen eingespannt, H + q | 6.1e-14 PASS | 2.6e-14 PASS |
| C3 | Rahmen mit Momentengelenk (Riegelende) | 2.9e-14 PASS | — |
| C4 | Schrägstab, Trapez-Teilstreckenlast global Y | 6.0e-16 PASS | — |
| C5 | Fachwerk 3 Stäbe (alle Enden gelenkig, K5) | 3.4e-16 PASS | — |
| C6 | Feder + Setzung −10 mm | 2.9e-16 PASS | 4.3e-16 PASS |

- Verglichen: Knotenverschiebungen, Auflagerkräfte, N/V/M an 11 Stellen je Stab (PyNite), Stabendmomente (calfem).
- Vorzeichen-Mapping (konstant über alle Fälle): PyNite Mz = −M, axial = −N, Fy = +V; calfem M = +M.
- Lauf 1 (16:00): 6/9. Ursache: relative Abweichung auf Größen ≈ 0 normiert (z. B. R_x ≈ 1e-12 N in C4, M ≈ 0 im Fachwerk). Absolutwerte identisch (C4: R_Ay 14 493.7717 N beide). Fix: Normierung auf fallbezogene Größenordnung. Lauf 2: 8/9 (C4: Verschiebungsskala nur aus Knoten-Translationen ≈ 0) → Skala um |φ|·L ergänzt. Lauf 3: 9/9.

## N3 · RFEM-Mapping (QA) + Einheiten (QB)
Quellenregeln (Dlubal): Z-Richtung Modelleinstellung (KB 000653); lokale z folgt Z↓ (FAQ 004650); nicht vertikal: z mit positivem Z-Anteil (KB 001449); vertikal: y ∥ Y (Handbuch 004142); My Zug an +z, Querkraft auf positivem Schnittufer (FAQ 004650).

| Test | Erwartung (aus Regeln) | Ergebnis |
|---|---|---|
| Roundtrip 3 Achs-Setups × 6 Orientierungen | Identität | PASS |
| lokale z-Regel | τ = −1 (A→B), +1 (B→A), vertikal −1 | PASS |
| Einfeldträger Z↓, q_Z = +10 kN/m, L = 6 m, beide Stabrichtungen | My_mitte = +45 kNm; uZ_mitte = +9.617 mm; Vz(links) = +30 / −30 kN | PASS |
| Kragstütze Z↓, PX = +20 kN, H = 4 m | My_Fuß = −80 kNm | PASS |
| Einheiten | E 2.1e8 kN/m² → 210 000 N/mm² usw. | PASS |

- Lauf 1: 3/5. Ursachen: (a) Test-Erwartung vertikaler Stab abwärts falsch (+1 statt −1); (b) Stationsverschiebungen sind lokal → Funktion `station_disp_to_rfem` ergänzt. Lauf 2: 5/5.
- Grenze: dokumentbasiert; Abgleich gegen RFEM-Ausgabe (gleiches Modell in RFEM) offen.

## Artefakte (sha256, 12 Zeichen)
| Datei | sha |
|---|---|
| scripts/b12_crosscheck.py | cc1c7c00b337 |
| b12_results.json | 849977742058 |
| scripts/rfem_mapping.py | 73899676c18f |
| scripts/test_rfem_mapping.py | 5757106731ed |
| scripts/fem2d.py (unverändert) | 33fb476fd991 |

## Report-Log
2026-12-11T16:15 | ID06 | Run N2 B12 | 9/9 PASS (Lauf 3) | b12_crosscheck.py, b12_results.json | Fremdcode-Orakel
2026-12-11T16:15 | ID06 | Run N3 RFEM-Mapping | 5/5 PASS (Lauf 2) | rfem_mapping.py, test_rfem_mapping.py | dokumentbasiert, Review offen
