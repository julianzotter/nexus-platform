---
name: ARBEITSPLAN_THON-DLUBAL-RFEM
description: "Arbeitsplan (CoT-Pipeline RUN0–RUN10) für automatisierte Modellbildung RFEM 5.29, Schnittkraftberechnung und Bauteilbemessung Dachstuhl BV Kracmer, Hinterbrühl (KS#2616)"
version: 0.2.0
status: OPEN
timestamp: "2026-12-02T10:05:00+01:00"
agent_id: UNREGISTERED (Antigravity-Agent, Claude Opus 5.5)
auftrag: "ID01 – 26_11_29_ID01_USECASE=THON-DLUBAL-RFEM.md (PREPARSING, PROMPT1, PROMPT2, SEED-KONTEXT, EMERGING-PROMPT)"
quellen:
  - TREE-LIST-THON-DLUBAL-RFEM.txt
  - 26_11_29_ID01_USECASE=THON-DLUBAL-RFEM.md
  - DROPBOX-DATEN/KS#2616 … Prüfunterlage Statik Dach für Julian Zotter.md (27.11.2026)
  - DXF/Dachkonstruktion_SEMA.DXF
  - RFEM/Dachkonstruktion_v1.0.rf5
  - DROPBOX-DATEN/Pläne/Sema_1_26.11.2026/Claude outputs/RFEM/Kracmer_Stabmodell_Daten.txt, Kracmer_Lasten.txt, *.bas
language: de
---
# ARBEITSPLAN · THON-DLUBAL-RFEM · v0.2

Änderungen gegenüber v0.1: E1–E4 entschieden (siehe 26_12_02_1005_ENTSCHEIDUNGEN_E1-E4…md). RUN3 teilweise erledigt: Koordinatensystem DXF = RF5, keine Transformation nötig. Scope ohne Anbau Ost. Schnee s_k = 1,00 kN/m² fixiert.

TL;DR: 11 Runs, jeder Run = ein eigener Kontext (MVC+MVP), Übergabe nur über Dateien/SSOT. RUN0–RUN2 erledigt, RUN3 teilweise. Engpass: RUN5 (COM nur auf Windows-PC mit RFEM 5.29). Freigabe-Gate G1 (Ingenieur) vor jedem Schreibzugriff auf RF5.

## 1 Scope · Intent · Main Goals

| | Festlegung |
|---|---|
| Scope | Hauptdach (Walmdach, Gaupen, Stahlrahmen T-M…T1, blau Ost/West), Soll-Stand Haider 26.11.2026: 280 tragende Bauteile. Anbau Ost/Garage ausgeschlossen (E3). |
| Intent | Deterministische, prüffähige Pipeline: DXF (Layer SEMA2D) → Stabwerk → RFEM 5.29 (COM) → Schnittgrößen → Nachweise EC5/EC3 mit ÖNORM-NA. |
| G1 | Statisches Modell aus DXF ableiten (Achsen, Querschnitte, Material, Lager) |
| G2 | RF5 v1.0 analysieren, Abweichungen dokumentieren, nach Freigabe korrigieren |
| G3 | Lasten/Kombinationen nach EN 1990/1991 + B-Teile, Berechnung, Bemessung, Bericht |

## 2 Normengrundlage (Rangordnung: Naturgesetze → Ingenieurmodelle → Normen)

ÖNORM EN 1990 + B 1990-1 · EN 1991-1-1/-1-3/-1-4 + B 1991-1-1/-1-3:2022/-1-4 · EN 1995-1-1 + B 1995-1-1:2023 · EN 1993-1-1 + B 1993-1-1 · EN 338 (C24), EN 14080 (GL24h), EN 10025-2 (S235/S355). Volltexte: Drive-Ordner AI-PYTHON-PARSER (Link in NORM/…DRIVE-LINKS…txt).

## 3 Constraints

- C1 TEMP 0 / Top-K 1 / Top-P 1; jede Zahl mit Quelle (Datei, Zeile/Stab-Nr., Norm-§).
- C2 Ordner „RFEM (Achtung nicht richtig)“ und alle byte-identischen Kopien (siehe Statusreport §3) nur Referenz, nie Quelle.
- C3 Kein Schreiben in RF5 ohne Gate G1; Schreiben nur in Kopie `_ALT`-Regel; WRITE → READBACK → SHA-256.
- C4 Faktoren-Check je Nachweis: k_mod, γ_M, NKL, k_h, k_sys, k_cr, k_def, ψ-Beiwerte.
- C5 Gleichgewichtskontrolle ΣV, ΣH, ΣM je Lastfall (Auflagersumme vs. Lastsumme, Toleranz 1 %).
- C6 Python mit Type Hints, Funktionen ≤ 50 Zeilen, Ein-/Ausgabe CSV/JSON/MD.
- C7 Token-Budget je Run ≤ 60 % Kontextfenster; Übergabe ≤ 2 Seiten Destillat.

## 4 CoT-Pipeline (Runs)

| Run | Inhalt | Input (MVC) | Output | Gate | Status |
|---|---|---|---|---|---|
| RUN0 | Preparse: Tree, Quellenregister, Hash-Inventar, Sperrliste | Ordner, TREE | quellenregister.csv, hashes | – | ERLEDIGT (teilw.) |
| RUN1 | DXF → Bauteilliste (ezdxf, SEMA2D, Blockname-Schema, PCA + Seitenflächen-Querschnitt) | DXF | sema2d_members.csv/json, sema2d_axes.dxf | – | ERLEDIGT v0.1 |
| RUN2 | RF5 → Inventar (OLE-Container, glTF-Stabnamen, Material/QS) + Stabmodell_Daten.txt | RF5, Daten.txt | rf5_inventory.json | – | ERLEDIGT (ohne COM) |
| RUN3 | Koordinatenabgleich DXF↔RF5, Topologie (Knoten, Exzentrizitäten, Kopplungen) | RUN1+RUN2 | e1_system.json, e1_match.csv; offen: topology.csv | – | TEILWEISE (KS identisch, Median 0,16 m) |
| RUN4 | Abweichungsmatrix DXF/RF5/Prüfunterlage (A1–A12) → Korrekturliste (u. a. 7 Wechsel entfernen, Fußpfetten-Lagerung in Varianten) | RUN3, Prüfunterlage §6 | deviations.md | G1 Ingenieur | OFFEN |
| RUN5 | COM: RF5 lesen/schreiben (Material EN 338/EN 10025, QS, Lager, Gelenke) | Korrekturliste, Skill rfem5-com | Dachkonstruktion_v1.1.rf5 + Readback | G1 | OFFEN (Windows+RFEM) |
| RUN6 | Lasten: LF1–LF7, 864 Stablinienlasten; Schnee s = 0,80 kN/m² (geprüft), ergänzen S_e 0,40 kN/m, halbseitiger Schnee; Wind/Deckung (A9/A11) | Kracmer_Lasten.txt, Statikdoku Teil A–E | loads_checked.csv | G2 Lastannahmen | OFFEN (Schnee 🟢) |
| RUN7 | Kombinationen LK1–LK14 nach EN 1990 / B 1990-1 | RUN6 | combos.csv | – | OFFEN |
| RUN8 | Berechnung RFEM (Th. I. O., ggf. II. O.), Export Schnittgrößen/Auflager, ΣV-Probe | v1.1.rf5 | results.csv, equilibrium.md | C5 | OFFEN |
| RUN9 | Bemessung EC5 (Sparren+Laschen, Zange/Zugband, Mittelpfette, Gaupe) und EC3 (Rahmen) | results.csv | eta_table.csv | C4 | OFFEN |
| RUN10 | Bericht + Handbuch/Implementierungsleitfaden + SQLite-SSOT + Writeback Drive/Git | alle | Bericht.md/.docx, ssot.db | Hash | OFFEN |

## 5 Entscheidungen (Stand 02.12.2026)

- E1 Tragsystem: Pfettendach auf Stahlrahmen, Firstzange, Zange als Zugband. Aus DXF und RF5 ermittelt, 🟢, Bestätigung ID01.
- E2 Schnee: s_k = 1,00 kN/m² (ÖNORM B 1991-1-3:2022-05, HORA), μ = 0,8, s = 0,80 kN/m². GEOTOOL 1,87 (Ausgabe 2018) ungültig. FESTGELEGT.
- E3 Scope: ohne Anbau Ost (DA_03, DA_04, Stütze, Kehlbohlen). FESTGELEGT.
- E4 Screenshot: entfallen.

## 6 Weitere Liefergegenstände (aus ID01-Auftrag)

- Benutzerhandbuch + Implementierungsleitfaden im NEXUS-Vorlageformat v0.2 (§0–§17, Glossar, Formate, Anhang One-Shot-Prompt).
- SKILL.md-Set: dxf-sema2d-parser, rf5-inventory, rfem5-com (bestehend, SKILLS-Ordner), ec5-check.
- SQLite-SSOT (Tabellen: sources, members_dxf, members_rf5, deviations, loads, combos, results, checks, prompts, runs).
- Vorlage TEAMS-MEETING-PROTOKOLL.md (SKILL) – Transkription der MP4 (1,08 GB) nur lokal/offline.
- PROMPT2 (Claude-Projekteinstellungen) ist im Chat-Export beantwortet; keine Aktion hier.
