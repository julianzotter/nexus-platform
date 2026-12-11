# CLOSURE-REVIEW Loop 2
VERDICT: FAIL (0 OPEN aus v0; 1 neues MAJ: B10/T12-T13 Punktlast)

## Finding-Status
| Finding | Status | Evidenz |
|---|---|---|
| E1-1 / E3-1 knotenexakt, B2/B3 | CLOSED | §2 Z.74, B2/B3 "≥2 El." (Z.120-121), T13 |
| E1-2 Vorzeichen s_e→M | CLOSED | T12 Z.64 |
| E1-3 / E3-3 Lasten p, P(a), global | CLOSED | Z.70-73, T11, B9; Pkt-Last-Nachlauf s. N1 |
| E1-4 / E3-2 B8 | CLOSED | B8a/B8b Z.126-127 |
| E1-5 T | CLOSED | T7 Z.59 |
| E1-6 λ-Vorzeichen | CLOSED | T9 Z.61 (R=−Cᵀλ), T10 LDLᵀ |
| E1-7 / E3-4 B6 | CLOSED | Z.124 |
| E2-1 / E3-5 Gate N vs Nmm | CLOSED | §3 Z.82 getrennt F/M |
| E2-2 Mechanismus | CLOSED | §3 Z.80, C2; Rest N2 |
| E2-3 Rangtoleranz | CLOSED | §3 Z.81 |
| E2-4 sparse-Cholesky | CLOSED | §3 Z.77 |
| E2-5 KKT indefinit | CLOSED | §3 Z.78 |
| E2-6 Kondition | CLOSED | §3 Z.79/82; Rest N3 |
| E2-7 Reproduzierbarkeit | CLOSED | §4 Z.99, WP9 eigenes venv |
| E2-8 mypy/50 Zeilen | CLOSED | Z.99, test_function_length.py, A7 |
| E2-9 Lizenzen | CLOSED | §1 Z.38 |
| E2-10 model/io/Schema | CLOSED | R1/WP0 Z.104, Z.89-90 |
| E3 fehlende Benchmarks | CLOSED | B9-B12 |

## Neue Findings
| # | Sev | Abschnitt | Befund | Evidenz | Fix |
|---|---|---|---|---|---|
| N1 | MAJ | T12/T13, B10 | w_P unter P im Element nicht ableitbar: T13 hat v_p nur für q=const, T12 ohne P-Term | Hermite-only v(a)=−1.5760 vs −2.0262 mm (−22 %) | v_p bzw. M(x) für P(a) stückweise ergänzen (Integration M/EI ab Endwinkel), oder B10-w_P mit Knoten bei a |
| N2 | MIN | §3 Mechanismus | cho_factor wirft nicht verlässlich: Mechanismus n=10/100/1700 DOF liefert Müll ohne Fehler, nur n=500 warf. n>2000: nur Residuum, Schwelle fehlt | Lauf (rel. Residuum 504/13/0.5) | Residuum-Tol (z. B. 1e-8) fixieren; rcond (dpocon) für alle n |
| N3 | MIN | §3 tol | cond_est vor/nach Skalierung offen: 4.2e9 → tol 9e-6; 5.3e4 → 1e-9 | Lauf 10 El. | cond_est = skaliert festschreiben |
| N4 | MIN | query_fem_index.py | Bindestrich-Terme ("Bernoulli-Euler", "T1-T12", "e3-solver") → OperationalError | Lauf | Term als Phrase quoten |
| N5 | MIN | §3/§6 | L_char undefiniert; Lastvorzeichen B2-B5 (q abwärts) vs SPEC q_y=+y nicht benannt | §2 Z.49 vs §6 | L_char=max. Stablänge; "q abwärts = −q_y" |
| N6 | MIN | Index | anaStruct/OpenSees "VER(E2)" stützt sich auf Sekundärquellen (ecosyste.ms), eigene Regel "Primärquelle Pflicht" | E2 Quellen #3,#6 | CHK bis Primärbeleg |

## Run-Evidenz
Eigener FE (numpy, Hermite+Stab, konsistente Lasten, Partition; IPE300, N-mm):
| ID | Plan | eigen | rel. Fehler |
|---|---|---|---|
| B8b w⊥ / u | 35.5341 / 0.026553 | 35.534107 / 0.0265534 | 1e-13 / 1e-12 |
| B9 M_m (4 El. und 1 El. via T12) | 38.971 kNm | 38.97114 | 7e-15 |
| B9 R_v / R_h | 30.0 kN / 0 | 30.000 / 5e-10 N | 3e-14 |
| B10 M_P | 13.333 kNm | 13.33333 | 0 |
| B10 w_P (1 El., Feldintegration) | 2.02623 | 2.026235 | 2e-16; Hermite-only −22 % (N1) |
| B11 w (Feder 3EI/L³, 1 und 2 El.) | 20.5156 | 20.51563 | 2e-16 |
Vorzeichen T12/T13 mit §2 hergeleitet: M=−s_mi+s_vi·x+q·x²/2, V=dM/dx, N=−s_ui−p·x, M(L)=s_mj; v_p erfüllt EI·v⁗=q, v=v′=0 an Enden: konsistent. §3 sonst widerspruchsfrei.

Index: 2× Build in getrennte Verzeichnisse: jsonl/sqlite/md byte-identisch, auch zu ausgelieferten out/; SHA 43522da7cc46… = Plan §1a; 18 Quellen/96 Links; FTS ("hermite", "opensees", "B12") ok; Seed (alle/Domain vv) ok; alle 9 Funktionen ≤24 Zeilen, Type Hints vollständig, mypy --strict ohne Fehler.  Schwächen: N4, N6.
