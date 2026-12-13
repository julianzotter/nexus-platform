# DELTA-REVIEW v1.2
VERDICT: PASS (0 CRIT, 0 MAJ, 9 MIN). Eigener Code: /home/claude/fem_plan/delta_review/; Autor-Code nicht gelesen.

## Findings
| # | Sev | Abschn. | Befund | Evidenz | Fix |
|---|---|---|---|---|---|
| 1 | MIN | S2/T11/A3 | Federkraft k·u fehlt in Reaktionen, ΣF-Gate scheitert bei Federn | B11: Partition-ΣV=5 kN, Feder −5 kN | k·u als Reaktion ausgeben |
| 2 | MIN | K5 | „kein Lager“ mehrdeutig: B17-Auflagerknoten (u,v) würden nicht gesperrt, MechanismError. Knotenmoment auf Gelenkknoten nur „singulär“ | B17 ohne φ-Sperre: LinAlgError | „kein Lager/Feder auf φ-DOF“; eigener Fehler `LoadOnReleasedDOF` |
| 3 | MIN | K3 | Kein k_bb-Regularitätscheck | cond(k_bb)=1.8e16 bei {u_i,u_j}; ∞ bei 4 Biege-DOF | `ReleaseError` bei rcond<1e-12 |
| 4 | MIN | B15 | Nur Beträge, Vorzeichen fehlt; Q↔Qᵀ-Fehler unentdeckt | β=+30° (Rollrichtung (cosβ,sinβ)): H_A=+17.321 kN, N=−17.321 kN (Druck); β=−30° gespiegelt | Vorzeichen und β-Definition in B15 |
| 5 | MIN | B17 | L_b undefiniert | L_b=3000√2 → v=PL_b/EA=0.0375521 | L_b in Daten |
| 6 | MIN | R2-Gate | B13 braucht Solver/Lager (R3) | Reihenfolge | R2: Elementtest f*, B13 ab R3 |
| 7 | MIN | TL;DR | „12 Benchmarks“ ≠ A1 (B1–B11, B13–B20, C3) | Textvergleich | angleichen |
| 8 | MIN | §4 | Material.α, Section.h (3D h_y, h_z) für L4 nicht im Modell | L4 braucht α, h | Felder ergänzen |
| 9 | MIN | §2b | 3D-Lücken: (a) K5 label-weise reicht nicht (Rotationsblock rang-defizitär, nicht null, z. B. nur Torsion), Rang-/Nullraumkriterium nötig; (b) Protocol ohne `section_forces(x)`/`deflection(x)`, T12/T13 bleiben 2D; (c) keine Constraint-/Exzentrizitäts-Entität; (d) Lagersystem muss Translations- und Rotationstripel drehen | Strukturanalyse | Protocol erweitern, Constraint reservieren, K5 als Rangkriterium |

K5 gegen C2 widerspruchsfrei: gesperrt wird nur φ mit strukturell null Steifigkeit, Translationsmechanismen bleiben numerisch erkennbar. Für 2D-MVP fehlt keine zwingende Lager-/Knotenart.

## Run-Evidenz
Rel. Fehler gegen gerundete Planwerte; gegen Formel ≤1e-12.
| ID | Plan | eigen | rel. Fehler | PASS/FAIL |
|---|---|---|---|---|
| B13 M_A / R_B | 60 kNm / 20 kN | 60.000 / 20.000, M_Gelenk=0 | 5e-16 | PASS |
| B14 R_A / R_B / M_max | 10 / 20 / 23.094 | 10 / 20 / 23.094 (1 und 6 El.) | ≤1e-8 | PASS |
| B15 R_n / \|H_A\| | 34.641 / 17.321 kN | 34.641 / 17.321 | 4e-9 | PASS (#4) |
| B16 N / M | −135.576 kN / 7.019 kNm | −135.576 / 7.01904 | 0 / 6e-6 (Rundung) | PASS |
| B17 N / v | −7.0711 / 0.037552 | −7.0711 / 0.0375521 | 0 / 4e-6 (Rundung) | PASS |
| B18 | ≤1e-12 | 1.5e-16 | – | PASS |
| B19 R_A | 14.1667 kN | 14.1667 (verteilt und 1 Element) | 2e-9 | PASS |
| B20 R_A, M(a⁻), M(a⁺) | 1.6667 kN; 3.333/−6.667 kNm | identisch, s_mj=0 | ≤2e-8 | PASS |
| C3 | exakt | nur M(L)=s_mj bestätigt, Starrkörpertest nicht gelaufen | – | offen |

- B16-Vorzeichen: Einfeldträger mit ΔT_M=T_oben−T_unten=10 K ergibt v_mitte=+1.8 mm (hoch), Formel gleich; eingespannt M=+EIαΔT_M/h (Zug unten) stimmt.
- SymPy: L2 (Trapez, axial), f_T (Biegung, axial) aus Π und f_M=M₀·H′(a) stimmen mit §2a überein (Δ=0). Gauss 3-Punkt ist exakt (Grad 4).
