---
name: 26_11_30_1340_CLAUDE-CODE_PRUEF_D_D-vs-D-S1_nachRecalc_BERICHT
description: P205 FT-Matrix Prüfroutinen P1–P6 Basis vs. Kandidat
version: 1.0
status: GELB
timestamp: 2026-11-30T13:36+01:00
agent_id: Claude Code (claude-sonnet-5-5), Auftrag ID01 – Prüfcode ID06 v1.1 unverändert
---
# Prüfbericht 26_11_30_1340_CLAUDE-CODE_PRUEF_D_D-vs-D-S1_nachRecalc

**Prüfampel: GELB** (Integrität GRUEN)

- Freigabebedarf: Statusverschlechterung η: {'PASS->TOLERIERT': 12, 'PASS->FAIL': 26} → Bewertung ID01

## P1 Herkunft
| | Basis | Kandidat |
|---|---|---|
| name | 26_09_24_FT_Träger_Matrix_26.02_Vers-D_jz.xlsx | 26_11_30_1335_FT_Träger_Matrix_26.02_Vers-D-S1_ID06_RECALC.xlsx |
| sha256 | 3f9d64fa2135fa54fca99c34f1aca20c141a5257d9573e58264833f62fc4a795 | 597be87459ab13a0547d9dc440f0bf3bb97c8329e0fbb481722850be3935c8e4 |
| app_version | 16.0300 | 16.0300 |
| modified | 2026-11-22T19:09:16Z | 2026-11-30T12:35:49Z |
| bytes | 6793723 | 6791415 |
| sheets | 106 | 106 |
| result_sheets | 79 | 79 |
| calcPr | {'calcId': '191029', 'iterateDelta': '1E-4'} | {'calcId': '191029', 'iterateDelta': '1E-4'} |

## P2 Cache-Integrität
| | Basis | Kandidat |
|---|---|---|
| Formeln | 239689 | 239689 |
| Formeln ohne Wert | 17 | 17 |
| fullCalcOnLoad | False | False |

## P3 Zell-Diff: 352 Zellen
| Art | Anzahl |
|---|---|
| neu | 20 |
| wert->wert | 332 |

| Muster | Anzahl |
|---|---|
| Wertänderung | 352 |

## P4 Bemessungsentscheidungen: 0 (Liste: ENTSCHEIDUNGEN.csv)

## P5 Nachweise η: 1613 geänderte Werte (Liste: ETA.csv)
| Übergang | Anzahl |
|---|---|
| PASS->PASS | 1529 |
| FAIL->FAIL | 46 |
| PASS->TOLERIERT | 12 |
| PASS->FAIL | 26 |

## P6 Fehlerzellen
- vorher 288 → nachher 288

_Prüfampel bewertet die Änderung, nicht die Normkonformität; Freigabe nur durch ID01/ZT_

## LOG
- 2026-11-30T13:36+01:00 Claude Code: Bericht erzeugt mit p205_change_audit.py (ID06-Code v1.1, Tests 8/8)
