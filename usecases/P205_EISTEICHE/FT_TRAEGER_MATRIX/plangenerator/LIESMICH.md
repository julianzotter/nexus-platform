---
name: P205_FT-PLANGENERATOR
description: FT-Träger-Plangenerator P205 (Schalung+Bewehrung A2, Handschrift-PDF + CAD-DXF/PDF), Entwurf
version: v0.6
status: VORABZUG
timestamp: 2026-12-27
owner: ID06
basis: v0.4 (26_12_16_P205_FT-PLANGENERATOR_v0.4.zip); v0.5 ist im Drive nicht abgelegt
---
# FT-Plangenerator v0.6 (P205), Entwurf
Ein Trägermodell, zwei Ausgaben. Aufruf in `ft/gen`: `python3 run.py --excel=PFAD/S2a-R.xlsx [--stil=beide|hand|cad] [--dorn30]`
- `--stil=beide` (Standard): Handschrift-PDF, DXF, CAD-PDF, danach automatisch `qa.py` und `abgleich.py`. Rückgabecode 1 bei unerklärter Abweichung.
- Vorgaben: `../skizze6.pdf`, `../regel01.pdf`, `../vorlage01.pdf`. Excel wird nur gelesen.
- Pakete: ezdxf, pymupdf, openpyxl, numpy, pillow. Schrift Liberation Sans. Tests: `python3 -m pytest -q tests`.

## Neu in v0.6: Vorgaben ID01 vom 16.12.2026 (zentral in `model.py`)
| Vorgabe | Wert | Stelle |
|---|---|---|
| Verankerung Durchbruch Pos. 3/4 | 30·d je Seite (d16 = 48 cm), Achse 10 cm neben Öffnung | `LBD` |
| Konsole Pos. 1 oben / unten, Pos. 3 | 30·d / 15·d / 25·d | `LBD_K1_OBEN`, `LBD_K1_UNTEN`, `LBD_K3` |
| Dorn | d26; d30 nur bei nicht nachweisbarer Druckstrebe (`--dorn30` oder `druckstrebe_ok=False` in cfg) | `dorn_d()` |
| Vergussfuge BT04 / BT04a | 24 cm, Prüfzeile gegen Excel `MRd` Zeile 14 | `BI_SOLL`, `check()` |

- Abgleich: Durchbruchseisen d16 jetzt ENTSCHIEDEN (48 cm laut Plan) statt KLÄREN; Regelblatt 01 (50 cm) ist anzupassen.
- Grenzen: nur b = 40 cm, ein Typ je Träger. Trägerenden und Stablängen stehen je Träger in `cfg_*.py`. Sollwerte der Skizze in `abgleich.py` gelten nur für BT/4OG/2/003. Keine Freigabe.

## Repo-Hinweis
Nur Code und Tests. Vorlagen (Skizze 6, Regelblatt 01, Vorlage 01), Schriftzüge und Projekt-Excel liegen im Projekt-Drive und sind hier bewusst nicht enthalten. `python3 -m pytest -q tests` läuft ohne sie.
