---
name: STATUSREPORT_THON-DLUBAL-RFEM
description: "Statusreport zum ID01-Auftrag USECASE THON-DLUBAL-RFEM: Preparsing, DXF-Parse (ezdxf/SEMA2D), RF5-Inventar, Befunde, offene Punkte"
version: 0.1.0
status: IN_PROGRESS
timestamp: "2026-12-01T17:50:00+01:00"
agent_id: UNREGISTERED (Antigravity-Agent, Claude Opus 5.5)
runtime: "Antigravity, Windows, lokales Drive-Mount G:, Python 3.12.10, ezdxf 1.4.4, olefile"
bezug: _INDEX/26_12_01_1750_ARBEITSPLAN_THON-DLUBAL-RFEM_v0.1.md
persistence: WRITTEN / Readback+SHA-256 siehe §7
language: de
---
# STATUSREPORT · THON-DLUBAL-RFEM · 2026-12-01 17:50

TL;DR
- RUN0–RUN2 erledigt (ohne RFEM-COM). Parser `dxf_sema2d.py` läuft (876 Blöcke, 302 tragend).
- Kritisch: `RFEM/Dachkonstruktion_v1.0.rf5` ist byte-identisch mit `Kracmer_Stabmodell.rf5` im gesperrten Ordner „RFEM (Achtung nicht richtig)“.
- Zwei Aussagen des Claude-Laufs vom 29.11. korrigiert: Zangen sind 5/20 bzw. 5/16 (nicht ≈ 6/24); Firstpfette fehlt nicht im Hauptdach, sie gehört zum Anbau Ost.

Ampel: RUN0 🟢 · RUN1 🟢 · RUN2 🟡 (ohne COM) · RUN3–RUN10 ⚪ offen

## 1 Quellenlage (RUN0)

- TREE-LIST bildet nur `Dachkonstruktion Kracmer/` und `DROPBOX-DATEN/` ab. Zusätzlich vorhanden, nicht im Tree: `DXF/`, `NORM/`, `RFEM/`, `WORD/`, `BILDER/`, `TEAMS/` (MP4 1,08 GB), `CHAT-EXPORT/`, `SOUL.md/`, `BESTELLSCHEIN/`, `ZIP-Archiv_DROPBOX-DATEN/`.
- `NORM/…DRIVE-LINKS…txt` enthält nur Drive-Links (Volltexte nicht lokal gelesen).
- `BILDER/Screenshot_RFEM.jpeg`: RFEM-3D-Ansicht ohne sichtbare Markierungen #1/#2 → E4 offen.

## 2 DXF (RUN1) – `DXF/Dachkonstruktion_SEMA.DXF`

| Befund | Wert |
|---|---|
| Format / Einheit | AC1009 (R12), Meter |
| Layer | 0, SURFACE, OUTLINE, SEMA2D, Defpoints; Inhalt nur auf SEMA2D |
| Entitäten SEMA2D | 876 INSERT (alle Einfügepunkt 0/0/0, Maßstab 1, Drehung 0), 3452 3DFACE, 9 lose 3D-Polylinien |
| Bauteil-Info | nur im Blocknamen `EBENE_GRUPPE_KATEGORIE_BAUTEIL[_PROFIL][_INDEX]`; keine ATTRIBs; XDATA vorhanden, Inhalt noch nicht ausgewertet |
| Tragend (DA/STAT, Kat. HO) | 302: Sparren 95, Zange/Kehlbalken-Bretter 93, Laschen 12, Zange 8/20 5, Stab 26, Stahl HEB 24, Säulen 15, Fußpfette/Mauerbank 12, Statikelement 11, Gratsparren 4, Kehlbohle 2, Formrohr 2, Firstpfette 1 |
| Querschnitte | 269 von 302 exakt über parallele Seitenflächen (unabhängig von schrägen Endschnitten), Rest OBB |
| Sparren | 65 × 8/16 (Bestand), 18 × 10/20, 11 × 8/18 (Gaupe), Einzelstücke |
| Zangen-Bretter | 69 × 5/20, 24 × 5/16 (L bis 10,6 m), 12 Laschen 5/16 entlang Dachneigung |
| Stahl | HEB 140 (7), 160 (11), 180 (5), 200 (1); `STAT_02_HO_HEB_180_1`: Geometrie 280 × 180 mm passt nicht zum Namen; RF5 führt 1 × HEB 280 (L 6,26 m, DXF 6,33 m) → prüfen |
| Firstpfette | `DA_03_HO_FIRSTPFETTE` 16/32, L 7,20 m, z ≈ 5,06 m, x ≈ 12,5–19,7 m (Anbau Ost) |

Korrekturen zum Lauf 29.11.: „305 tragende Bauteile“ → 302 (Laschen/Bretter getrennt klassifiziert); „Zangen ≈ 6/24“ war ein Artefakt der Hüllquader-Methode (schräge Endschnitte) → tatsächlich 5/20 und 5/16, deckungsgleich mit RF5 „2 × 5/20“.

## 3 RF5 (RUN2) – `RFEM/Dachkonstruktion_v1.0.rf5`

| Befund | Wert / Beleg |
|---|---|
| Identität (SHA-256, Präfix) | AAA873EAF624EEDD = `Claude outputs/RFEM/Kracmer_Stabmodell.rf5` = `RFEM (Achtung nicht richtig)/Kracmer_Stabmodell.rf5` |
| Gesperrter Ordner | Alle verglichenen Dateien (Dachstuhl_berechnet.rf5, Lasten.txt, Import.bas) byte-identisch mit `Claude outputs/RFEM/` → beide Ordner nur Referenz (C2) |
| Programm | RFEM 5.29.01.161059, Modellabmessung 14,700 × 14,180 × 7,401 m, Autor „Mathias T“ (General Info) |
| Container | OLE: RFEM_Data 2.002 (894 kB), GLTF_MODEL/model.glb, Mesh/* |
| Stäbe / Knoten / Lager | 194 / 412 / 6 Lagergruppen (glTF-Namen + Kracmer_Stabmodell_Daten.txt) |
| Material | „Nadelholz C24“ NormID **DIN 1052-08**; Zeichenkette „ASME B31.1-2010“ und „Beton C30/37 EN 1992-1-1“ im Datenstrom; Zuordnung Stahl ohne COM nicht verifiziert |
| Querschnitte | 22, Stahl als „(ohne Norm)“; QS 22 „KOPPLUNG“ = HEB 300 als Ersatzkopplung |
| Ersatzquerschnitte | Sparren + 2 Laschen 4/20 → Rechteck 157/183; Kehlbalken/Firstzange 2 × 5/20 → 10/20; Annahmen 12/16, 12/12, 12/28 im Stabtext |
| Firstausbildung | Firstzange 2 × 5/20 (Stäbe 83, 95, 107 …) entspricht Entscheidung 17.11. „Firstzange, keine Firstpfette“ |
| Ursache Material | Import.bas fällt bei nicht gefundenem Bibliothekseintrag auf beliebigen Eintrag mit „C24“/„235“ zurück |

## 4 Lasten (Vorprüfung RUN6/7) – `Kracmer_Lasten.txt`

- 6 LF (LF2 g_k, LF3 Schnee, LF4–7 Wind) + LF1 Eigengewicht; 864 Stablinienlasten auf 99 Stäben (Nr. 42–191); 14 LK.
- Beiwerte plausibel zu EN 1990 / B 1990-1: γ_G 1,35 / γ_G,inf 1,0, γ_Q 1,5, ψ0,S 0,5, ψ0,W 0,6.
- Lastgrößen hängen an E2 (s_k 1,00 vs. 2,25 kN/m², Wind, Deckung) – noch nicht freigegeben.

## 5 Offen / blockiert

| Punkt | Grund | Bedarf |
|---|---|---|
| COM Lesen/Schreiben (RUN5, RUN8) | RFEM 5.29 + RF-COM nur am Arbeitsplatz-PC | Lauf am PC mit Skill `rfem5-com` |
| Koordinatenabgleich (RUN3) | DXF reicht bis x ≈ 20 m (inkl. Anbau Ost), RF5 14,7 m | Transformation per Stahlstützen/HEB-Paarung |
| XDATA-Auswertung | noch nicht gelesen | RUN1 v0.2 |
| E1–E4 | Ingenieurentscheidungen | ID01 / Prüfer |
| Handbuch, SKILLs, SQLite-SSOT, Teams-Vorlage | Reihenfolge laut Arbeitsplan | RUN10 |

## 6 Nächste Schritte

1. RUN3: Transformation DXF→RF5, Topologie, Abweichungsliste je Stab.
2. Entscheidungen E1–E4 einholen (Gate G1/G2).
3. RUN5 am RFEM-PC: Material auf EN 338 / EN 10025-2, Querschnitte, Lager.

## 7 Artefakte und Prüfsummen (SHA-256)

| Datei | SHA-256 |
|---|---|
| _INDEX/pipeline/dxf_sema2d.py | D7733594E3BEFDF4EAE1586BDAF441B5F639032C3A1C7C1A41F02305611D8F3D |
| _INDEX/pipeline/out/sema2d_members.csv | 0FDE73C0465BA5BBEC5D911860766487F1409B0BEE0EE2C02BD8DE85DA542A73 |
| _INDEX/pipeline/out/sema2d_summary.json | 6D7747B9BA1899A8A707EFB468D51B855251F555FFB31B3ED12BA36357DA323C |
| DXF/Dachkonstruktion_SEMA.DXF | 9A1E9CA2A688B32E… (Präfix) |
| RFEM/Dachkonstruktion_v1.0.rf5 | AAA873EAF624EEDD… (Präfix) |
