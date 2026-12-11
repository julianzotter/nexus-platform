---
name: REVIEW_N5_ID03 fem2d-nexus v0.3.0 (Re-Review nach N1)
reviewer: ID03 (Sonnet re-review run)
timestamp: 2026-12-11T15:04:00Z
object: /home/claude/review_n5/fem2d-nexus (scripts/fem2d.py 491 Z., rfem_mapping.py 182 Z., benchmarks.py 325 Z.)
verdict: PASS_WITH_FINDINGS
counts: {F_OPEN: 0, F_PARTIAL: 4, F_CLOSED: 5, NEW_MAJ: 4, NEW_MIN: 7}
note: Rechenkern weiter korrekt (alle Regressionswerte <= 1e-13 rel.). Neue Gates erzeugen aber (a) Fehlalarm GateError bei statisch bestimmten reinen Setzungsfaellen und (b) lassen NaN/inf still durch. Mapping-Schicht hat stille Fallbacks (dir). Freigabe fuer LLM-generierte Modelle erst nach N-1, N-2, N-3, N-7.
---

# Re-Review fem2d-nexus v0.3 (ID03, frischer Lauf)

Alle Zahlen stammen aus ausgefuehrten Skripten in `/home/claude/review_n5/checks/`. Toleranz Regression: rel. 1e-8. Hinweis: einige meiner eigenen Referenzen in `n_gates.py` hatten Vorzeichen-/Faktorfehler (G1 Faktor 2, G2c, G3); per Handrechnung korrigiert (R_B = 6EI·δ/L³ = 2437.17 N fuer δ=5 mm; R_A = +M/L bei Moment CCW am Ende B) -> fem2d war jeweils korrekt. Die betroffenen Zeilen zaehlen nicht als Befund.

## Tabelle F1-F9 (Original-Reproduktion gegen v0.3)

| Befund | Status | Beleg |
|---|---|---|
| F1 Stille Fehlpfade Eingabe (Typo-Key, unbekannter type/dir, projection, h-Default) | PARTIAL | Original-Faelle alle zu `ModelError`: `n_inputs.py` E11 `q` -> "unknown keys ['q']"; T3 `udl` -> unknown load type; T4 `global_y` -> unknown dir; T6 p1 mit global dir -> abgelehnt; T10/V7 dT_M ohne h -> "needs section height h"; projection mit local_y -> abgelehnt. Aber 20 neue Umgehungen (siehe N-2..N-6): NaN/inf, Strings, Bool, doppelte Element-IDs, negative h werden still akzeptiert oder laufen in rohe TypeError. Klasse "stille Fehlpfade" damit nicht geschlossen. |
| F2 Punktlast Px/Py bei globalem dir | CLOSED | `Py`+`dir=global_Y` -> ModelError "global point load needs P"; `P` global_Y auf geneigtem Stab R_A=6666.67 (=P(L-a)/L). Zusatzprobe global_X, P=5000 a=2000 beta=0.5 rad: R_Ax=-5000.000000000001 (ref -5000), R_By=910.5041497396512 (ref 910.5041497396508). Linearitaet Kombination 1.35 vs 1.35·LC: <= 1e-12 fuer dist/point/moment (Temp 6e-9 auf Nullkraeften, Rauschen). |
| F3 Bereichspruefung a, b | CLOSED | T7 a>L, T8 a>b, T9 b>L -> ModelError mit L/a/b in Meldung; P1/P3/P6 (a fehlt, NaN, negativ) ebenfalls abgelehnt. |
| F4 Residuum auf unskaliertem K | CLOSED | `a6_resid_scan.py`: A=1e6..1e10 alle OK (A=1e10: rcond_scaled 3.6e-9, res 9.7e-17; vorher MechanismError). Residuum jetzt im skalierten System (fem2d.py:349-353). |
| F5 Gates nur berichtet, Normierung | PARTIAL | Gates jetzt erzwungen (`gates()` Z.448-454, GateError) und phi-Schluss in `field_closure` (Z.~436). Setzungsserie 5/500/5e4/1e6 mm Zweifeld: rel_force <= 1.2e-16 (OK). ABER Fehlalarm bei statisch bestimmtem reinem Setzungsfall (N-1) und NaN passiert Gates (N-2). |
| F6 Rohe Ausnahmen / Meldungen | PARTIAL | Original-Faelle zu Fachfehlern: T11 Nullstab -> ModelError "element 'E1': zero length"; T12 `w` -> "unknown dofs ['w']"; T13 -> unknown releases; T14 -> unknown load cases; M9 isolierter Knoten -> `MechanismError ... ['Z.u','Z.v','Z.phi']` (Knoten.DOF statt Index). Weiter roh: TypeError/KeyError/IndexError/ZeroDivisionError bei Typfehlern, fehlendem `y`, leeren `load_cases`, h=0 (N-5). |
| F7 mypy / Skalierung / Zeilenlaenge | CLOSED | `python3 -m mypy --ignore-missing-imports scripts/fem2d.py` -> "Success: no issues found in 1 source file". Explizite `SCALE_KEYS` (Z.27). Keine Zeile > 120 Zeichen in fem2d.py, benchmarks.py, rfem_mapping.py, b12_crosscheck.py, test_rfem_mapping.py (awk leer). |
| F8 Benchmark-Luecken | PARTIAL | Neu abgedeckt: B21 (Kragarm/gelenkig, Teillast), B22 projection, B23 Federreaktion, B24 Setzung, B25 Drehfeder, B26 L/h=1000, B27 Temperatur, V1-V10, F2/F4/F9. Weiter ohne Test: u-/v-Gelenk (K3) inkl. Rueckrechnung, `LoadOnReleasedDOF`, Setzung+geneigtes Lager (hier der Gate-Fehlalarm N-1!), GateError selbst, NaN, Teilbereich-Trapez; Nullchecks weiter per "x+1 vs 1"-Trick (B9, B13, C1: ref 1.0). |
| F9 ReleaseError ueber unskaliertes cond | CLOSED | `a6b_more.py`: Release [phi_i, v_j] bei L=6e3, 1e5, 1e6, 3e6 mm alle OK; cond auf diagonalskaliertem k_bb (fem2d.py:137). |

Zaehlung F: CLOSED 5 (F2, F3, F4, F7, F9), PARTIAL 4 (F1, F5, F6, F8), OPEN 0.

## F1/F2: neue Umgehungsversuche (Skripte `n_inputs.py`, `n_inputs2.py`)

Erwartung: q1=-10 N/mm auf 6000 mm -> R_A=R_B=30000, M_mid=4.5e7; Kombination G·1.35 -> 40500 / 6.075e7.

| Probe | Ergebnis | Bewertung |
|---|---|---|
| q1 = NaN / inf (S2/S3, K8) | ACCEPT, R=nan, M=nan, keine Exception | stiller Fehler -> N-2 |
| Knotenlast Fy = NaN / inf (N4, K9, K10) | ACCEPT, nan | N-2 |
| Kombinationsfaktor NaN / inf (K1, K6) | ACCEPT, nan | N-2 |
| Momentenlast M = NaN (P8), prescribed = NaN (U9) | ACCEPT, nan | N-2 |
| q1 = "-10" / None / Liste (S1, S5, S6) | rohe TypeError | N-5 |
| E = "210000", A = "5380" (S8, S11) | rohe TypeError | N-5 |
| Punktlast a = "3000", dist a = "0" (P4, S7) | rohe TypeError | N-5 |
| q1 = True (S4) | akzeptiert als 1.0 (R=-3000 N, falsches Vorzeichen/Groesse fuer Absicht unklar) | N-5 |
| Kombinationsfaktor "1.35" / None / Liste statt dict (C1, C3, C7) | rohe TypeError/AttributeError | N-5 |
| Knotenkoordinate x = "6000" (S17), prescribed = "-5" (U8) | still per numpy zu float gewandelt; Ergebnis plausibel | N-5 (unsauber) |
| Doppelte Element-ID (E1/K15) | ACCEPT, M_mid = 1.5e7 statt 4.5e7 (Last landet nur auf letztem Duplikat) | falsches Ergebnis -> N-3 |
| Kombinationsname = Lastfallname (K7, `combinations: {"G": {"G": 2.0}}`) | ACCEPT, Lastfall G ueberschrieben: R_A=60000 statt 30000 | N-4 |
| negative Querschnittshoehe h=-300 + dT_M (K12) | ACCEPT, Kragarm v_tip = +14.4 statt -14.4 mm | Vorzeichen der Temperaturkruemmung gekippt -> N-6 |
| h = 0 + dT_M (K11) | rohe ZeroDivisionError | N-5 |
| fehlendes `y` im Knoten (S18), leere load_cases (E7), Element-ID Liste (E9) | rohe KeyError / IndexError / TypeError | N-5 |
| Punktlast ohne `a` (P1, P2), Px/Py leer (P5), P+Px (P7), unbekannter Stuetzenschluessel (U1), unbekannter Knoten in Knotenlast (N1, N2), Tippfehler `FY`/`Mz` (N5, N6), `dir=local`/None (E12, E13), type "Dist" (E15) | REJECT ModelError | korrekt |
| Feder negativ / String / NaN (U4, U5, U6), angle_deg String/NaN (U11, U12) | roh bzw. irrefuehrende MechanismError ("no stiffness") | N-5 |
| Feder + starre Lagerung gleicher DOF (U15) | ACCEPT, v=0, R_B=10000 | korrekt (starr dominiert), kein Befund |

## Neue Befunde

| ID | Sev | Datei:Zeile | Beschreibung | Reproduktion | Fix-Vorschlag |
|---|---|---|---|---|---|
| N-1 | MAJ | fem2d.py:363-374 (`equilibrium`), 448-454 (`gates`) | GateError-Fehlalarm bei korrekten Loesungen: reiner Setzungs-/Zwangsfall an statisch bestimmtem System erzeugt Reaktionen ~1e-11 N; Normierung `fsum` ~1e-11 -> relative Residuen 0.5-0.7 > Gate. Betrifft realistische Lastfaelle "Setzung" allein. a5b_extras (v0.1 lief) bricht jetzt ab. | `python3 checks/n_gates.py`: G1b Einfeldtraeger, B setzt 50 mm: `GateError ... {'rel_moment': 0.5}`; G8 geneigtes Lager, Setzung -4 mm: `GateError ... {'rel_force': 0.714, 'rel_moment': 0.627}`. Gleiches Modell + Last 1000 N: rel_force 8e-16 (`n_incl.py`). Gegenprobe: Zweifeld-Setzung (statisch unbestimmt) OK. | Normierung mit Untergrenze aus Steifigkeit x Verschiebung (z. B. max(Σ|R|, ‖K‖·‖u_pres‖)), oder Gate nur wenn fsum > eps·‖F_ref‖. Benchmark B28 "reine Setzung bestimmt" aufnehmen. |
| N-2 | MAJ | fem2d.py:353 (`res > 1e-8`), 451 (`v > tol`) | NaN/inf werden nicht erkannt: `nan > tol` ist False. Ergebnis NaN ohne Exception, `checks` enthalten NaN. Quellen: NaN/inf in Lasten, Knotenlasten, Kombinationsfaktoren, prescribed, Momenten. | `python3 checks/n_inputs2.py`: K1, K6, K8, K9, K10 -> `ACCEPT RA=nan Mmid=nan`. | In `check_model`/`check_member_load` `math.isfinite` und `isinstance(x,(int,float)) and not bool` fuer alle numerischen Felder; zusaetzlich Gate `not (v <= tol)` und `np.all(np.isfinite(u))`. |
| N-3 | MAJ | fem2d.py:153-155 (`check_model`) | Nur Knoten-IDs auf Eindeutigkeit geprueft, Element-IDs nicht: Duplikat wird still akzeptiert, Lasten werden nur dem letzten Duplikat zugeordnet (`eid`-Dict), Ergebnis falsch. | `n_inputs2.py` K15: M_mid = 1.5e7 statt 4.5e7 (R unveraendert 30000). | `len(eids)==len(elements)` pruefen; Support-/Knoten-/Lastfall-IDs analog. |
| N-7 | MAJ | rfem_mapping.py:162-167 (`_load_from_rfem`) | Jede `dir` ausser exakt "Z" wird still als lokale z-Last behandelt (`dir` "X", "Y", "z", Tippfehler). Wrong-load ohne Fehler, analog F1. | Mapping-Modell mit `dir:"X"` und `"Zz"` -> `dir:'local_y', q1:-10.0` (Skript im Lauf: Ausgabe `dir X -> ... 'local_y'`). | Whitelist {"Z","z"} sonst ValueError; "X"/"Y" entweder implementieren oder ablehnen. |
| N-4 | MIN | fem2d.py:456-458 (`run`) | Kombination mit gleichem Namen wie Lastfall ueberschreibt den Lastfall still (`cases.update`). | `n_inputs2.py` K7: R_A=60000 statt 30000. | Namenskollision als ModelError. |
| N-5 | MIN | fem2d.py:150-204, 309, 318 | Keine Typ-/Wertpruefung numerischer Felder: Strings, None, Listen, Bool, h=0, negative/String-Federn, String-angle -> rohe TypeError/KeyError/IndexError/ZeroDivisionError oder irrefuehrende MechanismError; Strings in Koordinaten/prescribed werden still gewandelt. | `n_inputs.py` S1, S4-S8, S11, S15, S17, S18, U4-U6, U8, U11, U12, C1, C3, C7, E3, E7, E9; `n_inputs2.py` K11, K17. | Zentraler `_num(x, name, positive=False)`-Helper; Pflichtschluessel (`x`,`y`,`nodes`, `load_cases`) pruefen; Bool ablehnen; `combinations` als dict. |
| N-6 | MIN | fem2d.py:~163 (`check_model` Sections) | Querschnittshoehe h (und alpha) nicht auf > 0 bzw. Zahl geprueft; h<0 kippt Vorzeichen der Temperaturkruemmung. | `n_inputs.py` S13; Kragarm dT_M=20: h=300 -> v_tip -14.4, h=-300 -> +14.4. | h > 0 pruefen wenn vorhanden. |
| N-8 | MIN | rfem_mapping.py:176-179 (`_support_from_rfem`) | Vorgegebene Verdrehung phiY wird nicht mit sy skaliert, waehrend `nodal_from_rfem` sy nutzt -> bei Z nach oben Vorzeichenfehler (nur dieser Pfad). | Z down: prescribed phi=+0.01 -> +0.01 (korrekt, sy=+1). Z up: -> +0.01, waehrend `nodal_from_rfem` -0.01 liefert. | `sy` statt `1.0` fuer phiY. Test ergaenzen. |
| N-9 | MIN | rfem_mapping.py:61-63 (`TOL=1e-12`) | Fast-senkrechte Staebe: Rauschen 1e-9 in den Koordinaten schaltet zwischen Spezialregel (vertikal) und Z-Teil-Regel um, tau kippt. Ob RFEM dort ebenfalls springt, ist unbekannt. | `tau((0,0),(0,4))=-1`, `(1e-9,4)=-1`, `(-1e-9,4)=+1`; abwaerts: exakt -1, +1e-9 -> +1, -1e-9 -> -1. | Winkeltoleranz (z. B. 1e-6 rad) fuer "vertikal"; Dokumentation. |
| N-10 | MIN | rfem_mapping.py:128-131, 141-146, 158-160 | Mapper deckt nur `dist`; Eintrag mit `a` ohne `b` -> KeyError, Eintrag ohne `a` mit `type:point` wird still als Volllast `dist` gewertet; fehlende `h` wird still 0.3 m (Temperaturlasten dann falsch); alpha-Default 1.2e-5. | Skriptausgabe: `KeyError: 'b'` bei point-Eintrag mit `a`; `h` fehlt -> 300 mm. | Nicht unterstuetzte Typen ablehnen; `h` nur bei dT_M erforderlich, kein Default. |
| N-11 | MIN | b12_crosscheck.py:41-90, 319, 344, 351; test_rfem_mapping.py:37 | Qualitaet ausserhalb fem2d.py: Funktion `cases` 63 Zeilen (>50); mypy meldet 10 Fehler in b12_crosscheck.py/test_rfem_mapping.py (Typannotation der Dict-Literale). fem2d.py/rfem_mapping.py/benchmarks.py: 0 Fehler. | `python3 -m mypy --ignore-missing-imports scripts/test_rfem_mapping.py scripts/b12_crosscheck.py scripts/benchmarks.py` -> `Found 10 errors in 2 files`. | Typen praezisieren, `cases` aufteilen. |

Zaehlung neu: MAJ 4 (N-1, N-2, N-3, N-7), MIN 7 (N-4, N-5, N-6, N-8, N-9, N-10, N-11).

## Regression (v0.1-Checks gegen v0.3)

| Skript | Ergebnis v0.3 | Vergleich zu N1 |
|---|---|---|
| a1_signs.py | TOTAL 35 / 35, 0 FAIL | identisch |
| a1_frame.py | Portal M/N/V Statik identisch auf ~1e-15 (z. B. M Fuss -25150048.795149628 vs Statik -25150048.79514963); Gates rel_force 8.5e-15, residual 1.1e-16 | identisch |
| a2_sympy.py | k_local 4.9e-20; f_equiv rel <= 7.15e-16; T orthogonal 2.1e-17 | identisch |
| a3_releases.py | TOTAL 25 / 25, 0 FAIL; Fehlerklassen ReleaseError (3x), LoadOnReleasedDOF wie zuvor | identisch |
| a5_cases.py | TOTAL 53/53 PASS (tol 1e-8), 0 FAIL | identisch |
| a5b_extras.py | Original bricht jetzt mit `GateError` (rel_force 0.714) im Fall "geneigtes Lager + Setzung" ab -> Regression des Workflows (N-1). Mit `strict=False` (Kopie `a5b_extras_nostrict.py`): TOTAL 12 / 12, max rel 6.2e-16 | Werte stabil, strict-Lauf scheitert |
| a6_numerics.py | M1-M10 alle `MechanismError` (Labels jetzt Knoten.DOF); L/h 1e3..3e4: v_tip rel <= 1.7e-15, rcond 7.18e-2; Steif/weich S1: rel 1.7e-16 | identisch bzw. besser |
| a6b_more.py / a6_resid_scan.py | S1 tip 1.7e-16; Release-Scan alle OK bis L=3e6 mm; A bis 1e10 OK | F4/F9 geschlossen |
| benchmarks.py | `SUMMARY: 70/70 PASS (tol 1e-09)`, 0 FAIL | 46 -> 70 |
| test_rfem_mapping.py | `SUMMARY mapping: 5/5 PASS` | neu |
| b12_crosscheck.py | `SUMMARY B12: 9/9 PASS (tol 1e-06); sign mapping consistent` (PyNite C1-C6 max_rel <= 6.1e-14, calfem C1/C2/C6 <= 2.6e-14) | neu |

Alle zuvor bestandenen Werte bestehen weiter (rel <= 1e-8, tatsaechlich <= 1.7e-13). Einzige Regression: Gate-Verhalten (N-1).

## Gate-Robustheit (gueltige, ungewoehnliche Modelle; `n_gates.py`)

| Fall | Ergebnis | GateError/MechanismError zu Unrecht? |
|---|---|---|
| G1 Zweifeld, Mittelstuetze setzt 5 / 500 / 5e4 / 1e6 mm (nur Setzung) | OK; rel_force <= 1.2e-16; R_B = 2437.17 / 2.437e5 / 2.437e7 / 4.874e8 (= 6EIδ/L³ ✓) | nein |
| G1b Einfeldtraeger, Auflager B setzt 50 mm, sonst nichts | `GateError rel_moment 0.5` | JA (N-1) |
| G1c Kragarm, Einspannung setzt 20 mm | OK (Reaktionen exakt 0) | nein |
| G2a beidseitig eingespannt, dT_N=30 | OK; N = -4.067280e5 = -EAαΔT ✓ | nein |
| G2b Einfeldtraeger dT_M=20 + dT_N=10 (statisch bestimmt) | OK, rel_force 1.1e-16 | nein |
| G2c Kragarm+Rollenlager dT_M=20 | OK; M0 = 2.105712e7 = 3/2·EIα·ΔT/h (Betrag ✓) | nein |
| G3a/b/c nur Knotenmoment (Mittelknoten, Ende B, Kragarmspitze) | OK; R_A = ±8.333e2 / 1.667e3 (=M/2L, M/L ✓), phi_tip 3.419271e-3 = ML/EI ✓ | nein |
| G4a starres Segment (EI·1e4, EA·1e8) in Reihe zu IPE300 | OK, rcond 7.2e-2, v = -41.03125 | nein |
| G4b Feder k=1e-3 N/mm / G4c k=1e12 N/mm | OK | nein |
| G4d Last 1e-6 N / G4e Last 1e12 N | OK | nein |
| G4f Koordinaten-Offset 1e7 mm | OK; v_tip -41.03125 ✓, rel_moment 1.7e-13 | nein |
| G4g winziger Querschnitt A=I=1e-3 | OK | nein |
| G5 40 Lastfaelle + 40 Kombinationen | OK, 80 Faelle | nein |
| G6 Dreieckfachwerk | OK | nein |
| G7 leerer Lastfall + Kombination | OK | nein |
| G8 geneigtes Rollenlager, Setzung -4 mm, ohne Last | `GateError rel_force 0.714` | JA (N-1) |
| G9 beidseitig eingespannt dT_N=-40 + dT_M=15 | OK | nein |

MechanismError zu Unrecht: keiner. GateError zu Unrecht: 2 von 20 gueltigen Modellen, beide reine Setzung an statisch bestimmtem System.

## RFEM-Mapping: Konsistenz mit den zitierten Dlubal-Regeln

Beurteilung nur rechnerisch/logisch gegen den Docstring; RFEM nicht ausfuehrbar, Regeln selbst (KB 001449, FAQ 004650, Handbuch 004142) nicht gegen Dlubal geprueft.

- Z-Achse: Z unten -> y_kern = -Z (`sz=-1`); RFEM-Y = Z × X = (0,0,+1) (zum Betrachter) = Drehachse von phi; `sy=+1` -> phiY = +phi. Nachgerechnet, konsistent. Bei Z oben `sy=-1` (nodal_from_rfem), aber nicht in `_support_from_rfem` (N-8).
- Lokale-z-Regel R2: fuer nicht senkrechte Staebe wird y so gewaehlt, dass z·E_UP < 0 (z down) bzw. > 0; fuer i->j und j->i geprueft: z bleibt physisch unten, tau wechselt +1/-1, Test `tau((0,0),(5,0)) = -1`, `tau((5,0),(0,0)) = +1` stimmt mit meiner Handrechnung (y_f = N_F × x, z_r = (0,-1,0)). Senkrechte Staebe: y parallel +Y (`e_y`), beide Richtungen tau=-1; die Wahl "+Y statt -Y" ist durch das Zitat nur als "parallel" gedeckt, Vorzeichen ungeprueft. Option `local_z_down` (dritter Satz `Axes(False, True)`) ist durch die zitierten Regeln nicht belegt, nur Annahme.
- My: RFEM-My > 0 bei Zug an +z. Kern-M > 0 bei Zug an -y_f. Mit z_r = tau·y_f folgt My = -tau·M; Code identisch (`-t*M`). Handnachweis fuer beide tau.
- Vz: Kern-V > 0 = Kraft in -y_f auf positivem Ufer (klassisches Q). RFEM Vz > 0 = Kraft in +z auf positivem Ufer (z unten) bzw. in -z (z oben). Folgt Vz = -tau·V (z unten), +tau·V (z oben); Code identisch. Randprobe Gegenrichtung: linkes Ende des umgekehrten Stabs liefert -qL/2 (Test deckt das ab), mit meiner Ueberlegung konsistent.
- Einheiten: kN,m -> N,mm: Laenge 1e3, Kraft 1e3, Moment 1e6, Streckenlast kN/m = N/mm (1.0), Spannung kN/m² -> N/mm² 1e-3 (2.1e8 -> 2.1e5 ✓), Flaeche 1e6, I 1e12, Federn kN/m -> N/mm 1.0, kNm/rad -> Nmm/rad 1e6 ✓. Verschiebungen bleiben in mm (Rueckgabe nicht in m) -> Schnittstelle gemischt, nur dokumentiert im Kommentar, nicht im SKILL.md.
- Lasten: dir "Z" -> global_Y mit s=-1 ✓; lokale q_z -> t·q ✓. Luecken: N-7 (andere dir still lokal), N-10 (nur dist, h-Default), kein Test fuer Z-oben-Lasten, prescribed phiY, near-vertical (N-9).
- Tests (5/5) pruefen Roundtrip, tau-Regeln, SSB, Kragstuetze, Einheiten; Z-oben-Pfad nur im Roundtrip.
- Gesamt: Vorzeichen-/Einheitenlogik intern widerspruchsfrei und konsistent mit den zitierten Regeln; Status im SKILL.md ("gegen RFEM nicht verifiziert") ist ehrlich.

## Codequalitaet (Kurzcheck)

- fem2d.py: mypy clean; keine Zeile > 120; alle Funktionen <= 50 Zeilen und mit Typannotationen (AST-Check ueber 5 Skripte: nur `b12_crosscheck.cases` 63 Z.); kein Rueckgabetyp fehlt.
- Weitere Skripte: mypy 10 Fehler (N-11), sonst ok.

## Befehle (alle ausgefuehrt)

- `cp /home/claude/review_n5/n1/checks/*.py /home/claude/review_n5/checks/` + `sed -i` Pfade `review_n1` -> `review_n5`
- `cd /home/claude/review_n5/checks && python3 {a1_signs,a1_frame,a2_sympy,a3_releases,a5_cases,a5b_extras,a6_numerics,a6b_more,a6_resid_scan}.py`
- `python3 a5b_extras_nostrict.py` (a5b mit `strict=False`), `python3 n_incl.py`
- `python3 a7_inputs.py` (T1-T9 neu bewertet, T10 jetzt ModelError), `python3 n_inputs.py`, `python3 n_inputs2.py`, Ad-hoc-Block T11-T14/M9/T10/T6, Ad-hoc-Linearitaets- und global_X-Punktlast-Proben
- `python3 n_gates.py` (G1-G9)
- `cd /home/claude/review_n5/fem2d-nexus/scripts && python3 benchmarks.py` (70/70), `python3 test_rfem_mapping.py` (5/5), `python3 b12_crosscheck.py` (9/9)
- `python3 -m mypy --ignore-missing-imports scripts/fem2d.py` (clean), mypy ueber `rfem_mapping.py` (clean), `test_rfem_mapping.py b12_crosscheck.py benchmarks.py` (10 Fehler); awk-Zeilenlaengen; AST-Funktionslaengen; Ad-hoc-Mapping-Proben (tau, dir, prescribed phiY, h-Default)

## Hinweise / Annahmen

- Eigene Referenzfehler in `n_gates.py` (Vorzeichen/Faktor bei G1, G2c, G3) per Handrechnung berichtigt; fem2d war korrekt.
- Nicht geprueft: build_fem_index.py, query_fem_index.py, Quellenindex, references/*.md.
- Annahme N-1: reine Setzung eines bestimmten Systems ist ein gueltiges Modell (Starrkoerperbewegung, Reaktionen = 0).
- LOG-Zeile: Protokoll dieses Runs = diese Datei; Archivierung in Drive/WORK nicht durchgefuehrt (Review auf /home/claude/review_n5/ beschraenkt). Memory-Hinweise zum Nutzer: keine neuen Erkenntnisse.
