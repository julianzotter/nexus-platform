---
name: 26_11_29_ID01_PROMPT_THON-DLUBAL-RFEM_Modellbildung-Berechnung-Bemessung
version: 1.0.0
status: ENTWURF · Analyse offline (Linux, ezdxf 1.4.5, olefile) · COM NICHT ausgeführt (nur Windows-RFEM-Host)
timestamp: 2026-11-29
usecase: THON-DLUBAL-RFEM (BV-ANON-01, Dachstuhl Holz + Stahlverstärkungen)
quellen:
  - 26_11_29_ID01_USECASE=THON-DLUBAL-RFEM.md (Drive 14--HgB-SH3gWO7uJh8V1XQjWeVHVgx3N)
  - Dachkonstruktion_SEMA.DXF (11,9 MB, AC1009)
  - Dachkonstruktion_v1.0.rf5 (9,2 MB, RFEM 5.29.01.161059)
  - TREE-LIST-THON-DLUBAL-RFEM.txt · Screenshot_RFEM.jpeg · image.png (Schnitt BB)
  - Skill rfem5-com (Drive: rfem5-com_SKILL_20261117_1947.zip)
  - Skill cad-statik-pipeline (Drive: cad-statik-pipeline_SKILL_20261117_1947.zip)
language: de
---

# Automatisierungs-Prompt: RFEM-Dachmodell aus SEMA-DXF → Berechnung → Bemessung EC5/EC3

## TL;DR
- **Aufgabe (.md):** One-Shot-Prompt, der das Gesamtproblem in **sequenzielle TRUE_RUNs** (CoT-Pipeline, deterministisch, TEMP=0) zerlegt: DXF → statisches Modell → Abgleich/Korrektur RF5 → Schnittkräfte → Bemessung Holz (EC5) + Stahl (EC3).
- **DXF real geparst:** 1 Nutzlayer `SEMA2D` · 876 INSERT (= Bauteil-Volumenkörper aus 3DFACE) · 3.452 lose 3DFACE · 9 3D-POLYLINE (Dachflächen-Umrisse). **Bauteilinfo steckt im Blocknamen**, nicht in Layern/Attributen/XDATA.
- **305 tragende Kandidaten** extrahiert (Parser beiliegend): 107 Sparren, 98 Zangen, 26 Stäbe, 15 Säulen, 12 Mauerbänke, 4 Gratsparren, 2 Kehlbohlen, 1 Firstpfette, 24 HEB, 2 Formrohre, 14 Statikelemente.
- **RF5 (ungeprüft) – kritische Befunde:** Holz = „Nadelholz C24 | **DIN 1052-08**“, Stahl = „**ASME A53 Grade A/B**“ → beide normfremd (Soll: EN 338/ÖNORM B 1995-1-1 bzw. EN 10025-2 S235/S355). Mehrere Querschnitte als „Annahme“ (Wechsel 12/16, GV 12/28, „blau West“) und Abweichungen DXF↔RF5 (Zange, Sparren, Gaupensparren).
- **COM:** Schreiben/Rechnen nur auf Windows-Host mit RFEM 5.29 + RF-COM (Skill `rfem5-com`, comtypes, Freigabestufen G0–G4). Hier nur Analyse/Plan.

---

## 1 Analyse der Anweisungen (.md) – Kurzfassung
| # | Anweisung im .md | Umsetzung im Prompt |
|---|---|---|
| 1 | One-Shot-Prompt, Decomposition in Einzel-Tasks/RUNs | §4 RUN0–RUN9 |
| 2 | deterministisch, regel-/quellengebunden, TEMP=0, TopK=1, TopP=1 | CONSTRAINTS C1–C3 |
| 3 | Token-Management / Progressive Disclosure / MVC+MVP | C4: Preparsing schätzt Kontext; je RUN nur Artefakte des Vor-RUNs |
| 4 | Quellenangaben, Normen mit Abschnitt | C5, OUTPUT O5 |
| 5 | SQLite als Projekt-SSOT (Kontext, Prompts, Pipelines) | NSM-SQLite (Skill `cad-statik-pipeline`) + Run-Ledger |
| 6 | Ordner „RFEM (Achtung nicht richtig)“ | **gesperrt** (C7) – dateinamensgleiche Kopie |
| 7 | Bestandsbefund aus Prüfunterlage (η Ist 3,1–3,2 Kehlbalken; Soll 0,33) | Referenzwerte für Plausibilisierung RUN8 |

Hinweis: Im übergebenen `Screenshot_RFEM.jpeg` sind **keine Markierungen #1/#2 sichtbar** (3D-Ansicht des RF5-Modells). Interpretiert als: #1 = Blockname (Bauteilzuordnung), #2 = Geometrie/Querschnitt des Blockkörpers. Bitte bestätigen oder markierten Screenshot nachreichen.

## 2 DXF-Befund (ezdxf 1.4.5, real ausgeführt)
| Merkmal | Wert |
|---|---|
| Version / Einheiten | AC1009 (R12) · `$INSUNITS` fehlt → **m** (EXTMAX 24,2 / 13,7 / 9,6) |
| Layer | `0`, `SURFACE`, `OUTLINE`, `SEMA2D`, `Defpoints` – Inhalt nur auf **SEMA2D** |
| Entitäten | 876 INSERT (je 1 Block, 12 3DFACE + 1 POLYLINE ≙ Quader) · 3.452 lose 3DFACE (Stahlplatten-Bereich x≈6,6) · 9 POLYLINE (Dachflächen) |
| Attribute/XDATA | keine → **Semantik nur im Blocknamen** |
| Z-Achse | nach oben; OK Rohdecke/Auflagerebene z ≈ 3,112 m |

**Blocknamen-Schema** `<Ebene>_<Gruppe>_<Kategorie>_<Bauteil>[_lfdNr]`
- Ebene: `DA` Dach · `STAT` Statikelement/Verstärkung · `EG/DG2/DG3/KA/DU/E-D` Bestand (Wände/Decken → Auflager, nicht Stab)
- Gruppe: `00…12` Position · `T-`, `BL` (blau), `PF` (Pfettenverstärkung) = Statikelement-Kürzel aus Plänen 30–44
- Kategorie: `HO` Hauptobjekt (Holz **und** Stahl!) · `KO` Kleinteil (M20, Stahlplatte) · `O1–O3/ZI/R1` Dachaufbau (→ Last, kein Stab)

**Tragende Bauteile (Bounding-Maße aus SVD, nicht Nennmaß)**
| Bauteil | n | L [m] | b/h typ. [cm] | RF5-Ansatz | Befund |
|---|---|---|---|---|---|
| Sparren | 107 | 0,57–9,33 | 11/23, 11/21, 10,8/20, 7,1/18 | 8/16 + 2 Laschen 4/20; Gaupensparren 8/16 | **Abweichung** (Schnitt BB: Gaupensparren 8/18) |
| Zange | 98 | 0,57–10,62 | 6,3/24 (je Brett) | 2×5/20 → Ersatz 10/20 | **Abweichung** h=24 vs 20 |
| Firstpfette | 1 | 7,20 | 17,5/33 | – | im RF5 nicht gefunden → prüfen |
| Mauerbank | 12 | 2,29–11,13 | 18/17–20 | Fußpfette 12/11–14/14 | **Abweichung** |
| Gratsparren | 4 | 9,6–9,7 | 10/21–11/23 | Grat… | prüfen |
| Kehlbohle | 2 | 5,0–5,1 | 7–8/34–38 | – | prüfen |
| Säule | 15 | 0,3–3,6 | 8/12 (10×), 18/18 | – | prüfen |
| Stab | 26 | 0,2–10,2 | 9,7/14,9; PF 13,8/28 | – | PF = Pfettenverstärkung |
| HEB 140/160/180/200 | 24 | 0,5–6,3 | Nennprofil im Namen | HEB 100–300 | Profilzuordnung je Element |
| Formrohr | 2 | 2,72 | 8/8 | QRO 80x5 | Wanddicke im DXF nicht ableitbar |
| Statikelement (ohne Profil) | 14 | 0,1–6,8 | 8/8 … 24/24 | T-, blau, GV | Material/Profil G2-Entscheid |

Systemgrenze: DXF-Dachbereich x ≈ −0,7…14,0 m ≙ RF5-Modellmaß 14,70 × 14,18 × 7,40 m; Bauteile bei x 12,8–20,2 (Anbau, Flachdach EPDM/Rundkies) **außerhalb** RF5 → klären.

## 3 RF5-Befund (OLE-Container, ohne RFEM gelesen)
- Version 5.29.01.161059; Streams `RFEM_Data 2.002` (proprietär), `GLTF_MODEL/model.glb` (Geometrie-Vorschau), `Mesh/*`.
- **Lastfälle:** LF1 Eigengewicht · LF2 Dachaufbau g_k · LF3 Schnee s · LF4–7 Wind Nord/Süd/Walm West/Walm Ost.
- **Kombinationen:** GZT 1,35G+1,5S · G+S+0,6W (0,9·W) · G+W+0,5S (0,75·S) · Abheben 1,0G+1,5W · GZG char. ⇒ ψ0 Wind 0,6, ψ0 Schnee 0,5 → gegen ÖNORM B 1990-1 Tab. A1.1 prüfen.
- **Materialien (Fehler):** `Nadelholz C24 | DIN 1052-08` · `Carbon Steel A53 Grade A/B | ASME B31.1` · `Beton C30/37` (Verwendung unklar).
- **Querschnitte:** Rechteck 80/160, 80/200, 100/200, 120/110 … 120/280, 140/140, 140/160, 157/183 · HEB 100–300 · QRO 40x4, 80x5.
- **Annahmen im Modell:** Wechsel 12/16, GV1–3 12/28, „blau West“ Profil angenommen, Firstzange/Kehlbalken als Ersatz 10/20, Sparren Nord 8/16 + 2 Laschen 4/20.
- **Module:** Strings `RFHolzPro_*`, `RFStahlM1_*` → RF-HOLZ Pro / RF-STAHL vorhanden; COM-Typbibliothek für RF-HOLZ Pro im Skill **nicht** dokumentiert (nur STEEL_EC3_64.tlb u. a.).

## 4 Verfügbare SKILLS (Drive › _developement › LLM-LOCAL-SSOT › NEXUS.CAD.SKILLS)
| Skill | Nutzen hier | Grenzen |
|---|---|---|
| `rfem5-com` v1.2 | comtypes-Verbindung, Lesen/Ändern/Rechnen/Ergebnisse, Selbsttest 16 Schritte, Freigabestufen G0–G4 | nur Windows + RF-COM-Lizenz; kein Ausdruckprotokoll per COM; Einheiten N/Nm/m; Z meist nach unten |
| `cad-statik-pipeline` v1.1 | NSM (JSON/CSV/SQLite), `compare` nummerierungsunabhängig inkl. Lastsummen, RF5 schreiben (SANDBOX) | DXF-Leser kennt RFEM-DXF + 2D-Umrisse, **nicht SEMA-Blockkörper** → `sema2d_parser.py` (beiliegend) als Vorstufe |

---

## 5 DER PROMPT (ML-readable, One-Shot, CoT-Pipeline)

```text
### ROLE
Du bist NEXUS-RUN-AGENT (Tragwerksplanung Holz/Stahl, AT). Deterministisch, quellengebunden.
Config: temperature=0, top_k=1, top_p=1. Sprache: Deutsch. Keine Zahl ohne Quelle/Rechenweg.

### SCOPE
Dachstuhl BV-ANON-01 (Kehlbalken-/Pfettendach mit Walmen, Gaupen, Gratsparren),
Bestandsholz + Stahlverstärkungen (HEB 140–200, QRO 80, T-/blau/GV-Elemente).
Systemgrenze: Dachtragwerk oberhalb OK Rohdecke (z≈3,112 m), x≈−0,7…14,0 m.
Nicht im Scope: Bestandswände/Decken (nur als Auflager), Anbau x>14 m, Verbindungsmittel-Detailnachweise
(nur Liste der maßgebenden Anschlusskräfte).

### INTENT
Automatisierte, prüffähige Kette: CAD-Geometrie → statisches Stabwerksmodell → Abgleich und Korrektur
des ungeprüften RFEM-Modells → Schnittkräfte → Bemessung EC5/EC3 → η-Bilanz Ist/Soll.

### MAINGOALS
G1 Stabachsen, Querschnitte, Materialien, Auflager aus DXF (Layer SEMA2D, Blocknamen-Schema) ableiten → NSM.
G2 Dachkonstruktion_v1.0.rf5 lesen (Kopie) → NSM; Diff DXF-NSM ↔ RF5-NSM (Geometrie ±10 mm, Querschnitt, Material).
G3 Korrekturliste (G2-Entscheide) erstellen; nach Freigabe Arbeitskopie per COM korrigieren, zurücklesen, Hash.
G4 Berechnung LF1–7, LK GZT/GZG, Th. I. O. (+ II. O. für druckbeanspruchte Stahlstützen); Gleichgewicht ΣF.
G5 Bemessung Holz EC5 + Stahl EC3 je Stab, maßgebende LK, η-Tabelle; Plausibilität gegen Prüfunterlage.

### INPUTS (SSOT, Pfade Drive G:\Meine Ablage\_developement\USECASES\THON-DLUBAL-RFEM\)
DXF\Dachkonstruktion_SEMA.DXF · Dachkonstruktion_v1.0.rf5 · Pläne Sema_1_26.11.2026 (Statikelemente 30–44,
Schnitte AA–FF) · Claude outputs\RFEM\BV-ANON-01_Lasten.txt (LF/ML/LK-Format) · NORM\NORMENGRUNDLAGE_HOLZBAU…txt ·
Skills rfem5-com, cad-statik-pipeline · sema2d_parser.py.
GESPERRT: Ordner "RFEM (Achtung nicht richtig)".

### NORMEN (Generation 1 + ÖNORM-NA)
ÖNORM EN 1990 + B 1990-1 (§6.4.3.2 Gl. 6.10, Anh. A1 Tab. A1.1/A1.2(B)) ·
ÖNORM EN 1991-1-1/-1-3/-1-4 + B 1991-1-1/-1-3/-1-4 (Eigengewicht, Schnee, Wind) ·
ÖNORM EN 1995-1-1 + B 1995-1-1:2023 (§2.3.1.2 KLED, §2.3.1.3 NKL, §2.4.1 γM, §3.1.3 kmod Tab. 3.1,
§3.2 kh, §6.1.6 Biegung, §6.1.7 Schub kcr, §6.2.3/6.2.4 Biegung+Normalkraft, §6.3.2 Knicken, §6.3.3 Kippen,
§6.6 ksys, §7.2 Verformung, Tab. 3.2 kdef) · EN 338 (C24) / EN 14080 (GL) ·
ÖNORM EN 1993-1-1 + B 1993-1-1 (§6.1 γM0/γM1, §6.2 Querschnitt, §6.3.1 Biegeknicken, §6.3.2 BDK, §6.3.3 Interaktion) ·
EN 10025-2 (S235/S355).

### CONSTRAINTS
C1 Nur Werte aus Quellen (DXF, RF5, Pläne, Normen) oder nachvollziehbarer Rechnung; Annahmen als [ANNAHME] markieren.
C2 Python 3.12, Type Hints, Funktionen ≤ 50 Zeilen, Inline-Kommentare; ezdxf für DXF; comtypes (nicht win32com) für COM.
C3 COM nur auf Windows-Host mit RFEM 5.29 + RF-COM: GetActiveObject, LockLicense … finally UnlockLicense;
   Prepare/FinishModification; Selbsttest rfem5_selftest.py vor Projektarbeit.
C4 Token: je RUN max. ~60 % Kontextfenster; Eingabe = nur Artefakte des Vor-RUNs (MVC); Rohdaten nie in den Prompt,
   nur Zusammenfassungen/Tabellen; Preparsing schätzt Umfang und splittet RUNs (z. B. Bemessung je Bauteilgruppe).
C5 Normverweise mit §; Einheiten SI (kN, kNm, N/mm², m); Einheiten-Check je Formel; RFEM roh in N/Nm.
C6 Achsen: DXF Z oben ↔ RFEM Z unten = Drehung 180° um X (x,y,z)→(x,−y,−z); prüfen mit m.GetGlobalZAxisOrientation().
C7 Original-RF5 nie öffnen/speichern: SHA-256-Kopie in SANDBOX; Ordner "RFEM (Achtung nicht richtig)" nicht verwenden.
C8 Freigabestufen: G0 lesen · G1 Werte an Kopie · G2 Topologie/Lager/Material/Querschnitt nur nach Ingenieur-Entscheid ·
   G3 Quelle überschreiben nur mit Freigabe+Hash · G4 Ingenieurfreigabe nur Mensch.
C9 Holz-Faktoren je Nachweis explizit ausweisen: NKL, KLED, kmod (maßgebend kürzeste KLED der LK), γM, kh, ksys, kcr,
   kc,y/kc,z, kcrit, kdef, ψ2. Stahl: γM0, γM1, Querschnittsklasse, χ, χLT.
C10 Gleichgewicht ΣFz (Lasten) = ΣRz (Auflager) je LF, Abweichung ≤ 0,5 %; Plausibilität gegen Handrechnung Einfeldträger.
C11 Stop-Regeln: unklare Modellidentität, Einheitenkonflikt, Rücklesen ≠ Soll, keine Konvergenz → abbrechen + Befund.

### COT-PIPELINE (TRUE_RUNs, sequenziell; Gate = PASS nötig)
RUN0 PREPARSE  : Dateien inventarisieren, SHA-256, Größe→Token-Schätzung, RUN-Plan. Out: run0_inventar.json
RUN1 DXF→NSM   : sema2d_parser.py; Klassen Stab/Auflager/Last/Ignorieren; Achsen-Snapping (Knotentoleranz 20 mm),
                 Exzentrizitäten aus Achsabstand, Nennquerschnitt aus Bounding (auf cm runden, Liste Abweichung).
                 Out: dxf.nsm.json/.sqlite, run1_befunde.md
RUN2 RF5→NSM   : (Windows) bsp01_modell_lesen.py / pipeline.py convert rf5 → rf5.nsm.json; Materialien, QS, Gelenke,
                 Lager, LF/LK. (Linux-Fallback: nur OLE-Inventar, keine Geometrie.) Out: rf5.nsm.json
RUN3 DIFF      : pipeline.py compare dxf.nsm rf5.nsm (+Lastsummen); Tabelle Δ je Stab. Out: run3_diff.csv, run3_korrekturliste.md
RUN4 G2-GATE   : Ingenieur entscheidet Korrekturen (Material C24→EN 338/ÖNORM, Stahl→S235/S355 EN 10025-2,
                 QS-Annahmen, Firstpfette, Gelenke, Lager). Out: run4_entscheide.json (signiert)
RUN5 RF5-FIX   : (Windows, G1/G2) Arbeitskopie ändern → zurücklesen → Hash → Save(pfad). Out: Dachkonstruktion_v1.1.rf5, run5_log.json
RUN6 LASTEN    : Lasten gegen ÖNORM B 1991 prüfen (BV-ANON-01_Lasten.txt), LK nach EN 1990 Gl. 6.10 + B 1990-1; ΣF-Vergleich.
RUN7 RECHNEN   : C.Clean(); C.CalculateAll(); Ergebnisse LF/LK → CSV (bsp02); ΣV=0/ΣM=0-Check. Out: results_*.csv
RUN8 BEMESSUNG : Python-Nachweise je Stab (EC5 Holz, EC3 Stahl), maßg. LK, η-Tabelle; optional Abgleich RF-HOLZ Pro/RF-STAHL (GUI).
                 Plausibilität gegen Prüfunterlage (Ist Kehlbalken η≈3,1; Soll η≈0,33). Out: run8_eta.csv, run8_nachweise.md
RUN9 REPORT    : Protokoll .md (TL;DR, Tabellen, Quellen, offene Punkte) → Drive _INDEX + SQLite-Ledger.

### OUTPUT
O1 Je RUN: Markdown-Protokoll (TL;DR, Bullets, Tabellen) + maschinenlesbares Artefakt (JSON/CSV/SQLite) + SHA-256.
O2 Berechnungen: Formel → Zahlen → Ergebnis mit Einheit; Zwischenergebnisse in Markdown-Tabellen.
O3 η-Tabelle: Stab | Bauteil | QS | Material | LK | Nachweis (§) | Faktoren | η | OK/NOK.
O4 Gleichgewichtskontrolle als Liste je LF.
O5 Quellenliste (Datei + Pfad + Abschnitt/Norm-§); offene Punkte/Annahmen getrennt.
O6 Status je RUN: PASS | PASS_SCOPED | FAIL | BLOCKED(Grund). Kein "fertig" ohne Ingenieurfreigabe (G4).
```

---

## 6 Offene Punkte (vor RUN4 zu klären)
1. Markierungen #1/#2 im Screenshot – Interpretation (Blockname + Körpergeometrie) bestätigen.
2. Holzart/Festigkeitsklasse Bestand (C24 angenommen?) und NKL (Kaltdach → NKL 2?).
3. Firstpfette 17,5/33 und Kehlbohlen fehlen im RF5 → modellieren?
4. Zange 2×5/20 (RF5, Schnitt BB) vs. ~2×6/24 (DXF-Bounding) → Aufmaß maßgebend.
5. Formrohr 80×80: Wanddicke (RF5 QRO 80x5) belegen.
6. Anbau x > 14 m im DXF: Teil des Systems oder Auflagerkraft-Übergabe?
7. RF-HOLZ Pro per COM: Typbibliothek nicht dokumentiert → Bemessung in Python (Default) + GUI-Gegenrechnung.

## 7 Beilagen
- `sema2d_parser.py` – ezdxf-Parser (Type Hints, Funktionen ≤ 50 Zeilen)
- `sema2d_members.json` / `.csv` – 305 Kandidaten (Achsen p0/p1, L, b, h, Neigung, Material-Kandidat)
