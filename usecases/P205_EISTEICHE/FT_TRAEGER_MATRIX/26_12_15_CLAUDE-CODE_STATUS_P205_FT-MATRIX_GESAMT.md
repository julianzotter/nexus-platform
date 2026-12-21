---
name: 26_12_15_CLAUDE-CODE_STATUS_P205_FT-MATRIX_GESAMT
description: Gesamtstatus FT-Träger-Matrix P205 (Stand 15.12.2026), verlinkt mit dem USECASES-Ordner
version: 1.0
timestamp: 2026-12-15
agent_id: Claude Code (claude-sonnet-5-5), Auftrag ID01
ticket: nexus-platform#191
registration_status: REGISTRATION_PENDING
status: REPORT_ONLY – keine Freigabe, keine Normkonformitätsaussage
---
# Status FT-Träger-Matrix P205 – 15.12.2026

Zusammenstellung aus den Berichten der Agenten (ID03, ID06) und meinen Läufen. Zahlen aus fremden Berichten habe ich nicht neu geprüft. Quellen sind unten verlinkt.

## Ampel
| Bereich | Stand | Ampel |
|---|---|---|
| Arbeitsbasis | S1-R (`…Vers-D-S1_ID06_RECALC.xlsx`, SHA 597be874…) von ID01 am 06.12. freigegeben | 🟢 |
| Stufe S2a (K-F1, 969 Zellen) | als Patch erzeugt, **Excel-Vollrecalc (R3) fehlt**, 986 Formeln ohne Wert | 🔴 |
| Nachweise (LibreOffice-Vorschau S2a, nicht maßgeblich) | PASS 6.788 · TOLERIERT 62 · **FAIL 205** · BLOCKED 63 | 🔴 |
| Fehlerzellen im Workbook | 288 (unverändert seit Vers-D) | 🟡 |
| `#REF!`-Reparatur und Massen (AP7) | Vorschlag liegt vor (PR #133), Begleitkorrekturen A–F offen | 🔴 |
| Freigabe / ZT | ausstehend | 🔴 |

## Entscheide ID01 (06.12.)
E-S1 ja (S1-R Arbeitsbasis) · E3 Schubfuge η ≤ 1,05 · E13 Stützmoment η ≤ 1,05 · E12 **offen** (Kriterium für 238 K-F1-Zellen). Geltende Grenzen: Feld ≤ 1,00, Stützmoment ≤ 1,05, Querkraft ≤ 1,05, Schubfuge ≤ 1,05.

## Verlauf seit 30.11.
- 30.11. S1 in Excel neu gerechnet, Prüfung GELB (26 PASS→FAIL, 12 →TOLERIERT), Bericht in diesem Ordner.
- 06.12. Entscheide E-S1, E3, E13.
- 07.12. S2a (969 K-F1-Zellen) erzeugt, Prüfung vor Recalc; E12-Entscheidungsgrundlage, Schalplan-Abgleich, TWP-Trägerquerschnitte.
- 11.12. E12-Projektablage v1.2–v1.4: 3OG-F/G und 1OG-5 (Katalog BT04 oder BT10a; η > 1 bei BT04 an 3OG-F Z/AA).
- 15.12. Nachtest S2a + 3D-Dashboard (ID06): 9/9 Tests grün, Dashboard-Datenstand noch Vers-D vom 22.08.

## Größte Auffälligkeiten (S2a, LibreOffice-Vorschau)
FAIL je Geschoss: EG 64 · 1OG 46 · 2OG 66 · 3OG 29 · 4OG 0. Maxima: `2OG-4!AW57` η 2,162 (Schubfuge), `2OG-I!AH72/AI72` η 2,147 (Feld), `1OG-4!Y66/Z66` η 2,085 (Stützmoment). In `1OG-J`/`2OG-J` fehlen 32 RFEM-Werte; 6 Abschnitte erscheinen im Dashboard fälschlich grün.

## Offene Next-Runs
| # | Wer | Run |
|---|---|---|
| 1 | ID01 | R3: S2a in Excel voll neu rechnen und speichern, danach P1–P6 |
| 2 | ID01 | E12 (Kriterium K-F1-Rest) und E12a je Position (3OG-F/G, 1OG-5, EG-C) |
| 3 | ID06 | R4b-Korrektur (MIN/MAX aus „?“ → 0, 12 Zellen) |
| 4 | ID01 | 32 RFEM-Werte `1OG-J`/`2OG-J` und 172 `?`-Platzhalter; Kopierzeilen 37/42/47 (81 Spalten) |
| 5 | ID01 | `#REF!`-Paket nur mit Begleitkorrekturen A–F, `2OG-BC Z114`, `Übersicht O9/P9` (siehe PR #133 Kommentar) |
| 6 | alle | S3–S6, dann Gesamtauswertung, Mengen/LV, Zeichnungen, Peer Review, ZT-Freigabe |

## Verlinkte Dateien (USECASES-Ordner, `usecases/P205_EISTEICHE/FT_TRAEGER_MATRIX/`)
- [Quick-Statusreport ID01 19.11.](26_11_19_ID01_QUICK-STATUSREPORT_P205-EISTEICHE–FT-TRÄGER-MATRIX_V1.0.md)
- [Bestandsanalyse](26_11_25_0246_ID05_P205_FT-BESTANDSANALYSE_0249.md) · [#REF!-Rekonstruktion](26_11_25_0246_ID05_P205_FT-REF-REKONSTRUKTION_0250.md)
- [Gap-Analyse Dashboard](RPT_FTM_GAP-ANALYSE_DASHBOARD-v1.1_20261123.md) · [Dashboard v1.1](26_11_23_FT_Traeger_Matrix_VersD-RevE_Dashboard_v1.1.html)
- [Status S1-Recalc (30.11.)](26_11_30_1345_CLAUDE-CODE_STATUS_P205_FT-MATRIX_S1-RECALC.md) · [Prüfbericht S1](26_11_30_1340_CLAUDE-CODE_PRUEF_D_D-vs-D-S1_nachRecalc_BERICHT.md)
- [Sync-Manifest](SYNC_MANIFEST.json)
- Weitere Berichte (E12, S2a, Nachtest, TWP) liegen im Arbeitsordner `FT_CLaude_code` und sind noch nicht in `usecases/` gespiegelt.

## Grenzen
Reiner Statusbericht. Die Nachweise S2a stammen aus LibreOffice (Vorschau, nicht maßgeblich). Keine Arbeitsmappe verändert.
