# Benchmarks (benchmarks.py) – Stand 2026-12-11

Daten: IPE300, E=210000 N/mm², A=5380 mm², I=8.356e7 mm⁴, h=300 mm, L=6000 mm, q=10 N/mm, P=10 kN. Toleranz rel. 1e-9.

| ID | Sollwert (Formel) | Ergebnis | rel. Fehler | Verdikt |
|---|---|---|---|---|
| B1 v_tip | -4.103125e+01 | -4.103125e+01 | 5.2e-16 | PASS |
| B1 phi_tip | -1.025781e-02 | -1.025781e-02 | 3.4e-16 | PASS |
| B2 v_mid (2 El.) | -9.616700e+00 | -9.616700e+00 | 3.7e-16 | PASS |
| B2 M_mid | 4.500000e+07 | 4.500000e+07 | 3.3e-16 | PASS |
| B2 v_mid 1 El. Feld (T13) | -9.616700e+00 | -9.616700e+00 | 1.8e-16 | PASS |
| B3 M_end | -3.000000e+07 | -3.000000e+07 | 2.5e-16 | PASS |
| B3 v_mid | -1.923340e+00 | -1.923340e+00 | 1.2e-16 | PASS |
| B4 R_B | 2.250000e+04 | 2.250000e+04 | 0.0e+00 | PASS |
| B4 M_A | -4.500000e+07 | -4.500000e+07 | 1.7e-16 | PASS |
| B5 M_B | -4.500000e+07 | -4.500000e+07 | 6.6e-16 | PASS |
| B5 R_B | 7.500000e+04 | 7.500000e+04 | 0.0e+00 | PASS |
| B6 |M| | 2.924600e+07 | 2.924600e+07 | 0.0e+00 | PASS |
| B6 |V| | 9.748667e+03 | 9.748667e+03 | 1.9e-16 | PASS |
| B7 u | 5.310674e-02 | 5.310674e-02 | 0.0e+00 | PASS |
| B8a v_local | -4.103125e+01 | -4.103125e+01 | 4.8e-15 | PASS |
| B8b v_local | -3.553411e+01 | -3.553411e+01 | 4.8e-15 | PASS |
| B8b u_local | -2.655337e-02 | -2.655337e-02 | 5.9e-14 | PASS |
| B9 M_mid | 3.897114e+07 | 3.897114e+07 | 7.6e-16 | PASS |
| B9 R_vA | 3.000000e+04 | 3.000000e+04 | 2.4e-16 | PASS |
| B9 R_hA/R_vA (=0) | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| B10 M_P | 1.333333e+07 | 1.333333e+07 | 1.4e-16 | PASS |
| B10 v_P (1 El., T13) | -2.026235e+00 | -2.026235e+00 | 0.0e+00 | PASS |
| B11 v_tip | -2.051563e+01 | -2.051563e+01 | 3.5e-16 | PASS |
| B13 M_A | -6.000000e+07 | -6.000000e+07 | 7.5e-16 | PASS |
| B13 R_C | 2.000000e+04 | 2.000000e+04 | 0.0e+00 | PASS |
| B13 M_hinge/M_A (=0) | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| B14 R_A | 1.000000e+04 | 1.000000e+04 | 1.8e-16 | PASS |
| B14 R_B | 2.000000e+04 | 2.000000e+04 | 0.0e+00 | PASS |
| B14 M_max | 2.309401e+07 | 2.309401e+07 | 0.0e+00 | PASS |
| B15 H_A | 1.732051e+04 | 1.732051e+04 | 2.1e-16 | PASS |
| B15 N | -1.732051e+04 | -1.732051e+04 | 2.1e-16 | PASS |
| B16 N | -1.355760e+05 | -1.355760e+05 | 0.0e+00 | PASS |
| B16 M | 7.019040e+06 | 7.019040e+06 | 0.0e+00 | PASS |
| B17 N | -7.071068e+03 | -7.071068e+03 | 0.0e+00 | PASS |
| B17 v_apex | -3.755214e-02 | -3.755214e-02 | 5.5e-16 | PASS |
| B18 superposition | -1.218115e+01 | -1.218115e+01 | 0.0e+00 | PASS |
| B19 R_A | 1.416667e+04 | 1.416667e+04 | 2.6e-16 | PASS |
| B20 R_A | 1.666667e+03 | 1.666667e+03 | 2.7e-16 | PASS |
| B20 M(a-) | 3.333333e+06 | 3.333333e+06 | 5.0e-13 | PASS |
| B20 M(a+) | -6.666667e+06 | -6.666667e+06 | 2.5e-13 | PASS |
| C1 rank deficit | 3.000000e+00 | 3.000000e+00 | 0.0e+00 | PASS |
| C1 |k d_rigid|/|k| (=0) | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| C2 MechanismError raised | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| C3 phi_tip | 3.419271e-03 | 3.419271e-03 | 2.5e-16 | PASS |
| C3 v_tip | 1.025781e+01 | 1.025781e+01 | 3.5e-16 | PASS |
| C3 M const (mid) | 1.000000e+07 | 1.000000e+07 | 5.6e-16 | PASS |
| B21 R_B propped | 1.215000e+03 | 1.215000e+03 | 3.9e-14 | PASS |
| B21 M(0) propped | 1.071000e+07 | 1.071000e+07 | 2.1e-15 | PASS |
| B21 M under load | 5.103000e+06 | 5.103000e+06 | 1.2e-14 | PASS |
| B22 R_A projection | 1.039230e+03 | 1.039230e+03 | 2.2e-16 | PASS |
| B22 M_mid projection | 1.350000e+06 | 1.350000e+06 | 0.0e+00 | PASS |
| B23 spring reaction | 5.000000e+03 | 5.000000e+03 | 3.6e-16 | PASS |
| B24 R_B settlement | -1.218583e+03 | -1.218583e+03 | 5.6e-16 | PASS |
| B24 M(0) settlement | -7.311500e+06 | -7.311500e+06 | 0.0e+00 | PASS |
| B25 v_tip rot. spring | -4.823125e+01 | -4.823125e+01 | 2.9e-16 | PASS |
| B26 v_tip L/h=1000 | -1.904762e+03 | -1.904762e+03 | 1.3e-15 | PASS |
| B27 v_mid temp gradient | 3.600000e+00 | 3.600000e+00 | 2.5e-16 | PASS |
| V1 key typo q -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V2 unknown type -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V3 unknown dir -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V4 Px with global dir -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V5 a > L -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V6 a >= b -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V7 dT_M without h -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V8 zero length -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V9 unknown LC in combination | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V10 ReleaseError [u_i,u_j] | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| F2 R_A global point load | 7.000000e+03 | 7.000000e+03 | 0.0e+00 | PASS |
| F4 stiff portal solves | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| F9 long member [phi_i,v_j] solves | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| B28 settlement determinate v_B | -5.000000e+01 | -5.000000e+01 | 0.0e+00 | PASS |
| B28 settlement determinate |R|+1 | 1.000000e+00 | 1.000000e+00 | 7.3e-12 | PASS |
| B28 settlement determinate phi | -8.333333e-03 | -8.333333e-03 | 2.1e-16 | PASS |
| V11 NaN load -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V12 string load -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V13 bool load -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V14 duplicate element id -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V15 combination name = load case -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V16 negative h -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V17 element key typo 'releases' -> raises | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V18 model key typo 'combination' -> raises | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V19 temperature without alpha -> raises | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V20 two support entries one node -> raises | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V21 moment on released node -> raises | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| V22 n_st=1 -> ModelError | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |
| G1 gate catches 1e-6 equilibrium error | 1.000000e+00 | 1.000000e+00 | 0.0e+00 | PASS |

Summe: 86/86 PASS (v0.5, nach Reviews N1, N5, N7).

Formeln: B1 PL³/3EI, PL²/2EI · B2 5qL⁴/384EI, qL²/8 · B3 −qL²/12, qL⁴/384EI · B4 3qL/8, −qL²/8 · B5 −qL²/8, 10qL/8 · B6 6EIΔ/L², 12EIΔ/L³ · B7 PL/EA · B8 P·cosα·L³/3EI, P·sinα·L/EA · B9 gL²cosα/8, gL/2 · B10 Pab/L, Pa²b²/(3EIL) · B11 P/(k+3EI/L³) · B13 Gerberträger M_A=−60 kNm, R_C=20 kN · B14 qL/6, qL/3, qL²/(9√3) · B15 R_n sinβ · B16 −EAαΔT, EIαΔT/h · B17 −P/(2 sin45°), P·L_b/(2EA sin²45°) · B18 Superposition · B19 Teil-+Einzellast · B20 Einzelmoment · C1 Rang-Defizit 3 · C2 MechanismError · C3 konstante Krümmung.

Ergänzt v0.3 (Review N1 F8): B21 Kragarm-Einfeld mit Einzellast bei 0.3L (R_B = Pa²(3L−a)/2L³, M_A = Pab(L+b)/2L²) · B22 Schrägstab, Last je Grundrissprojektion (R = wLcosβ/2, M = w(Lcosβ)²/8) · B23 Federreaktion kP/(k+3EI/L³) · B24 Setzung (R_B = 3EIδ/L³, M_A = 3EIδ/L²) · B25 Drehfeder (v = −P(L³/3EI + L²/kφ)) · B26 L/h = 1000 · B27 Temperaturgradient (v_mid = αΔT L²/8h) · V1–V10 Eingabefehler → ModelError/ReleaseError · F2 globale Einzellast am Schrägstab · F4 axialsteifer Rahmen ohne Fehlalarm · F9 langer Stab mit [φ_i, v_j].

Ergänzt v0.4 (Review N5): B28 reine Setzung am statisch bestimmten System (Starrkörper, R = 0, φ = δ/L) · V11–V16 NaN, String, Bool, doppelte Element-ID, Kombinationsname = Lastfall, negative Höhe → ModelError.

Ergänzt v0.5 (Review N7): V17–V20 Schlüssel-Tippfehler (Element, Modell), Temperatur ohne alpha, doppelte Lagereinträge → ModelError · V21 Knotenmoment auf Gelenkknoten → LoadOnReleasedDOF · V22 n_st < 2 · G1 eingeschleuster Gleichgewichtsfehler 1e-6·P → GateError.
## B12 Fremdcode-Vergleich (b12_crosscheck.py, Run N2 2026-12-11)

Orakel: PyNiteFEA 3.2.2 (MIT), calfem-python 3.6.16 (MIT). Metrik: max. Abweichung / fallbezogene Größenordnung (Kräfte F, Momente max(|M|, F·L), Verschiebungen max(|u|, |φ|·L)). Toleranz 1e-6.

| Fall | Orakel | max. rel. Abw. | Verdikt |
|---|---|---|---|
| C1_two_span | PyNite | 4.1e-16 | PASS |
| C2_portal | PyNite | 6.1e-14 | PASS |
| C3_portal_hinge | PyNite | 2.9e-14 | PASS |
| C4_inclined_trapez | PyNite | 6.0e-16 | PASS |
| C5_truss | PyNite | 3.4e-16 | PASS |
| C6_spring_settlement | PyNite | 2.9e-16 | PASS |
| C1_two_span | calfem | 4.3e-16 | PASS |
| C2_portal | calfem | 2.6e-14 | PASS |
| C6_spring_settlement | calfem | 4.3e-16 | PASS |

Vorzeichen-Mapping: {'PyNite:sign_M': [-1], 'PyNite:sign_V': [1], 'PyNite:sign_N': [-1], 'calfem:sign_M': [1]} – PyNite Mz = −M (Kern), PyNite axial = −N (Druck +), PyNite Fy = V; calfem M = M.
