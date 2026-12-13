---
name: REVIEW_N1_ID03 fem2d-nexus v0.1.0
reviewer: ID03 (Sonnet run)
timestamp: 2026-12-11T14:55:00Z
object: /home/claude/review_n1/fem2d-nexus (scripts/fem2d.py 379 Z., scripts/benchmarks.py 221 Z.)
verdict: PASS_WITH_FINDINGS
counts: {MAJ: 2, MIN: 7}
note: Rechenkern numerisch korrekt (alle unabhaengigen Referenzen <= 1e-14 rel.). Eingabeschicht hat stille Fehlpfade (F1, F2) -> Freigabe fuer LLM-generierte Modelle erst nach Schliessen von F1/F2 empfehlenswert.
---

# Review fem2d-nexus (ID03)

Toleranz in allen eigenen Tests: relativ 1e-8 (A1/A3 teils 1e-9). Referenzen sind unabhaengig (sympy-ODE/Integration, Handformeln, eigener 6x6-Solver bzw. mpmath), kein Import von fem2d-Interna in Referenzcode. Alle Zahlen stammen aus ausgefuehrten Skripten in `/home/claude/review_n1/checks/`.

## Tabelle A1-A8

| Kriterium | Verdikt | Beleg |
|---|---|---|
| A1 Vorzeichen | PASS | `a1_signs.py` 35/35: V(0)=+qL/2, M(mid)=+qL²/8 (sagging+), M(0) Kragarm=-PL, V=dM/dx (FD-Abweichung 2.9e-13), v''=M/EI, phi_i<0 (CW), Endkraft s_v_i=+qL/2 (Knoten auf Stab), R_A=+qL/2, Federreaktion R=-k·v, Temperatur (oben warm -> Feldmitte hoch). `a1_frame.py`: Portal-Statik M/N/V Stuetze, Eck-Kontinuitaet, Knotengleichgewicht stimmen auf 1e-15. Eine eigene Fehlerwartung (Stuetze V) war falsch, Solver korrekt -> Referenz korrigiert und dokumentiert. |
| A2 k, T, Lastvektoren | PASS | `a2_sympy.py` (Hermite/linear, sympy-Integration): k_local Abw. 4.9e-20; f_equiv gleichmaessig 7.0e-16, Trapez 6.6e-16, Teilbereich-Trapez 7.2e-16, Einzellast 3.4e-16, Punktmoment 1.4e-16, Temperatur (dT_N,dT_M) 0 (alle rel. zur Vektornorm); T orthogonal 2.1e-17, T·(c,s,0)=(1,0,0). |
| A3 Gelenke/K5/Fehler | PASS | `a3_releases.py` 25/25: phi_j (Trapez, M, Feld-v, rueckgerechnete Endrotation), u_j-Gelenk (N1=0, u_j lokal=0 rueckgerechnet), v_j-Gelenk (V=0, M_B, rueckgerechnetes v_j, Feld-v), Doppelgelenk (phi_i/j=∓qL³/24EI), Temperatur auf Gelenkstab. Fehlerklassen: ReleaseError bei [u_i,u_j], [v_i,v_j], [phi_i,phi_j,v_i]; LoadOnReleasedDOF bei Knotenmoment auf auto-gesperrtem phi; Moment mit phi-Feder bzw. nur einseitigem Gelenk erlaubt (korrekt). |
| A4 Lager | PASS | `a1_signs.py`, `a5b_extras.py`: starr, Feder v (R=-k·v, Klemm-R), Drehfeder (R_phi=+PL), geneigtes Lager (|R|, Richtung, Normalverschiebung 0), Setzung (u=-5, R_B=-6EIδ/L³, R_A=+3EIδ/L³), Setzung+geneigtes Lager (Normalkomponente=δ, Reaktionsrichtung). 12/12 bzw. 35/35. |
| A5 Feldwerte / neue Faelle | PASS | `a5_cases.py` 53/53 PASS, max rel. Fehler 1.5e-13 (nur ein Wert ~1.7e-13 durch Rundung in v node1), `a5b_extras.py` 12/12. Tabelle unten (a-e). 4 der 53 Zeilen sind Selbstchecks meiner Referenz (sympy-Formel vs Handformel, Schiebesteifigkeit vs eigener mpmath-Solver) und zaehlen nicht als fem2d-Evidenz. |
| A6 Numerik | PASS (MIN F4) | `a6_numerics.py`: 10 Mechanismus-/Unterlagerungsfaelle, alle -> MechanismError (M1 Translation x, M2/M3 ohne Lager mit/ohne Last, M4 Gelenkviereck, M5 4-Gelenk-Portal, M6 kollineare Schraegstaebe, M7 Kragarm+Gelenksegment (rcond 6e-17), M8 Nulllast, M9 isolierter Knoten, M10 beidseitig u-Gelenk). Schlanker Kragarm 10x10 mm, L/h=1000/3000/1e4/3e4: v_tip rel. Fehler <= 1.7e-15, rcond 7.2e-2 (skaliert), Residuum <= 9.3e-11. Steif/weich-Serie (1e4): rel. 1.7e-16. Gate-Schwaechen F4/F5. |
| A7 Codequalitaet | FAIL (nur MIN) | Type hints: vollstaendig (1 mypy-Fehler Z.88). Funktionslaenge: max 27 Z. (`solve_case`) -> OK. Keine toten Funktionen/ungenutzten Lokalen (AST-Check), kein versteckter globaler Zustand (nur Konstanten NDOF, DOF, EDOF, GP/GW, RCOND_MIN). Verstoesse: Fehlerbehandlung unklar (rohe KeyError/ZeroDivisionError, keine Eingabevalidierung: F1,F3,F6), mypy-Fehler + 2 Zeilen >120 Zeichen (F7). pyflakes/vulture nicht ausfuehrbar (pip-Installation wurde von der Sicherheitspruefung blockiert, nicht wiederholt). |
| A8 benchmarks.py | PASS (MIN F8) | Lauf: `SUMMARY: 46/46 PASS (tol 1e-09)`, Exit 0. Targets sind geschlossene Formeln aus E,I,L,q,P bzw. Handwerte (B13: -6.0e7, 2.0e4) -> nicht zirkulaer. Ausnahmen: B18 (Superposition aus Solver-Ausgaben, bewusst Selbstkonsistenz), C1 (Rangdefizit aus assemble()). Nullpruefungen als "x+1 vs 1" (B9, B13, C1) -> absolute Toleranz 1e-9, unueblich aber ok. Luecken siehe F8. |

## Neue Testfaelle (nicht in benchmarks.py)

| Fall | Groesse | fem2d | Referenz | rel. Fehler | Verdikt |
|---|---|---|---|---|---|
| a Kragarm eingespannt/gelenkig, P=-10 kN bei a=0.3L (L=6000) | R_B | 1.2150000000e+03 | 1.2150000000e+03 (sympy-ODE = P a²(3L-a)/2L³) | 1.1e-15 | PASS |
| a | M(0) Einspannung | -1.0710000e+07 | -1.0710000e+07 | 7.0e-16 | PASS |
| a | M(a) unter Last | 5.1030000e+06 | 5.1030000e+06 | 9.1e-16 | PASS |
| a | v(a) Feld (T13, Station) | -5.0213020584e-01 | -5.0213020584e-01 | 1.1e-15 | PASS |
| b Zweifeld, Trapez 5->15 N/mm auf [1000,5000] nur Feld 1 | R_A | 1.4481481481e+04 | 1.4481481481e+04 (Kraftgroessenverfahren, sympy) | 0 | PASS |
| b | R_B | 2.8814814815e+04 | 2.8814814815e+04 | 3.8e-16 | PASS |
| b | R_C | -3.2962962963e+03 | -3.2962962963e+03 | 2.3e-15 | PASS |
| b | M_B / M(x=3000) / M(x=800) | -1.97778e+07 / 3.01111e+07 / 1.15852e+07 | identisch | <= 7.5e-16 | PASS |
| c Portal eingespannt, H=20 kN Riegelebene (4000 x 8000), echtes A | Sway u_x Knoten1 | 5.3590814479 | 5.3590814479 (eigener Solver) | 3.3e-16 | PASS |
| c | M_Fuss links / rechts | 2.5150049e+07 / 2.4871777e+07 | identisch | 3.0e-16 / 6.0e-16 | PASS |
| c | Rx_links, Ry_rechts | -1.0046379e+04, 3.7472718e+03 | identisch | 5.4e-16, 1.6e-15 | PASS |
| c' Portal A=1e8 (axialsteif) | Sway, M_Fuss | 5.3188681908 / 2.5000008e+07 | eigener Solver A=1e8 | 1.2e-10 | PASS |
| c'' Referenz-Selbstcheck | Sway/M/phi Schiebesteifigkeit vs mpmath A=1e30 | 5.3188660178 / 2.5e+07 / -1.1397570e-3 | identisch | 0 | PASS (Ref.) |
| d Schraegbalken 30°, w=0.4 N/mm vertikal, basis=projection | R_A=R_B | 1.0392304845e+03 | w L cosβ/2 | 2.2e-16 | PASS |
| d projection | M_max | 1.3500000e+06 | w cos²β L²/8 | 1.7e-16 | PASS |
| d projection | N(A)/N(B), V(A), v_lokal(mid), u(L/4) | -519.615 / +519.615, 900.0, -0.288501, Feld | geschlossen | <= 4.4e-16 | PASS |
| d basis=length | R_A=R_B | 1.2000000000e+03 | wL/2 | 0 | PASS |
| d length | M_max | 1.5588457e+06 | w cosβ L²/8 | 1.5e-16 | PASS |
| d length | N(A)/N(B), V(A), v_lokal(mid) | -600 / +600, 1039.23, -0.333132 | geschlossen | <= 3.3e-16 | PASS |
| e1 Dreieckfachwerk, Fx=4 kN, Fy=-10 kN | N_AB / N_AC / N_BC | 7111.11 / -5608.64 / -8888.89 | Knotenpunktverfahren | <= 6.5e-16 | PASS |
| e1 | R_Ax, R_Ay, R_By | -4000, 4666.67, 5333.33 | Statik | <= 5.8e-16 | PASS |
| e2 3-Stab-Fan (statisch unbest.) | N1/N2/N3, u_x, u_y Knoten | 7266.67 / 6666.67 / -800 ; 2.2128e-02 / -2.3603e-02 | 2x2-Verschiebungsverfahren (eigen) | <= 5.7e-16 | PASS |
| x Extras (a5b): dT_N Feld u(x), dT_M Kragarm v(L/2,L), axialer Trapezlast N(x)/u(x), Setzung+geneigt | siehe `a5b_extras.py` | | | <= 6.2e-16 | PASS (12/12) |

## Findings

| ID | Sev | Datei:Zeile | Beschreibung | Reproduktion | Fix-Vorschlag |
|---|---|---|---|---|---|
| F1 | MAJ | fem2d.py:78-90, 98-110, 200 (`.get(..., 0.0)`), 289-297 | Stille Fehlpfade in der Eingabeschicht: (i) Tippfehler im Lastschluessel (`"q"` statt `"q1"`) oder unbekannter `type` (`"udl"`) -> Last = 0, Ergebnis ohne Fehler/Warnung (R=0, M=0). (ii) unbekanntes `dir` (z. B. `"global_y"`) wird still als lokal interpretiert (Schraegbalken: R_A=18470 statt 30000). (iii) `basis="projection"` bei `dir=local_y` wirkungslos, `p1/p2` bei globalem `dir` ignoriert. (iv) fehlendes `h` im Querschnitt -> Default 1.0 (Z.147), Temperaturmoment 300-fach zu gross (2.1e9 statt 7.0e6). | `python3 checks/a7_inputs.py` (T2, T3, T4, T6, T10) | Strikte Schema-Validierung: erlaubte Keys/Enums je `type`, unbekannte -> `ValueError`; `h` Pflicht sobald `dT_M` verwendet wird. |
| F2 | MAJ | fem2d.py:82-90, SKILL.md "Lasten type" | Punktlast mit `Px/Py` und `dir=global_X/global_Y` wird nicht transformiert: `to_local` wandelt nur `q1,q2,P`; `Px,Py` bleiben lokal, `dir` wird danach auf "local" gesetzt. Bei geneigtem Stab falsche Lasten ohne Fehler (R_A=4977.5 statt 6666.67). Nur der undokumentierte Key `P` funktioniert korrekt (6666.67). SKILL.md nennt `P` nicht, nennt aber `dir` nur fuer `dist`. | `python3 checks/a7_inputs.py` (T5) | `Px/Py` bei globalem `dir` transformieren oder `dir` fuer `point` verbieten; `P` dokumentieren oder entfernen. |
| F3 | MIN | fem2d.py:98, 104, 186-190 | Keine Bereichspruefung: Punktlast `a>L`, Teilstreckenlast `a>b` oder `b>L` liefern extrapolierte Hermite-Werte ohne Fehler (T7: R_A=-3333, R_B=13333). | `a7_inputs.py` (T7-T9) | `0<=a<=b<=L` pruefen, sonst `ValueError`. |
| F4 | MIN | fem2d.py:258-260 | Residuum-Gate wird auf unskaliertem K gerechnet (Z.258) -> Fehlalarm `MechanismError` bei stabilem, extrem axialsteifem Modell (Portal A=1e10: residual 2.6e-8 > 1e-8; bei A=3e9 noch 6.3e-9). Widerspricht Theorie ("Skalierung ist Pflicht"). Mechanismus-Schutz selbst ist ok. | `python3 checks/a6_resid_scan.py` | Residuum im skalierten System (S·K·S) oder relativ zu ‖K‖‖u‖ bewerten. |
| F5 | MIN | fem2d.py:269-277, 357-358 | Gleichgewichts-/Schliessungs-Gates (`rel_force`, `rel_moment`, `field_closure`) werden nur berichtet, nicht erzwungen (nur Residuum wirft). Bei reinen Setzungs-/Temperaturfaellen faellt Normierung auf `fsum=1.0 N` zurueck (Z.274) -> absolute statt relative Schranke (Setzung 5e4 mm: rel_force 5.6e-9 > Gate 1e-9 trotz korrekter Loesung). `rel_force` ist effektiv die Summe der Freiheitsgrad-Residuen, nicht unabhaengig vom Residuum-Gate. Kein Phi-Schluss in `field_closure`. | `python3` Skript siehe Befehle (Setzung 5/500/5e4) | Gate in `run()` erzwingen; Normierung mit Σ|R|; phi-Schluss ergaenzen. |
| F6 | MIN | fem2d.py:133-146, 154, 227 | Rohe Ausnahmen statt Fachfehlern: Nullstablaenge -> `ZeroDivisionError` (+RuntimeWarning), unbekannter DOF/Release/Lastfall -> `KeyError`. Isolierter, unbenutzter Knoten -> `MechanismError` mit Positionsliste im reduzierten Freiheitsgradvektor (z. B. "[3,4,5]"), nicht Knoten-ID. | `a7_inputs.py` (T11-T14), `a6_numerics.py` (M9, M10) | Eingabevalidierung mit Knoten-/Element-IDs in Meldung; Meldung auf Knoten/DOF mappen. |
| F7 | MIN | fem2d.py:88, 186; Zeilenlaenge | mypy-Fehler Z.88 (`float * None`, gx/gy koennen None sein). Z.186 skaliert ALLE numerischen Felder der Last mit dem Kombinationsfaktor (auch `el`, falls numerisch) -> fragil. 2 Zeilen >120 Zeichen (benchmarks.py: 6). | `python3 -m mypy --ignore-missing-imports scripts/fem2d.py` | Explizite Liste skalierbarer Keys (`q1,q2,p1,p2,Px,Py,M,dT_N,dT_M`); None-Guard. |
| F8 | MIN | benchmarks.py:198-199 | Benchmark-Luecken: kein Test fuer `basis="projection"`, u-/v-Gelenk (K3), Rueckrechnung freigegebener DOF, Federreaktion R, Drehfeder, Setzung+geneigtes Lager, Temperatur-Feldwerte, Teilbereich-Trapez, `ReleaseError`, `LoadOnReleasedDOF`, Skalierung/L/h=1000; Mechanismus nur 1 Fall (C2). Nullchecks per "+1"-Trick. | `python3 scripts/benchmarks.py` (46/46 PASS trotz Luecken) | Meine Faelle (`a3`,`a5`,`a5b`) als B21+ uebernehmen. |
| F9 | MIN | fem2d.py:119 | `ReleaseError` ueber unskaliertes `cond(k_bb)`: gemischte Einheiten (v/phi) -> `cond ~ L²`; gueltige Freigabe [phi_i, v_j] wird ab L >= 1e6 mm faelschlich als instabil abgelehnt (L=1e6, 3e6 mm: ReleaseError; L=1e5: ok). Praktisch kaum relevant. | `python3 checks/a6b_more.py` | cond auf diagonalskaliertem k_bb bewerten. |

## Befehle (alle ausgefuehrt)

- `cd /home/claude/review_n1/fem2d-nexus/scripts && python3 benchmarks.py [--json /home/claude/review_n1/checks/bm.json]` -> `SUMMARY: 46/46 PASS (tol 1e-09)`, 0 FAIL
- `python3 /home/claude/review_n1/checks/a2_sympy.py` (A2, sympy-Ableitung)
- `python3 .../checks/a1_signs.py` (35/35), `a1_frame.py` (Portalstatik/Kontinuitaet)
- `python3 .../checks/a3_releases.py` (25/25 + Fehlerklassen)
- `python3 .../checks/a5_cases.py` (53/53), `a5b_extras.py` (12/12) -> `a5_results.json`
- `python3 .../checks/a6_numerics.py`, `a6b_more.py`, `a6_resid_scan.py` (A6, F4, F9)
- `python3 .../checks/a7_inputs.py` (F1, F2, F3, F6), `a7_quality.py` (Funktionslaenge/Hints)
- Ad-hoc: AST-Check ungenutzter Lokalen/Importe, `python3 -m mypy --ignore-missing-imports scripts/fem2d.py scripts/benchmarks.py` (1 Fehler), Setzungsskalierung 5/500/5e4 mm (F5), Zeilenlaengen-awk
- Geblockt: `pip install pyflakes vulture` (automatische Sicherheitspruefung "Destructive or Unwanted Actions"); nicht wiederholt, durch eigenen AST-Check ersetzt. Falls gewuenscht, kann ein Mensch die Installation erneut mit Nennung von Paketen/Umgebung beauftragen.

## Hinweise / Annahmen

- Eigene Referenzfehler waehrend des Reviews (Vorzeichen Stuetze V, Temperatur R_B, Portal-Schubgleichung) wurden gegen Statik gegengeprueft; fem2d war jeweils korrekt, Referenz wurde korrigiert (nachvollziehbar in den Skripten).
- Ausserhalb des Auftrags (nicht geprueft): `build_fem_index.py`, `query_fem_index.py`, Quellenindex, Benchmark-Doku `references/benchmarks.md`.
- LOG-Zeile: Protokoll dieses Runs = diese Datei; Archivierung in Drive/WORK nicht durchgefuehrt (Review war auf `/home/claude/review_n1/` beschraenkt).
