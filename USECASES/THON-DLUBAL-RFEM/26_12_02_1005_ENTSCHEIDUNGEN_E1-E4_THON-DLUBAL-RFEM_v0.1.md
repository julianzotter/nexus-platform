---
name: ENTSCHEIDUNGEN_E1-E4_THON-DLUBAL-RFEM
description: "Entscheidungsprotokoll E1–E4 (Tragsystem, Schneelast, Berechnungsumfang, Screenshot) nach ID01-Vorgabe vom 02.12.2026"
version: 0.1.0
status: E1 ERMITTELT (Freigabe ID01) · E2 FESTGELEGT · E3 FESTGELEGT · E4 ENTFALLEN
timestamp: "2026-12-02T10:05:00+01:00"
agent_id: UNREGISTERED (Antigravity-Agent, Claude Opus 5.5)
auftrag: "ID01 Chat 2026-12-02 09:59: E1 aus CAD+RFEM ermitteln; E2 Schneelast aus Statikdoku; E3 Anbau nicht berechnen; E4 vernachlässigbar"
werkzeuge: "_INDEX/pipeline/e1_system.py (Ausgabe out/e1_system.json, out/e1_match.csv)"
language: de
---
# ENTSCHEIDUNGEN E1–E4 · THON-DLUBAL-RFEM

TL;DR
- E1: Pfettendach. Die Mittelpfetten 12/18 liegen auf Stahlrahmen, die Zange 2 × 5/20 wirkt als Zugband auf Höhe der Mittelpfetten, am First koppelt eine Firstzange 2 × 5/20. Im Hauptdach gibt es keine Firstpfette. DXF und RF5 stimmen darin überein.
- E2: s_k = 1,00 kN/m² nach ÖNORM B 1991-1-3:2022-05 (HORA, 288 m), μ = 0,8 mit Schneefang, s = 0,80 kN/m². Der GEOTOOL-Wert 1,87 kN/m² (Ausgabe 2018) ist ungültig. Die Lastdatei LF3 rechnet bereits mit 0,80.
- E3: Anbau Ost ausgeschlossen (22 Bauteile). Berechnet werden 280 tragende Bauteile des Hauptdachs mit allen Stahlbauteilen.

## E1 Tragsystem (ermittelt aus DXF und RF5)

| Merkmal | DXF (SEMA2D, `dxf_sema2d.py`) | RF5 (`Kracmer_Stabmodell_Daten.txt`) | Folgerung |
|---|---|---|---|
| Mittelpfetten | 2 × 12/18, y = 3,38 / 9,45 m, z ≈ 6,10–6,13 m, L = 11,12 / 10,74 m (`DA_01_HO_MAUERBANK_2`, `DA_05_HO_MAUERBANK_2`) | „Mittelpfette Nord/Süd“, Achsabstand zum DXF 0,05 / 0,08 m | Pfettendach mit Mittelpfetten |
| Auflager der Mittelpfetten | 24 HEB-Bauteile (13 Stiele, 9 Riegel, Riegel-Oberkante bis z = 6,32 m) unter der Pfettenebene | 12 Kopplungen „Mittelpfette … auf T-SW/T1/T-SO/T-W/T-NO“ (QS KOPPLUNG, Gelenk am Ende) | Mittelpfetten lotrecht auf Stahlrahmen gelagert |
| Zange / Kehlbalken | 60 Bretter 5/20 bzw. 5/16 auf z ≈ 5,9–6,0 m (Höhe der Mittelpfetten) | 11 Kehlbalken 2 × 5/20 (Ersatz 10/20), beidseitig gelenkig | Zange auf Pfettenebene = Zugband (Pendelstab) |
| First | 38 Bretter auf z ≈ 8,6–8,9 m (Firstzange), Firstlinie z = 8,94 m; keine Firstpfette im Hauptdach | 10 Firstzangen 2 × 5/20, beidseitig gelenkig; 10 Sparren mit Firstgelenk | Sparrenpaare am First gekoppelt; die Firstpfette `DA_03_HO_FIRSTPFETTE` gehört zum Anbau Ost |
| Sparren | 65 × 8/16 Bestand + 12 Laschen 5/16 entlang der Dachneigung | Ersatzquerschnitt 157/183 (8/16 + 2 Laschen 4/20) | Bestandssparren mit Laschen (A1 offen: 4/20 oder 5/20) |
| Gaupen | Statikelemente STAT_xx | GV1–GV3 (Kopf an Mittelpfette), Gaupe, Gaupensparren | eigener Lastweg über Stahl (Soll Haider) |
| Rahmenfüße | Stiele auf z = 3,11 m (Geschoßdecke) | LAG 1: 16 Knoten, u_x,u_y,u_z fest, φ_x,φ_y frei, φ_z fest | gelenkige Rahmenfüße |
| Fußpfette | Mauerbank z ≈ 3,4 m | LAG 6: 55 Knoten, u_x,u_y,u_z fest („verankert“) | trägt Horizontalschub, siehe Prüfhinweis |

Ergebnis E1: Das System ist ein Pfettendach auf Stahlrahmen mit Firstzange, die Zange wirkt als Zugband. Das entspricht dem Soll von Haider (26.11.2026) und der Entscheidung vom 17.11. (Prüfunterlage KS#2616, §3). Ampel 🟢. Bitte durch ID01 bestätigen.

Abgleich DXF ↔ RF5: Beide Modelle haben dasselbe Koordinatensystem, eine Transformation ist nicht nötig. Median der Achsabstände 0,16 m. Stahlrahmen und Mittelpfetten weichen 0,04–0,17 m ab, Sparren 0,12 m (Lage der Ersatzachse).

Prüfhinweise für RUN4 und RUN5, also Modellfehler, kein Systemwechsel:
- Im RF5 sind noch 7 „Wechsel“ enthalten (Annahme 12/16, Achsabstand zum DXF bis 3,1 m). Im Soll und im DXF gibt es keine Wechsel (A3). Herausnehmen oder durch GV ersetzen.
- Die Fußpfette ist als „verankert“ gelagert (u_x, u_y fest). Damit ist der Kehlbalken im RF5 gedrückt (A7), und die Fußpfette erhält 62 % der Last (Prüfunterlage §5). Für das Pfettendach zusätzlich die Variante „Fußpfette horizontal nachgiebig bzw. frei“ rechnen. Maßgebend ist die Einhüllende.
- Bei Fußpfette (Median 2,2 m), Walmschiftern (0,74 m) und einem T1-Stab (2,8 m) weichen die Achsen deutlich ab. Diese Achsen in RUN3 je Stab klären.

## E2 Schneelast (aus Statikdoku `WORD/26_11_29_Kracmer_Dachkonstruktion.docx`, Teil B)

| Größe | Wert | Quelle |
|---|---|---|
| s_k am Boden | 1,00 kN/m² | ÖNORM B 1991-1-3:2022-05, HORA Johannesstraße 11, 288 m (s_25 0,80, s_100 1,30); Wallner Mild „L3 SW Norm 2022“ ✓ |
| μ₁ mit Schneefang, 39,9° / 41,4° | 0,8 | EN 1991-1-3, 5.3.2 (2) |
| s am Dach | 0,80 kN/m² Grundriss | 0,8 × 1,00 |
| je Sparren, e = 0,95 m | 0,76 kN/m | Teil B3 |
| Gaupendach 20,5° | μ = 0,8 → 0,80 kN/m² | EN 1991-1-3, Tab. 5.2 |
| ψ₀ / Lastdauer | 0,5 / kurz | Ort < 1000 m |
| Halbseitiger Schnee | ansetzen | EN 1991-1-3, Bild 5.3 |
| Ungültig | GEOTOOL Dlubal: 1,87 kN/m² (Zone 2-3, Quelle ÖNORM B 1991-1-3:2018-12-01); Zone 3 alt: 2,25; bisherige Annahme 1,40 | RFEM/DLUBAL GEOTOOL LASTEN (alte Schneenorm).png; Teil B1/B2 |
| Kontrolle Lastdatei | LF3 rückgerechnet: s = 0,80 kN/m² (32 Sparren, 0,796–0,804) | `e1_system.py`, Kracmer_Lasten.txt |

Offen (aus der Statikdoku): Schneeüberhang an der Traufe S_e = 0,40 kN/m nicht angesetzt; Verwehung am Knick Gaupe/Hauptdach; Schneefang auf allen Flächen bestätigen; HORA-Ausdruck als PDF fehlt im Akt.

## E3 Berechnungsumfang

- Ausgeschlossen (Anbau Ost): DXF-Gruppen DA_03 und DA_04 (Dachflächen Anbau, x = 12,5–19,7 m, inkl. Firstpfette 16/32), Stütze `DA_00_HO_SÄULE_14` (x = 19,65 m) und die Kehlbohlen `DA_00_HO_KEHLBOHLE`, `_1` (Kehle Anbau/Walm Ost). Zusammen 22 Bauteile.
- Im Umfang: 280 tragende Bauteile des Hauptdachs, darunter alle 24 HEB- und 2 Formrohr-Bauteile (Stahl x ≤ 13,06 m). Walm Ost (DA_02) und die Gratsparren bleiben, weil sie über blau Ost auf T-M/T-SO abtragen.
- Randbedingung: Ob über die Kehle Lasten vom Anbau ins Hauptdach gelangen, ist zu prüfen. Falls ja, als Linienlast am Walm Ost ansetzen.

## E4 Screenshot

`BILDER/Screenshot_RFEM.jpeg` ist das einzige Bildschirmfoto im Usecase-Ordner und zeigt keine Markierungen #1/#2. Laut ID01 ist der Punkt vernachlässigbar, er entfällt. Die Bauteilzuordnung ergibt sich eindeutig aus den Blocknamen auf SEMA2D.
