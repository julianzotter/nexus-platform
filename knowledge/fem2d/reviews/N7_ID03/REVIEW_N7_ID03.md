---
name: REVIEW_N7_ID03 fem2d-nexus v0.4 (Re-Review nach N5)
reviewer: ID03 (Sonnet re-review run 2)
timestamp: 2026-12-11T15:12:00Z
object: /home/claude/review_n7/fem2d-nexus (scripts/fem2d.py 547 Z., rfem_mapping.py 190 Z., benchmarks.py 348 Z., b12_crosscheck.py 394 Z., test_rfem_mapping.py 142 Z.)
verdict: PASS_WITH_FINDINGS
counts: {CLOSED: 11, PARTIAL: 4, OPEN: 0, NEW_MAJ: 3, NEW_MIN: 6}
note: Rechenkern, Gates (kein Fehlalarm in 18 gueltigen Modellen) und Zahlen-/Typpruefung geschlossen; Regression ohne Abweichung. Offen bleibt die Klasse "stille Fehlpfade durch unbekannte Schluessel" ausserhalb von Lasten/Lagern (Element-, Material-, Mapper-Eingabe) und fehlendes alpha bei Temperaturlast.
---

# Re-Review fem2d-nexus v0.4 (ID03, frischer Lauf)

Alle Zahlen stammen aus ausgefuehrten Skripten in `/home/claude/review_n7/checks/` (Vorlaeufer-Skripte auf Pfad n7 umgestellt; neu: `g_fa.py`, `g_fa2.py`, `g_teeth.py`, `g_teeth2.py`, `i_new.py`, `i_new2.py`, `m_mapping.py`). Toleranz Regression rel. 1e-8. Hinweis: `a7_inputs.py` T10 bricht ab, weil das Skript die jetzt korrekte ModelError nicht abfaengt (kein Befund). In `n_gates.py` stimmen die `ref=`-Faktoren bei G1 weiterhin nicht (bekannter Referenzfehler aus N5, Solver korrekt: R_B = 6EI*d/L^3).

## 1. Status der Vorbefunde

| ID | Status | Beleg (v0.4) |
|---|---|---|
| N-1 Gate-Fehlalarm reine Setzung (bestimmt) | CLOSED | `n_gates.py` G1b, G8: OK (rel_force 0 / 3.3e-13). `a5b_extras.py` strict laeuft durch (12/12). `n_incl.py` settle-only rel_force 3.3e-13. Benchmark B28 neu. 18 weitere Modelle ohne Fehlalarm (Abschnitt 3). |
| N-2 NaN/inf unerkannt | CLOSED | `n_inputs.py`/`n_inputs2.py`: S2/S3/S9/S10/S12/S16, K1/K6/K8/K9/K10 -> ModelError "expected finite number". Zusaetzlich `_need_finite` (fem2d.py:~397); q1=1e308 -> MechanismError "non-finite displacements", q1=1e300 -> GateError. Gate nutzt `not v <= tol`. |
| N-3 doppelte Element-IDs | CLOSED | E1/K15 -> ModelError "duplicate element ids ['E1']" (fem2d.py:189ff). |
| N-4 Kombination ueberschreibt Lastfall | CLOSED | C6/K7 -> ModelError "name collides with a load case". |
| N-5 Typ-/Wertpruefung numerischer Felder | PARTIAL | Numerik geschlossen: Strings, None, Liste, Bool, h=0, Federn <=0/NaN/String, angle String/NaN, Koordinate String, fehlendes `y` -> alle ModelError (`_num`, fem2d.py:~151). Weiter roh: Container-/Strukturtypen (N-Probe N3-N5, N12, N13, N15, N19, N21-N30, siehe Abschnitt 4 N7-4). |
| N-6 Querschnittshoehe h | CLOSED | S13/K11/K12 -> ModelError "section 'P' h: expected positive finite number". |
| N-7 Mapper dir still lokal | CLOSED | `m_mapping.py` M1 dir X, M2 Zz, M3 dir fehlt -> ValueError "only type 'dist' with dir 'Z' or 'z'". |
| N-8 prescribed phiY ohne sy | CLOSED | Z oben: `model_from_rfem` -> prescribed phi = -0.01; `nodal_from_rfem` -> -0.01 (konsistent). |
| N-9 near-vertical Springen | CLOSED | `TOL=1e-6` (rfem_mapping.py:30): tau fuer Offset 1e-9, -1e-9, 1e-7, -1e-7 -> -1 (kein Kippen durch Rauschen). Hinweis: bei Neigung +-2e-6 springt tau weiter (-1 vs +1); inherent der R2-Regel, Verhalten in RFEM unverifiziert. |
| N-10 Mapper nur dist / Defaults | CLOSED | M4 type point -> ValueError; M12 h fehlt -> kein Default (h wird nicht erzeugt); a ohne b -> b=L (M6), b ohne a -> a=0 (M7), dokumentiert im Docstring. |
| N-11 Quality ausserhalb fem2d.py | CLOSED | mypy: "Success: no issues found" fuer alle 5 Skripte; keine Zeile > 120; keine Funktion > 50 Zeilen; alle Funktionen mit Rueckgabetyp. |
| F1 Stille Fehlpfade Eingabe | PARTIAL | Last-/Lager-/Zahlenpfade zu. Offen: unbekannte Schluessel in Element/Knoten/Material/Querschnitt/Top-Level werden still ignoriert (N7-1), fehlendes alpha bei Temperaturlast (N7-2), Mapper (N7-3). |
| F5 Gates / Normierung | CLOSED | Gates erzwungen; Fehlalarm weg; Zaehne nachgewiesen (Abschnitt 3: Reaktionsfehler ab 1e-8 relativ erkannt, Federvorzeichenfehler -> GateError, Feldschluss-Fehler 1e-6 -> GateError). Einschraenkung Floor als N7-7 (MIN). |
| F6 Rohe Ausnahmen / Meldungen | PARTIAL | Fachfehler weiter sauber (Nullstab, unbekannte DOFs/Releases/Lastfaelle, Knoten.DOF-Labels). Roh weiter: TypeError/AttributeError/IndexError/OverflowError bei Strukturfehlern (N7-4), Mapper KeyError/TypeError (N7-9). |
| F8 Benchmark-Luecken | PARTIAL | Neu: B28 (reine Setzung), V11-V16, F2/F4/F9. Weiter ohne Test: `GateError` selbst, `LoadOnReleasedDOF`, u-/v-Gelenk mit Rueckrechnung, geneigtes Lager + Setzung, Teilbereich-Trapez; Nullchecks per "x+1 vs 1". |

Zaehlung: CLOSED 11 (N-1, N-2, N-3, N-4, N-6, N-7, N-8, N-9, N-10, N-11, F5), PARTIAL 4 (N-5, F1, F6, F8), OPEN 0.

## 2. Regression (alle bisher korrekten Werte, rel 1e-8)

| Skript | Ergebnis v0.4 | Bewertung |
|---|---|---|
| a1_signs.py | TOTAL 35 / 35, 0 FAIL | identisch |
| a1_frame.py | M/N/V = Statik auf ~1e-15 (z. B. M Fuss -25150048.795149628), rel_force 8.5e-15 | identisch |
| a2_sympy.py | k_local 4.9e-20; f_equiv rel <= 7.15e-16; T orthogonal 2.1e-17 | identisch |
| a3_releases.py | TOTAL 25 / 25, 0 FAIL; ReleaseError 3x, LoadOnReleasedDOF wie zuvor | identisch |
| a5_cases.py | TOTAL 53/53 PASS, 0 FAIL | identisch |
| a5b_extras.py (strict) | TOTAL 12 / 12, strict-Lauf jetzt durch (N5: GateError) | verbessert |
| a5b_extras_nostrict.py | TOTAL 12 / 12 | identisch |
| a6_numerics.py | M-Faelle MechanismError (Knoten.DOF); L/h 1e3..3e4 rel <= 1.7e-15, rcond 7.18e-2; S1 tip -41.0336646 | identisch |
| a6b_more.py / a6_resid_scan.py | S1 rel 1.7e-16; Release-Scan alle OK bis L=3e6 mm; A bis 1e10 OK | identisch |
| n_incl.py | settle only OK (rel_force 3.3e-13), settle+load 8.4e-16 | wie erwartet |
| n_gates.py | alle 25 Zeilen OK, kein Gate-/Mechanismusfehler | siehe Abschnitt 3 |
| n_inputs.py / n_inputs2.py | alle Ablehnungen korrekt; ACCEPT nur bei gueltigen/unkritischen Faellen (U2, U10, U13-U16, C4, C5, E2, E6) | N-2..N-6 zu |
| benchmarks.py | `SUMMARY: 79/79 PASS (tol 1e-09)` | 70 -> 79 |
| test_rfem_mapping.py | `SUMMARY mapping: 6/6 PASS` | 5 -> 6 |
| b12_crosscheck.py | `SUMMARY B12: 9/9 PASS (tol 1e-06); sign mapping consistent` | unveraendert |

Keine Abweichung gegenueber den Vorwerten (Regression bestanden).

## 3. Gate-Tests

### 3a. Gueltige, ungewoehnliche Modelle (Fehlalarm-Suche; `g_fa.py`, `g_fa2.py`, `n_gates.py`)

| Fall | Ergebnis | Fehlalarm? |
|---|---|---|
| H1 SSB reine Setzung 1e-6 / 1e-3 / 1e3 mm | OK, rel_force 0, rel_moment <= 9.3e-15 | nein |
| H2 Dreigelenkportal (bestimmt) Setzung v=-30 / Spreizung u=12 | OK, rel_force 3.9e-12 / 1.3e-12 | nein |
| H3 Portal eingespannt, Setzung 30 (unbestimmt) | OK 6.8e-14 | nein |
| H4 Zweifeld, geneigtes Rollenlager am Ende setzt 8 | OK 8.7e-15 | nein |
| H5 SSB geneigtes Rollenlager -40 Grad, Setzung +15 | OK 6.3e-13 | nein |
| H6 bestimmtes Fachwerk nur Temperatur | OK 6.3e-17 | nein |
| H7 SSB nur dT_M, Koordinatenoffset 5e7 mm | OK 0 | nein |
| H8 Kragarm nur Spitzenmoment 1e9, Offset -5e7 | OK 3.1e-13 | nein |
| H9 geneigter SSB nur Knotenmoment | OK 1.1e-16 | nein |
| H10 starr (1e8) + normal, weiche Feder 1e-2, Setzung 5 | OK 5.1e-15 (rcond 1.7e-9) | nein |
| H11 winziger Querschnitt A=I=1e-3, Setzung | OK 7.9e-20 | nein |
| H12 Offset 1e9 mm + Setzung 50 | OK 7.7e-15 | nein |
| H13 Setzung + Temperatur-Kombination | OK | nein |
| H14 Federlager mit vorgeschriebener Setzung | OK | nein |
| H15 Einspannung verdreht 0.01 rad | OK 3.2e-15 | nein |
| H16 Stuetze mit horizontaler Zwangsverschiebung 4 mm, ohne Last | OK | nein |
| n_gates G1 (Zweifeld 5..1e6 mm), G1b, G1c, G2a-c, G3a-c, G4a-g, G5-G9 | alle OK | nein |

Gesamt: 16 neue + 25 Altfaelle = 41 gueltige Modelle, 0 GateError/MechanismError zu Unrecht. (Erster Versuch H2 als Portal mit Gelenk + 3 Auflagerkomponenten war meine eigene Mechanismus-Fehlkonstruktion; korrekt als Dreigelenkportal wiederholt.)

### 3b. Echte Gleichgewichtsfehler (Zaehne; `g_teeth.py`, `g_teeth2.py`)

Methode: `fem2d.solve_case` per Monkeypatch umhuellt, Fehler `err = frac * P_ref` in R_y am Auflager addiert; kleinster erkannter Anteil `frac` (GateError).

| Modell | Floor / fsum (Kraftsumme) | kleinster erkannter Fehler / P |
|---|---|---|
| a SSB IPE300, q=-10 | Floor 0 (fku=0) | 1e-8 |
| b Kragarm IPE300, P=1000 | 77.3 N vs fsum 2000 N (4 %) | 1e-8 |
| e Zweifeld, Setzung 5 (R_B=2437 N) | - | 1e-8 |
| g Portal eingespannt, q + H | fku 140 N vs fsum ~1.2e5 | 1e-8 |
| f SSB Setzung 50 (Reaktionen 0), Fehler in N | Floor aktiv | 1e-3 N erkannt (kleinster getesteter Wert) |
| c Kragarm L/h=3000 (Rechteck 10x10) | fku 3.6e3 vs fsum 3e4 (Probe, alle DOF summiert) | 1e-5 |
| d Kragarm L/h=30000 | fku 3.6e5 ueberschreitet Last um Faktor 1.2 | 1e-3 |
| h starres Segment (A,I x1e8) + normal, P=1000 | Floor dominiert | 1e-2 |

- Fehler des Typs "Federreaktion Vorzeichen falsch" (R += 2 k u): `GateError rel_force 0.804, rel_moment 0.732`.
- Fehler im Feldpostprocessing (v am Stabende x1.000001): `GateError field_closure 1.0e-06`; x1.001 -> 1.0e-03.
- Schluss: Der Floor verdeckt in normal belasteten Modellen (IPE-Querschnitt, Portal, SSB, Zweifeld) nichts: Nachweisgrenze 1e-8 unveraendert. In extrem schlanken (L/h >= 3000) oder starr verbundenen Modellen steigt die Nachweisgrenze auf 1e-5 bis 1e-2 der Last (N7-7, MIN). Fehler, die K selbst betreffen (falsche Steifigkeit, symmetrisch), erkennt kein Gleichgewichtsgate (systembedingt; dafuer Benchmarks/B12).

## 4. Neue Befunde

| ID | Sev | Datei:Zeile | Beschreibung | Reproduktion | Fix-Vorschlag |
|---|---|---|---|---|---|
| N7-1 | MAJ | fem2d.py:189 (`check_model`), 283 (`_element`) | Unbekannte Schluessel werden nur bei Lasten und Lagern geprueft. Auf Element-, Knoten-, Material-, Querschnitts- und Top-Level wird ein Tippfehler still ignoriert: `releases` statt `release` laesst das Gelenk weg; `combination` statt `combinations` entfaellt komplett. | `i_new.py` N6b: Einspannung A + `releases:["phi_i"]` -> R_A=37500, R_B=22500, M_mid=2.25e7 (richtig mit Gelenk: 30000/30000/4.5e7), ohne Meldung. N7 `sec2`, N11 `combination`, `i_new2.py` Extra-Keys `nu`, `Iy`, `z` -> akzeptiert. | Whitelists je Ebene (`NODE_KEYS`, `ELEMENT_KEYS`, `MAT_KEYS`, `SEC_KEYS`, `TOP_KEYS`) wie `SUPPORT_KEYS`. |
| N7-2 | MAJ | fem2d.py:283 (`alpha=mat.get("alpha", 0.0)`), check_member_load Z.~255 | Temperaturlast bei Material ohne `alpha` (oder mit Tippfehler `alfa`) wirkt still als 0: Ergebnis "kein Zwang", Gates gruen. | `i_new.py` N8b: beidseitig eingespannt, dT_N=50, Material ohne alpha -> R=0, N=0. `i_new2.py`: `alfa` + dT_M=30 -> R_A=0, M0=0. | `temp`-Last: `alpha` in Material verlangen (ModelError), analog zu `h`. |
| N7-3 | MAJ | rfem_mapping.py:121-190 (`model_from_rfem`, `_load_from_rfem`, `_support_from_rfem`) | Mapper baut neue Dicts nur aus bekannten Schluesseln; Tippfehler werden still verworfen (Setzung, Feder, Gelenk, Trapez, Projektion). Ausgang ist ein gueltiges, aber anderes Modell. | `m_mapping.py` S1 `prescribd`, S2 `releases`, S3 `basiss`, S4 `q_2`, S5 `spring` -> alle ACCEPT mit Ergebnis des Modells ohne diese Eingabe; M26/M27 Extra-Keys akzeptiert. | Eingabe-Schluessel je Ebene gegen Whitelist pruefen (ValueError). |
| N7-4 | MIN | fem2d.py:189-250 (check_model/check_numbers), 512 (`run`) | Container-/Strukturtypen nicht geprueft -> rohe Exceptions statt ModelError. | `i_new.py`: nodes als dict, Knoten als String, material float, `release:None`, `mat:["S"]`, `el:["E1"]`, Lastfall/Last/Stuetze/Querschnitt falscher Typ, `run(None)`/`run(5)` -> AttributeError/TypeError; Koordinate 1e300 -> OverflowError; `release:["phi_i","phi_i"]` -> ReleaseError "releases [2, 2]" (irrefuehrend). | `_need(isinstance(...))` fuer Listen/Dicts je Ebene; Release-Duplikate ablehnen. |
| N7-5 | MIN | fem2d.py:287-295 (`_supports`) | Mehrfachlagerung desselben Knotens mit widerspruechlichem `prescribed`: letzter Wert gewinnt still (auch bei Federn). | `i_new.py` N10: v=-5 und v=-20 -> v_B=-20 ohne Meldung. | Konflikt als ModelError. |
| N7-6 | MIN | fem2d.py:512 (`run`), 492 (`np.linspace`) | `n_st` und `strict` ungeprueft: n_st=0 IndexError, -3 ValueError, 2.5/"5" TypeError; `strict="no"` gilt als True. n_st=1 wird nur zufaellig vom Gate abgefangen (GateError closure 2.0). | `i_new.py` N20-N24, N39. | `n_st >= 2` (int), `strict` bool pruefen. |
| N7-7 | MIN | fem2d.py:415 (`fku`), 421-430 (`equilibrium`) | Kraftfloor 1e-4 * k_max * |u|_max haengt von der groessten Axialsteifigkeit und der Biegeverformung ab, nicht nur von vorgeschriebenen Verschiebungen. Bei schlanken oder starr gekoppelten Modellen dominiert er und hebt die Nachweisgrenze auf 1e-5 (L/h 3000), 1e-3 (L/h 30000), 1e-2 (Starrglied 1e8). | `g_teeth.py` Zeilen c, d, h. | Floor nur aus vorgeschriebenen DOFs (k_Auflager * |u_pres|), 0 ohne `prescribed`; oder Floor nur anwenden wenn max(Σ|F|+|R|) < Floor. |
| N7-8 | MIN | rfem_mapping.py:121-190 | Mapper wirft rohe KeyError/TypeError/AttributeError bei fehlenden/falschen Schluesseln (q1 fehlt, el unbekannt, dof `uY`, `mat` fehlt, `supports` fehlt, Zahl als String). | `m_mapping.py` M8, M10, M11, M13-M15, M17-M19, M21-M25, M31. | Pflichtschluessel und Typen pruefen, ValueError mit ID. |
| N7-9 | MIN | benchmarks.py / test_rfem_mapping.py | Neue Pruefungen (V11-V16) decken Zaehne der Gates, `GateError`, `LoadOnReleasedDOF` und Mapper-Fehlpfade (N7-3, N7-8) nicht ab; Nullchecks weiter per "x+1 vs 1". | `grep GateError benchmarks.py` -> nur Gate-Import, kein Test, der GateError provoziert. | Monkeypatch-Test wie `g_teeth.py` als Benchmark; Mapper-Negativtests. |

Zaehlung neu: MAJ 3 (N7-1, N7-2, N7-3), MIN 6 (N7-4 .. N7-9).

## 5. Qualitaet (Kurzcheck)

| Pruefung | Ergebnis |
|---|---|
| `python3 -m mypy --ignore-missing-imports` je Skript | fem2d, benchmarks, rfem_mapping, test_rfem_mapping, b12_crosscheck: je "Success: no issues found in 1 source file" |
| Zeilen > 120 Zeichen (awk) | keine in allen 5 Skripten |
| Funktionen > 50 Zeilen / ohne Rueckgabetyp (AST) | keine |
| Eingabemutation durch `run` | nein (`i_new2.py`: input mutated False) |

## 6. Befehle (alle ausgefuehrt)

- `cp prev/checks/*.py checks/` und `sed` Pfade `review_n5` -> `review_n7`
- `cd /home/claude/review_n7/checks && python3 {a1_signs,a1_frame,a2_sympy,a3_releases,a5_cases,a5b_extras,a5b_extras_nostrict,a6_numerics,a6b_more,a6_resid_scan,n_incl,n_gates,a7_inputs,n_inputs,n_inputs2}.py`; FAIL-Zaehlung `grep -c FAIL` fuer a5/a1_signs/a3
- `cd .../fem2d-nexus/scripts && python3 benchmarks.py` (79/79), `python3 test_rfem_mapping.py` (6/6), `python3 b12_crosscheck.py` (9/9)
- Neu: `python3 g_fa.py`, `g_fa2.py`, `g_teeth.py`, `g_teeth2.py`, `i_new.py`, `i_new2.py`, `m_mapping.py`
- `python3 -m mypy --ignore-missing-imports <script>` (5x), `awk 'length>120'`, AST-Funktionslaengenpruefung

## 7. Hinweise / Annahmen

- Nicht geprueft: build_fem_index.py, query_fem_index.py, Quellenindex, references/*.md, SKILL.md-Aussagen.
- Dlubal-Regeln (RFEM) nicht gegen Dlubal verifiziert, nur rechnerische Konsistenz; Status "gegen RFEM nicht verifiziert" bleibt.
- Annahme: Mapper-Defaults "a ohne b -> b=L" und "type fehlt -> dist" sind beabsichtigt (kein Befund).
- LOG-Zeile: Protokoll dieses Runs = diese Datei; Archivierung in Drive/WORK nicht durchgefuehrt (Arbeit auf /home/claude/review_n7/ beschraenkt). Keine neuen Erkenntnisse zum Nutzer.
