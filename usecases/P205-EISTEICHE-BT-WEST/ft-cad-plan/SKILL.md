---
name: ft-cad-plan
description: P205 Eisteiche FT-Träger-Matrix (xlsx) → ezdxf-DXF-Plan A3 → PDF/PostScript mit η-Ampel, Positionstabelle, Halb-FT-Querschnitt, Readback-QA und Freigabe-Gate; für LV-Hochbau-Beilagen EG–4OG.
version: 0.3.3
status: PILOT – 21/21 pytest
timestamp: 2026-12-28T22:06+01:00
agent: ID06 Claude
---

# Neu in 0.3.3
- Gate sperrt, wenn ein Pflicht-Nachweis fehlt (Zeile nicht gefunden oder kein Zahlenwert): Querkraft, Schubfuge, M−, M+; Konsole nur bei Blättern mit Konsole.
- Text oder negatives η in einer Nachweiszeile sperrt; „--“ und leere Zellen bleiben erlaubt.

# Neu in 0.3.2
- `--h-ed-included`: rechnet die Mappe H_Ed im Konsolen-Zugband bereits selbst, entfällt die Zusatz-Nachrechnung (keine Doppelzählung).

# Neu in 0.3.1
- Gate streng nach EC2 (E_d ≤ R_d): alle Träger-Nachweise η ≤ 1,00; Werte bis 1,05 nur als Hinweis „[≤ 1,05]“, bleiben gesperrt.
- Durchbrüche: jeder DB mit η > 1,00, fehlend oder negativ sperrt das Blatt.
- Konsole: zusätzlicher Nachweis Zugband mit H_Ed = 0,1·F_Ed (ÖNORM B 1992-1-1, NA 25.4.1).
- `--extra-checks FILE.json` ({Blatt: [Sperrgrund, …]}): Ergebnisse eines externen Formel-Audits gehen ins Gate ein. Die Datei enthält Projektdaten und bleibt außerhalb des Repos.

# Neu in 0.3.0
- `ftcad/nachweis.py`: Träger-Nachweise je Blatt (Querkraft Z34, Schubfuge Z57, M− Z66, M+ Z72, Konsole Z155/156, Durchbruch GESAMTAUSLASTUNG ab Z200) über Labels; Grenzen 1,05 (V, Fuge, M−) bzw. 1,00 (M+, Konsole, DB); RFEM-Platzhalter „?“ Z22–25 und Fehlerzellen sperren.
- Gate sperrt zusätzlich bei Träger-Nachweisen über Grenze; Gründe stehen auf dem Blatt (bis 7 Zeilen).
- Träger ohne Durchbruch bekommen ein Blatt (Schalung, Konsolen, Achsen) statt SKIP.
- Fix: GESAMTAUSLASTUNG der Durchbrüche erst ab Z200 (Konsolenblöcke können dieses Label unter Z200 tragen).

# Wann
- Halb-FT-/FT-Träger-Pläne (Durchbruch-/Bewehrungsschema) aus der FT-Matrix: Einzelblatt, Geschoss, alle.
- Vorabzüge LV-Hochbau; Freigabe nur über Gate.

# Harte Regeln
1. Quelle read-only (openpyxl data_only). Nie in die Mappe schreiben.
2. Keine erfundene Bewehrungsgeometrie: Pos.1–5 nur Text/Tabelle; Katalogfehler (z. B. 4d23) mit (!).
3. Jede Zahl mit Zellbezug (JSON `cells`) + SHA256 der Quelle im Plankopf.
4. Gate binär: FREIGEGEBEN nur bei allen η ≤ 1,05 (GESAMTAUSLASTUNG), 0 Befunden, `--approved-by ID01`.
5. RevF/Skript-Mappen ohne Werte → η FEHLT → zuerst Excel CalculateFullRebuild.

# Ablauf
```
pip install ezdxf matplotlib openpyxl
python -m pytest -q tests
python run_ft_cad.py <MATRIX.xlsx> --sheets 4OG-2 --out OUT     # Pilot
python run_ft_cad.py <MATRIX.xlsx> --all --out OUT              # 92 Blätter ≈ 3 min
```
Output: `<sheet>_FTBeam.json`, `P205_FT_<sheet>.dxf` (Layouts `BlattN_<Achse–Achse>`), `.pdf`, `_BlattN_*.ps`, `RUN_RESULT.json`, `RUNLOG.md` (append).

# Zeilenmodell (verifiziert RevE, 92/92 Blätter)
| Feld | Quelle |
|---|---|
| Station x [m] | Z10 (Raster 1,35 m, ab Spalte G) |
| Achsen | Z12: Buchstaben (765-Blätter) bzw. Zahlen 7…1 (ABC-Blätter) |
| Konsole | Label „Konsole (1…links; 2…rechts)“ (Z15) |
| b, h, h1 (Vergussfuge) | Z16, Z17, Z18 |
| DB b,d / h,d / h,u,d | Z19 / Z20 / Z21 |
| Pos.1–5 | Labels „Pos.N“ Spalte A (Z161–169); Nachweis = Zeile +1 |
| η | Label GESAMTAUSLASTUNG (Z245/252/156); fehlt → η* = max(Pos-Nachweis) |
| BT-Katalog | MRd Z9 Name, Z11–16: b, h, h1, bi (Breite Vergussfuge), c, d_bü |

# Planinhalt je A3-Blatt
- Übersicht ganzer Träger (Annotationen im Viewport eingefroren), Detail 2 Felder (nur Felder mit DB), einheitlicher Detailmaßstab je Blatt.
- FT-Elemente getrennt an Stationen mit h = 0; Fugenlinie h − h1 (Ortbeton); Achsen + Auflager; Konsolen „K“.
- Durchbrüche, Maß h_u, Maß Achse → DB-Mitte, η-Ampel (≤100 / ≤105 / >105 %).
- Positionstabelle, Querschnitte 1:20 (Vergussfuge bi × h1 schraffiert; bi mehrdeutig → „Fuge ?“), Plankopf, Gate-Gründe.

# Grenzen
- 3OG: Blätter `3OG-x` und `3OG-x_RO260821` werden beide geplottet → ID01 wählt (Rollout = neuer).
- Keine Stablängen/Biegeformen, keine Konsolengeometrie, keine IFC (eigene WO).
- Fugenbreite bei 40/80/15 mehrdeutig (BT02/04a/10 = 24, BT21 = 32).
