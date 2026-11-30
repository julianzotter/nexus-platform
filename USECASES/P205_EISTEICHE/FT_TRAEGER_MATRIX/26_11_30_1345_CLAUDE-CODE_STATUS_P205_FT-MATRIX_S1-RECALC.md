---
name: 26_11_30_1345_CLAUDE-CODE_STATUS_P205_FT-MATRIX_S1-RECALC
description: Statusbericht + Next-Runs nach Excel-Vollrecalc Stufe S1 (N3 fctm→fctk,0.05)
version: 1.0
timestamp: 2026-11-30T13:45+01:00
agent_id: Claude Code (claude-sonnet-5-5), Auftrag ID01
bezug: ID06 Status v1.4 (27.11. 14:25), Plan v1.4, Stufen-Ledger 1420
status: S1 GELB – Freigabe ID01 ausstehend
---
# Status P205 FT-Träger-Matrix – 30.11.2026

## 1 Ausgangslage (aus ID06 v1.4)
- Basis S0 = `26_09_24_…Vers-D_jz.xlsx` (SHA 3f9d64fa…, E1 freigegeben). RevF nur als Ideenliste (K-F1…K-F6), keine Übernahme.
- Stufe S1 (N3, `VRd_Det!S129:NY129` 0,35 → 0,25 kN/cm², fctm → fctk,0.05) war als XML-Patch erzeugt, aber **nicht in Excel neu berechnet** (fullCalcOnLoad=1). Offener Schritt laut v1.4: „ID01 öffnet D-S1 in Excel, speichert“.

## 2 Ausgeführt (30.11.)
| Run | Was | Ergebnis |
|---|---|---|
| RUN-1 | `26_11_27_1410_…Vers-D-S1_ID06.xlsx` schreibgeschützt in eigener Excel-Instanz geöffnet, `CalculateFullRebuild`, als **neue Datei** gespeichert. Patch-Datei unverändert. | `26_11_30_1335_FT_Träger_Matrix_26.02_Vers-D-S1_ID06_RECALC.xlsx`, SHA 597be874…, 6.791.415 B, fullCalcOnLoad entfernt |
| RUN-2 | ID06-Prüfcode v1.1 unverändert (pytest 8/8 grün): `p205_change_audit.py` Basis S0 → S1-RECALC | Bericht `26_11_30_1340_CLAUDE-CODE_PRUEF_D_D-vs-D-S1_nachRecalc_*` (BERICHT/DIFF/ETA/ENTSCHEIDUNGEN/ERGEBNIS) |

## 3 Prüfergebnis S1 nach Excel-Recalc – Ampel GELB
- P2 Integrität **GRÜN**: 239.689 Formeln, 17 ohne Wert (wie Basis), fullCalcOnLoad aus.
- P3: 352 Zellen geändert, genau die beabsichtigten (330 + 2 Labels + 20 Log/Read_me).
- P4: 0 Bemessungsentscheidungen. P6: Fehlerzellen 288 → 288.
- P5: 1.613 η geändert. PASS→PASS 1.529 · FAIL→FAIL 46 · **PASS→TOLERIERT 12** · **PASS→FAIL 26**.
- **Excel bestätigt die LibreOffice-Vorschau P7b exakt** (Schubfuge FAIL +23 = 148 → 171; Querkraft FAIL +3 = 1 → 4; TOLERIERT +12 = 1 → 13).

### Neue FAIL (26) – Bewertung ID01
- 17 mit η > 1,05; 9 mit 1,00 < η ≤ 1,05 (nur Schubfuge, Regel B3: > 1,00 = FAIL).
- Schubfuge Z.57 (23): EG-5 BA · EG-7 AJ, AK, AN, AQ · 1OG-2 AJ, BB · 1OG-B AL · 1OG-C Z · 1OG-G S · 2OG-1 AJ, AO, N · 2OG-5 AV · 2OG-6 AT · 2OG-A AF, AK, AL · 2OG-G T · 3OG-2 BB · 3OG-4 T · 4OG-C AF · 4OG-IJ AF. Größter neuer Wert: 2OG-A AL57 η = 1,134.
- Querkraft Z.34 (3): EG-A Y (1,065) · 2OG-J T (1,063) · 3OG-4 AU (1,059).
- Neu TOLERIERT Querkraft (12): EG-4 Y/Z · EG-B V/Z · 1OG-4 Y/Z · 2OG-4 O/Y/Z · 2OG-B AE · 3OG-4 Y/Z.
- Regelfrage für ID01: Vorgabe „max. 105 % Auslastung“ vs. Prüfregel B3 (Schubfuge > 1,00 = FAIL). Betroffen sind die 9 Fälle zwischen 1,00 und 1,05.

## 4 Ergänzung zur Ideenliste RevF (nicht in K-F1…K-F6 enthalten)
K-F5 enthält nur die 4 Zellen 2OG-3/2OG-4 BC110/BC114. Ohne die folgenden Punkte wird die Durchbruchtonnage nach K-F5 in BC **und** BD gezählt:
- A–D: 2OG-3/2OG-4 BD110/BD114 auf eigene Spalte (BD195/BD194)
- E: 2OG-3 BC188:BC194 Eingaben aus BC statt BD
- F: 2OG-BC Z110 Z195 (kg) statt Z194 (m³)
- 5. #REF!: 2OG-BC Z114 → `-Z194`
- Übersicht O9/P9 `SUM(…16:470)` statt `16:23`

Quelle: PR #133 (Rekonstruktion) und Kommentar dazu vom 25.11.

## 5 Next-Runs (Plan v1.4)
| # | Wer | Run | Gate |
|---|---|---|---|
| 1 | ID01 | S1 bewerten: 26 neue FAIL / 12 TOLERIERT; Regel B3 vs. 105 % | Freigabe S1 → Ledger-Eintrag (neue Basis = SHA 597be874…) |
| 2 | ID06 | Ledger 1420 fortschreiben (S1 nach Recalc), _logs Turn 28 | nach 1 |
| 3 | ID06/Claude | S2 = K-F1 (VRd-Katalogspalte, 1.224 Formeln) als Patch auf S1 | nach 1 |
| 4 | Claude | Excel-Vollrecalc S2 + P1–P6 (wie RUN-1/2) | nach 3 |
| 5 | ID01 | K-F5 nur zusammen mit §4 freigeben | vor AP7 Massen |
| 6 | ID01 | Datenlücken: ?-Platzhalter (172) und Kopierzeilen 37/42/47 (81 Spalten) | vor AP6 |

## 6 Grenzen
- Recalc in eigener, unsichtbarer Excel-Instanz (Microsoft 365, AppVersion 16.0300) mit `CalculateFullRebuild`. Dauer ca. 5 s. Ergebnis deckt sich mit P7b.
- Keine Normkonformitätsprüfung. Die Ampel bewertet die Änderung. Freigabe nur durch ID01/ZT.
- Der Stufen-Ledger von ID06 wurde nicht verändert.
