---
titel: Vorstatik Eibengasse – Bauplatz I (ÖSW/ss|plus) und Bauplatz L1 (BWM/immo360)
version: 0.1
datum: 2026-12-27
autor: ID06 (Claude)
status: ENTWURF – Vorbemessung, nicht prüfstatisch freigegeben; Review durch ID01/Prüfer offen
rechenkern: usecases/EIBENGASSE_VORSTATIK (Python, deterministisch; results.json)
---

# Vorstatik Eibengasse

## TL;DR
- **Bpl I vertikal OK:** Hoftrakt CLT 160 / BSH 360/360 / Stützen GL24h ausreichend (η ≤ 0,86); Straßentrakt FT-Decke + Pilz 1,10×1,40 durchstanzsicher (η 0,51).
- **Bpl I horizontal = Hauptrisiko:** Erdbeben F_b ≈ 1 430 kN (Hoftrakt) bzw. 2 300 kN (Straßentrakt) statt 85–120 kN im Bericht 04/2026; maßgebend vor Wind.
- **Folge Bpl I:** Hoftrakt braucht ≈ 18 m CLT-Schubwand je Richtung bei 80 kN/m (36 m bei 40 kN/m); Straßentrakt ≈ 22 m STB-Wand 14 cm je Richtung.
- **Bpl I Randbalken 24/33 mit Balkonlast: Torsion FAIL** (Interaktion 2,21); erst 30/50 (0,96) bzw. 35/50 (0,76) OK, oder Balkon thermisch getrennt/selbsttragend.
- **Bpl I R90-Stütze 24/48:** knapp OK (μfi 0,305 ≤ 0,32); keine Reserve für Lasterhöhung.
- **Bpl I FT-Decke 14 cm:** Biegeschlankheit nur bei ρ ≤ ~0,35 % eingehalten; Dicke 14/16 cm in Unterlagen widersprüchlich (K3) → 16 cm empfohlen.
- **L1 (EG + 9 OG, H ≈ 31 m) im System 04/2026 nicht nachweisbar:** Gurtstreifen 80/27 η 2,02; Innenstütze 24/72 C40 η 1,42; Decke 13 cm l/d 63 statt ≤ 31.
- **L1 Variante bis PASS:** Gurtstreifen 80/40 (η 0,83, Bügel 28 cm²/m), Innenstütze 40/80 C50/60 (η 0,68, R90 OK); Deckenfeld 8,16 m braucht d ≈ 265 mm → Spannbeton-Hohldiele oder Flachdecke mit Pilz.
- **L1 Alternative Flachdecke:** Pilz D 2,0 m / h 35 cm durchstanzsicher (η 0,71, außen mit Bewehrung); V_Ed je Decke 680 kN – Verifikation 05/2026 rechnete fälschlich mit kumulierter Stützenlast (4 417 kN).
- **L1 Aussteifung:** F_b ≈ 3 430 kN, M₀ ≈ 74 200 kNm → 2 Wände 25 cm × 4 m je Richtung reichen nicht; ≥ 4 (ρw 0,25 %) bzw. 3 (ρw 0,40 %) je Richtung.
- **Offen/unbelegt:** Bodengutachten (Baugrundklasse B angenommen), v_b,0 = 27 m/s, a_g 0,80 m/s² nicht standortgenau, L1-Geometrie nicht gegen DWG 25.11. geprüft, Garagenraster-Abfangung L1.
- **Nächste Schritte:** Aussteifungskonzept beider Bauplätze festlegen, Bodengutachten anfordern, L1-Systementscheid (Gurtstreifen hoch vs. Flachdecke Pilz), danach FE-Modell (RFEM) für Einreichstatik.

## 1 Grundlagen und Bestand
| Bauplatz | Vorhandene Unterlagen (geprüft) | Stand Statik |
|---|---|---|
| I (ÖSW, ss\|plus) | Tragwerksbeschreibung 04/2026; Pläne BTS/BTH 24.11.2026; Statikvertrag 22.10.2026 (Einreichung 03/2027); Besprechung 17.12.2026; Tragwerksaudit + Vorbemessung 03.12.2026 (ENTWURF, offen K1–K3, H1, H4) | Vorbemessung vorhanden, Horizontal- und Detailpunkte offen → hier ergänzt |
| L1 (BWM, immo360) | Technischer Bericht v3.0 04/2026; Statik-Verifikation v1 05/2026 (FAIL); Grundrissmappe 25.11.2026 (UG + EG + OG1–OG9) | System 04/2026 für 8 OG bemessen, jetzt 10 Decken → Neurechnung hier |

- Termine Bpl I (Besprechung 17.12.): Abgabe digital 21.01.2027 12:00, Modell 23.02.2027, Präsentation 11.03.2027; Bauteilkatalog gefordert.
- Normen: ÖNORM EN 1990/B 1990-1, EN 1991-1-1, ÖNORM B 1991-1-4, EN 1992-1-1/-1-2, EN 1995-1-1, ÖNORM EN 1998-1/B 1998-1 (jeweils mit NA; NA-Werte siehe §8).

## 2 Einwirkungen
| Größe | Formel | Wert | Quelle |
|---|---|---|---|
| Wohnnutzung | q_k | 2,0 kN/m² + 0,8 Trennwandzuschlag | EN 1991-1-1 Tab. 6.2, §6.3.1.2(8) |
| Bemessungslast | q_Ed = 1,35 g_k + 1,5 q_k | je Bauteil s. §3–5 | EN 1990 Gl. 6.10 |
| Wind Basis | q_b0 = ½ ρ v_b0² = 0,5·1,25·27,0² | 0,456 kN/m² | ÖNORM B 1991-1-4; **v_b0 unbelegt** |
| Böengeschwindigkeitsdruck | q_p(z) = 1,75 q_b0 (z/10)^0,29 (GK III) | 0,84 (BTH), 0,95 (BTS) kN/m² | ÖNORM B 1991-1-4 Tab. |
| Erdbeben | a_g = 0,80 m/s², γ_I = 1,0, Baugrund B (S 1,2; T_B 0,15; T_C 0,5), q = 1,5 (DCL) | S_d,Plateau = a_g S 2,5/q = 1,60 m/s² | EN 1998-1 §3.2.2.5; ÖNORM B 1998-1 Anh. A (Wien) |
| Ersatzkraft | F_b = S_d(T₁) · W/g · λ; T₁ = 0,05 H^0,75 | s. §3–5 | EN 1998-1 §4.3.3.2 |

## 3 Bauplatz I – Hoftrakt (BTH, Holzskelett, 4 Geschoße, h 2,88 m, Raster 3,90 m)
| Nachweis | Ansatz | Ergebnis | η | Status |
|---|---|---|---|---|
| CLT 160 Decke (5s) | γ-Verfahren, EI_eff = 3 167 kNm²/m, q_Ed 9,40 kN/m² | σ_m / f_m,d | 0,31 | PASS |
| CLT Rollschub | τ_R / f_R,d | – | 0,26 | PASS |
| CLT Schwingung | f₁ = 9,28 Hz ≥ 8 Hz | – | – | PASS |
| Unterzug BSH 360/360 GL24h | Durchlaufträger l = 3,84 m; M_Ed 85,8 kNm; V_Ed 111,7 kN; ΣV = 0 ✓ | Biegung / Schub (k_cr 0,67) | 0,68 / 0,86 | PASS |
| Stütze GL24h 360/360 | A_trib 22,5 m², N_Ed 1 250 kN, Knicken EC5 §6.3.2 | – | 0,64 | PASS |
| Pfahlkopflast Innenstütze | N_k ≈ 895 kN | – | – | Eingang Pfahlbemessung |
| Erdbeben | W 10 302 kN; T₁ 0,31 s (Plateau); F_b 1 428 kN; M₀ 13 844 kNm | F_b/W 0,139 | – | maßgebend |
| Wind | quer 550 kN (×1,5 = 825), längs 63 kN | – | – | < Erdbeben |
| Aussteifung CLT-Wände | L_erf = F_b / v_Rd | 35,7 m @ 40 kN/m; 17,9 m @ 80 kN/m je Richtung | – | **Konzept nötig** |

- K1 aus Audit (IW-01: γ_M 0,9 statt 1,25, Stabilität 93 %) bleibt offen → Nachrechnung mit Herstellerwerten (CLT-Tool) erforderlich.
- Wandlänge 18–36 m je Richtung entspricht großem Teil der Wohnungstrennwände → Verankerung (Zugdübel/Holdowns) und Deckenscheiben-Anschluss sind kostenrelevant.

## 4 Bauplatz I – Straßentrakt (BTS, STB-Fertigteil, EG + 5, Raster 3,70 m)
| Nachweis | Ansatz | Ergebnis | η | Status |
|---|---|---|---|---|
| Decke | q_Ed 11,29 kN/m²; V je Stütze 178 kN | – | – | – |
| Durchstanzen im Pilz (u₁) | v_Ed 0,35 / v_Rd,c 0,69 N/mm²; β 1,15 | EC2 §6.4.4 | 0,51 | PASS |
| Durchstanzen Pilzrand | v_Ed 0,29 / 0,69 | – | 0,42 | PASS |
| Biegeschlankheit 14 cm (d 110) | l/d = 33,6; Grenzwert K 1,2: 47,0 (ρ 0,3 %), 31,4 (0,4 %), 24,6 (0,5 %) | EC2 §7.4.2 Gl. 7.16 | – | PASS nur ρ ≤ ~0,35 % |
| FT-Stütze 24/48 EG (kalt) | N_Ed 1 094 kN; N_Rd 2 509 kN (ρ_s 1 %) | – | 0,44 | PASS |
| FT-Stütze R90 | μ_fi = 0,7·0,44 = 0,305 ≤ 0,32 (b = 240 mm) | EN 1992-1-2 Tab. 5.2a | 0,95 | PASS knapp |
| Randbalken 24/33 + Balkon (a 2,0 m) | q 54,1 kN/m; M_Ed 74,1 kNm; Bügel 9,8 cm²/m | Biegung | 0,76 | PASS |
| Randbalken Torsion | T_Ed 52,2 kNm/Feld, Hohlkasten EC2 §6.3.2 | Interaktion T+V | 2,21 | **FAIL** |
| Alternativen Torsion | 30/45: 1,10 · 30/50: 0,96 · 35/50: 0,76 · 40/50: 0,63 | – | – | ab 30/50 PASS |
| Erdbeben | W 16 628 kN; T₁ 0,43 s; F_b 2 305 kN; M₀ 30 157 kNm | – | – | maßgebend |
| Wind | 378 kN je Richtung (×1,5 = 567) | – | – | < Erdbeben |
| Aussteifung STB-Wand 14 cm | V_Rd,s = ρ_w t f_yd z = 107 kN/m (ρ_w 0,20 %) | L_erf 21,5 m je Richtung | – | **Konzept nötig** |
| Bodenplatte 45 cm | N_Ed 1 272 kN; σ 81 kPa; Rundschnitt a = 1,5 d | EC2 §6.4.4(2) | 0,94 | PASS (ρ 0,5 %) |

- Empfehlung Randbalken: Balkone mit eigener Lagerung (Stahlleichtbau wie Hoftrakt) oder thermisch getrennte Kragplattenanschlüsse in die Decke; sonst Randbalken ≥ 30/50.
- Aussage „a_g < 1,0 ⇒ 14 cm Wände reichen“ (Bericht 04/2026) ist **unbelegt** und rechnerisch nicht haltbar.

## 5 Bauplatz L1 (Punkthaus 20,4 × 20,4 m, UG + EG + OG1–OG9, Raster 6,12/8,16/6,12)
| Nachweis | Ansatz | Basis 04/2026 | η | Variante | η | Status |
|---|---|---|---|---|---|---|
| Decke 3-Feld zwischen Gurtstreifen | q_Ed 12,12 kN/m²; R_innen 97 kN/m; ΣV ✓ | d 130: l/d 62,8 ≤ 30,8 | 2,04 | d_erf ≈ 265 mm | – | **FAIL** → Hohldiele/Flachdecke |
| Gurtstreifen Biegung | M_Stütz −526 kNm; M_Feld 306 kNm | 80/27 C40/50: μ 0,60 > 0,296 | 2,02 | 80/40: μ 0,245; A_s 37,9 cm² | 0,83 | Variante PASS |
| Gurtstreifen Querkraft | V_Ed 408 / 422 kN | V_Rd,max 905 | 0,45 | V_Rd,max 1 439; a_sw 28 cm²/m | 0,29 | PASS mit Bügeln |
| Innenstütze EG | N_Ed ≈ 7 920–8 200 kN (9 Decken + Dach) | 24/72 C40/50: N_Rd 5 570 | 1,42 | 40/80 C50/60: N_Rd 12 128 | 0,68 | Variante PASS |
| Innenstütze R90 | μ_fi Tab. 5.2a | 1,00 > 0,32 | 3,11 | 0,47 ≤ 0,70 | 0,68 | Variante PASS |
| Alternative Stütze | – | – | – | 50/50 C50/60 | 0,87 | PASS |
| Flachdecke mit Pilz (Alternative) | V_Ed je Decke 680 kN; Pilz D 2,0 m / h 35 cm | – | – | u₁: 0,71; außen 1,10 → Durchstanzbewehrung | 0,73 | PASS mit Bewehrung |
| Erdbeben | W 32 515 kN; T₁ 0,66 s; S_d 1,22 m/s²; F_b 3 433 kN; M₀ 74 172 kNm | Baugrund C: 3 948 kN | – | – | – | maßgebend |
| Wind | q_p(31,5 m); F 826 kN (×1,5 = 1 238) | – | – | – | – | < Erdbeben |
| Kernwände 25 cm × 4 m | V_Rd,s 957 kN/Wand (ρ_w 0,25 %) | 2 je Richtung = 1 913 kN | 1,79 | ≥ 4 je Richtung (oder 3 bei ρ_w 0,40 %) | ≤ 1,0 | **Konzept nötig** |
| Pfahllast Innenstütze | N_k ≈ 5 860 kN | – | – | – | – | Eingang Pfahlrost |

- Ursache FAIL: System 04/2026 wurde für 8 OG bemessen; Pläne 25.11. zeigen EG + 9 OG → Lasten +25 %. Zusätzlich waren 80/27 und N_Rd 7 400 kN schon für 8 OG nicht plausibel.
- Hochhausgrenze/Fluchtniveau > 22 m → OIB-RL 2 (2023) Gebäudeklasse/Hochhausbestimmungen prüfen (R90 Annahme, ggf. höher).
- Abfangung Turmstützen im Garagenraster (UG, 107 Stellplätze) nicht untersucht – offen.

## 6 Gleichgewichtskontrollen
- Durchlaufträger (BTH-Unterzug, BTS-Randbalken, L1-Deckenstreifen, L1-Gurtstreifen): ΣV = Σ R − q Σl = 0 ✓ (automatischer Check `check_sumV`).
- Testfall Zweifeldträger l = 4 m, q = 10 kN/m: M_B = −ql²/8 = −20 kNm ✓, R_B = 1,25 ql = 50 kN ✓, ΣR = 80 kN ✓.
- Erdbeben: Σ F_i = F_b (Verteilung nach z_i m_i, EN 1998-1 Gl. 4.11) ✓.

## 7 Plausibilität
- F_b/W = 0,14 (Plateau) bzw. 0,11 (L1) entspricht a_g S 2,5/q/g · λ = 0,8·1,2·2,5/1,5/9,81·0,85 = 0,139 ✓.
- L1-Stützenlast ≈ 10 Decken × 8,16² m² × 12,1 kN/m² ≈ 8 100 kN ✓ (Gurtstreifen-Auflager 800–830 kN je Decke).
- Hoftrakt-Werte decken sich mit Vorbemessung 03.12. (CLT η 0,31, f₁ 9,3 Hz) ✓.

## 8 Annahmen, Unbelegtes (UNBELEGT)
- Baugrundklasse B, Bodenkennwerte, Pfahltragfähigkeit – kein Bodengutachten gesichtet.
- v_b,0 = 27,0 m/s für den Standort (Wien 22.) – Kartenwert nicht verifiziert.
- a_g = 0,80 m/s² Wien-Mittelwert; standortgenauer Wert (GeoSphere/ÖNORM B 1998-1 Karte) offen.
- α_cc = 0,85 konservativ (österr. NA ggf. 1,0); q = 1,5 DCL ohne Duktilitätsnachweis.
- BTS-Geschoßfläche 393 m² aus Plänen abgeleitet; Dachlast BTS 7,46 kN/m² angenommen.
- L1-Geometrie aus Berichten 04/05/2026 übernommen; nicht gegen DWG 25.11. geprüft (DWG im Container nicht lesbar).
- Torsion Randbalken: volle Einspannung Balkon, ohne Plattenmitwirkung (konservativ).

## 9 Nächste Schritte
1. Aussteifungskonzept Bpl I (Wandlisten BTH/BTS) mit Architektur abstimmen – vor Abgabe 21.01.2027.
2. Bodengutachten / Baugrundklasse und a_g standortgenau einholen.
3. L1 Systementscheid: Gurtstreifen 80/40 + Hohldiele vs. Flachdecke mit Pilz; Kern ≥ 4 Wände je Richtung.
4. K1 (IW-01) mit Herstellerwerten nachrechnen; Deckendicke BTS auf 16 cm festlegen (K3).
5. FE-Gesamtmodell (RFEM) für Einreichstatik; Rechenkern-Werte als Gegenrechnung.

## Quellen
- ÖNORM EN 1990, EN 1991-1-1 §6.3, ÖNORM B 1991-1-4, EN 1992-1-1 §6.1–6.4, §7.4.2, EN 1992-1-2 §5.3.2 Tab. 5.2a, EN 1995-1-1 §6.1, §6.3, EN 1998-1 §3.2.2, §4.3.3.2.
- Stadt Wien MA 37, Erdbebenzonen/ÖNORM B 1998-1 Anhang A (a_g Wien).
- Projektunterlagen Bpl I/L1 wie §1 (Drive, Projektordner Eibengasse).
- Rechenkern: `usecases/EIBENGASSE_VORSTATIK/vorstatik/*`, Ergebnisse `results.json`, Tests `tests/test_eibengasse_vorstatik.py`.
