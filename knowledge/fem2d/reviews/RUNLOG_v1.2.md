---
name: 26_12_11_0935_ID06_REVIEW_FEM-EB-FRAME2D_MOE-LOOPS+RUNLOG_v1.2
doc_type: REVIEW-BUNDLE
version: v1.2.0
status: DONE (L1, L2, Delta-Review v1.2 PASS; Re-Review N1/N2 + C3 offen)
timestamp: "2026-12-11T08:53:00+01:00"
agent_id: ID06
plan: 26_12_11_0935_ID06_PLAN_FEM-EB-FRAME2D-IMPLPLAN_v1.3.0.md
registration_status: LEDGER-PENDING
---
# Review-Bundle + Run-Log FEM-EB-FRAME2D

## Run-Log (append-only)
| t | Run | Executor | Reviewer | Verdikt | Output | SHA-256 (12) |
|---|---|---|---|---|---|---|
| 08:33 | #0 Bestand Drive + Web/OpenAlex | ID06 (Opus) | — | — | Quellen | — |
| 08:35 | #1 Plan v0 | ID06 (Opus) | — | DRAFT | PLAN_v0.md | 3dfa0581583e |
| 08:37 | #2 L1 E1 Theorie (SymPy) | Subagent Sonnet | — | FAIL 4 MAJ/3 MIN | E1.md | 3ae027cf856c |
| 08:37 | #2 L1 E2 Numerik/Lizenz | Subagent Sonnet | — | FAIL 7 MAJ/3 MIN | E2.md | b3bfc592d321 |
| 08:37 | #2 L1 E3 V&V (eigener Solver) | Subagent Sonnet | — | FAIL 3 MAJ/3 MIN; B1–B8 PASS | E3.md, e3_solver.py | e1183459c4f7, 64962db8834d |
| 08:46 | #2 Self-Refine v1.0 | ID06 | E1–E3 Findings | — | PLAN_v1 | — |
| 08:48 | #0b FEM-INDEX v1.0.0 | ID06 | Closure | deterministisch | fem_index.* | 43522da7cc46 |
| 08:50 | #2 L2 Closure (frischer Kontext) | Subagent Sonnet | — | FAIL 0 OPEN, 1 MAJ/5 MIN | CLOSURE.md | 80a02b1aee1f |
| 08:53 | #2 Self-Refine v1.1 + Index v1.1.0 | ID06 | Run-Nachweis N1/N2/N4 | Fix belegt | PLAN_v1.1, fem_index.* | c71172eb676a, 055c82e3d32a |

Artefakte: build_fem_index.py 1ce9ac1fbcff · query_fem_index.py ed0baf607bcc · fem_index.sqlite 18a97f82c44d · linklist 9f57157cc95f
Merge-Regel: nur PASS bzw. per Lauf belegte Fixes gemergt; N1/N2 unabhängiger Re-Review durch ID03 in R1 offen.


---

# REVIEW E1 · Strukturmechanik/FEM-Theorie
VERDICT: FAIL

## Findings
| # | Sev | Abschnitt | Befund | Evidenz | Fix |
|---|---|---|---|---|---|
| 1 | MAJ | §5 B2/B3, Hinweis „knotenexakt" | Knotenexakt gilt nur für u, v, φ und Stabendkräfte (EI, EA konstant, konsistente Lasten), nicht für Feldwerte. B2/B3 prüfen w in Feldmitte. Bei 1 Element ist das kein Knoten. Reiner Hermite-Wert liefert B2 = 4/5 des Sollwerts (−20 %) und B3 = 0 statt 1.9233 mm (−100 %). Damit ist „rel. Fehler ≤1e-9" nicht erreichbar. | sympy: Hermite-only v(L/2)/v_exakt = 4/5 (B2). B3: φ=0 und v=0 an den Enden, also v(L/2)=0. | Mindestens 2 Elemente (Knoten in Feldmitte), oder w(x)=Hermite + q·x²(L−x)²/(24EI) (geprüft: EI·v⁗=q). „knotenexakt" auf Knotengrößen beschränken. |
| 2 | MAJ | T12, post.py | Die Vorzeichenabbildung Stabendkraft → Schnittgröße fehlt. s_m ist Moment am Stabende (CCW +). M=EI·v″ ist sagging +, wegen ε=u₀′−y·v″ mit y nach oben. Diese Konventionen sind in sich konsistent (T1–T4), aber nicht übersetzt. Ohne Übersetzung entstehen Vorzeichenfehler in M(x). | sympy, SS-Träger mit q: M(x)=−m_i+V_i·x+q·x²/2 ergibt q·x(x−L)/2. Das stimmt, M(L)=+m_j. Weiter V(x)=dM/dx=s_vi+q·x und N(x)=−s_ui−p·x (zugfest +). | In SPEC ergänzen: M(x)=−s_mi+s_vi·x+q·x²/2; V=s_vi+q·x; N=−s_ui−p·x; M(L)=+s_mj. |
| 3 | MAJ | T6/T7, element.py, §3 | f_eq gibt nur Gleichlast q⊥ an. Es fehlen: Axiallast p, f_eq_point (in element.py genannt, aber nicht definiert) und die Transformation von Streckenlasten bei schrägen Stäben. Eine globale Last q_g muss in (q_x, q⊥) lokal zerlegt werden. Beim Eigengewicht gilt q pro Lauflänge, Projektionslasten sind umzurechnen (q_Lauf = q_proj·cosα). T11 braucht f_p mit den assemblierten Ersatzlasten an gestützten FHG. | sympy: f_axial=[pL/2, 0, 0, pL/2, 0, 0]. Einzellast P bei a (b=L−a): [P b²(L+2a)/L³, P a b²/L², P a²(L+2b)/L³, −P a² b/L²] (Ordnung v_i, φ_i, v_j, φ_j). | f_l für q⊥, p und P(a) in SPEC aufnehmen. Last global → lokal zerlegen, dann f_g=Tᵀf_l. Eigengewicht per Lauflänge definieren. f_p in die Reaktionsformel einbeziehen. |
| 4 | MAJ | §5 B8 | B8 ist nicht eindeutig. Bei vertikalem P auf einem um 30° gedrehten Kragarm ist w⊥=P·cos30°·L³/3EI ≠ B1 und es gibt einen Axialanteil. „|w| identisch" ist dann falsch. | Rechnung: w⊥=0.866·41.031=35.53 mm; u=P·sin30°·L/EA=0.0266 mm. | B8 mit stabsenkrechter Last (mitgedreht) definieren, oder die Erwartung w⊥=P·cosα·L³/3EI und u=P·sinα·L/EA angeben. |
| 5 | MIN | T7, element.py | T und die 6×6-Einbettung sind nicht definiert. | Axial belegt Index 1,4; Biegung 2,3,5,6. | T=blockdiag(R,R), R=[[c,s,0],[−s,c,0],[0,0,1]], c=cosα, s=sinα. |
| 6 | MIN | T9/T10 | Vorzeichen von λ nicht festgelegt. Die KKT-Matrix ist indefinit, nicht SPD, daher gilt Cholesky nach T10 nur für die Partition. | Für L=Π+λᵀ(Cu−g) gilt K·u+Cᵀλ=f und damit R=−Cᵀλ. | R=−Cᵀλ festlegen (Basis für A4). Für KKT LU/LDLᵀ vorsehen. |
| 7 | MIN | §5 B6 | Die Randbedingung ist mehrdeutig. Die Werte gelten für beidseitig eingespannt mit einem Auflager um Δ gesenkt. | M=6EIΔ/L²=29.246 kNm, V=12EIΔ/L³=9.7487 kN (nachgerechnet, ok). | Randbedingung in der B6-Zeile ergänzen. |

## Run-Evidenz
`python3 /tmp/e1/chk.py` (sympy, Hermite aus §2, ξ=x/L):
- k_b=∫EI·H″ᵢH″ⱼ dx: Differenz zur Matrix im Plan = 0 (**True**). k_a=EA/L[1 −1;−1 1] bestätigt.
- f_udl=∫q·Hᵢ dx = [qL/2, qL²/12, qL/2, −qL²/12] stimmt mit dem Plan überein (**True**).
- SS-Träger: φ_i=qL³/24EI, φ_j=−qL³/24EI. s_e=k·d−f_eq=[−qL/2, 0, −qL/2, 0], Vorzeichen s_e=k_l·T·u−f_eq bestätigt.
- Hermite-Mittenwert/Exakt=4/5. Mit Korrekturterm q·x²(L−x)²/(24EI) gilt EI·v⁗=q.
- Handrechnung B1–B7 (IPE300, E=210000, I=8.356e7, L=6000): alle Sollwerte korrekt (u. a. 41.031 mm, 9.6167 mm, 29.246 kNm, 0.053107 mm).
- Nicht ausgeführt: Voll-FEM-Lauf (nicht Teil der Domäne); die Rotationsfälle B8 sind nur analytisch bewertet.

## Quellen
Keine URL abgerufen. Die Prüfung erfolgte symbolisch (sympy) und per Handrechnung. Die Quellen #1–#9 im Plan sind ungeprüft („unbelegt").

---

# REVIEW E2 · Numerik/Software
VERDICT: FAIL

## Findings
| # | Sev | Abschnitt | Befund | Evidenz | Fix |
|---|---|---|---|---|---|
| 1 | MAJ | §4 WP6, §8 A3 | Gate „ΣM ≤ 1e-9·max\|F\|“ mischt N und N·mm; B1 (10 El.) verfehlt es numerisch | ΣM-Residuum 2.98e-5 N·mm > 1e-5 (Lauf 2); ΣV 1.2e-9 N | ΣM-Gate: ≤1e-9·max\|F\|·L_char; Norm je Gleichungsart definieren |
| 2 | MAJ | §4 WP5, T10 | Mechanismuserkennung nicht spezifiziert; spsolve/np.linalg.solve liefern bei Mechanismus still Müll (max\|x\|≈5e13, keine Warnung); nur cho_factor wirft LinAlgError | Lauf 2: Pivotverhältnis splu 6e-18 vs. 2e-8 (ok); λmin/λmax 9e-19 | Vor Solve: splu-Pivotverhältnis oder eigvalsh(K_ff skaliert) → MechanismError; Residuum-Check nach Solve |
| 3 | MAJ | §8 A2/WP3 | Rangtest toleranzabhängig: erste echte Eigenwert 2850 = 8e-9·λmax, Nulleigenwerte ≈1e-16·λmax (−1.4e-5 negativ). Rel. Toleranz 1e-8 würde Rang falsch zählen | Lauf 1 (eigvalsh) | Rang-Tol = 1e-12·λmax festschreiben; matrix_rank-Default nicht verwenden |
| 4 | MAJ | T10, §3 | „SPD → Cholesky / sparse LU“: scipy.sparse.linalg hat kein sparse-Cholesky (nur splu/spsolve/factorized); dichte Variante: scipy.linalg.cho_factor/cho_solve | Lauf 3: dir(scipy.sparse.linalg) ohne chol/ldl | MVP dicht (cho_factor); sparse nur splu mit permc_spec="MMD_AT_PLUS_A"; Wahl in SPEC fixieren |
| 5 | MIN | T9/WP4 | KKT-System indefinit: cho_factor scheitert (LinAlgError); cond(KKT)=4.1e15 bei C=1, 6.6e9 bei C·1e6 | Lauf 1 | scipy.linalg.ldl oder splu; C auf diag(K)-Größenordnung skalieren |
| 6 | MIN | Konditionierung | cond(K_ff)=4.17e9 (N–mm, 10 El.); eps·cond=9e-7 > 1e-9 als Worst-Case-Schranke. Beobachtet: rel. Fehler 7e-13 (B1), 9e-14 (B2) → A1 1e-9 realistisch, aber nicht garantiert; Skalierung φ·L senkt cond auf 4.9e5. EA/L vs 12EI/L³ ≈ 1.9e6 vs 9.8e5 (kein Problem), Treiber ist Rotation/Translation (~L²) | Lauf 1 | Rotations-DOF skalieren oder Gate tol=max(1e-9, 10·eps·cond_est); gilt v. a. für Hypothesis-Zufallsrahmen (A6) |
| 7 | MAJ | Reproduzierbarkeit | Kein Versions-Pinning/Lockfile/Python-Version; Ergebnis-Hash von Floats nicht bitstabil (BLAS/Threads); PyNite 3.2.2-API weicht von 0.0.x ab (add_member(Iy=…) → TypeError) | Lauf 4; numpy 2.5.5, scipy 1.18.1 | uv/pip-compile-Lockfile; Hash über auf 12 signifikante Stellen gerundete Werte + Input-JSON; PyNite-Test in eigenem venv |
| 8 | MAJ | §0/A7 Coding-Constraints | `mypy --strict` scheitert an scipy (import-untyped, 4 Fehler); A7 sagt nur „mypy“. ≤50 Zeilen/Funktion: kein Prüfmechanismus (ruff lokal nicht installiert → Regelabdeckung unbelegt) | Lauf 5 | Stubs/`[[tool.mypy.overrides]]` festlegen; Zeilenlimit per eigenem AST-Check in pytest |
| 9 | MAJ | §0/§1 Lizenzen | Policy deckt nur GPL ab; OpenSees/OpenSeesPy ist keine OSI-Lizenz (s. u.); PyNite-Lizenz nur über Paketmetadaten belegt | Quellen #1–#6 | Policy: nur MIT-Code mit Attribution kopierbar; GPL/UC-Regents nur als optionales, nicht vendorisiertes Test-Orakel |
| 10 | MIN | §3/§4 | model.py, io.py (Schema, Hash) ohne WP; WP4+WP5 beide in solve.py; Input-Schema (IDs, Einheiten, Validierungs-Lib) fehlt; DOF-Bandbreite nicht adressiert (bei n<1000 DOF irrelevant; sonst reverse_cuthill_mckee) | Plan §3/§4 | WP0 um model/io erweitern; Schema-Felder in SPEC; Zufallsrahmen seeden (derandomize) |

## Lizenzen und Konsequenz (öffentliches Repo)
- CALFEM-Python: MIT → Kopieren mit Copyright-Hinweis zulässig; Herleitung trotzdem eigenständig.
- PyNite: MIT laut Paketmetadaten (PyNiteFEA 0.0.74, nicht LICENSE-Datei geprüft; Konfidenz mittel) → Orakel oder Kopie mit Hinweis.
- anaStruct: GPL-3.0 → nicht kopieren/vendorisieren (Repo würde GPL); nur optionales dev-Extra, nie im Kern-Import. Keine Rechtsberatung.
- OpenSeesPy: UC-Regents-Lizenz; frei für Forschung/Lehre/intern, kommerzielle Weitergabe lizenzpflichtig; Forum: umsatzrelevante Nutzung lizenzpflichtig (Forum, nicht verbindlich). Nur lokales Orakel, keine Binaries/Outputs im Repo, nicht in öffentlicher CI.

## Run-Evidenz
1. numpy 2.5.3 / scipy 1.18.1: IPE300-Kragarm, 10 El., N–mm, Hermite+Stab: cond(K_ff)=4.165e9; B1 w=41.03125213701 (rel. 6.7e-13), φ rel. 6.9e-13; cho_solve 1.2e-12; spsolve 1.7e-13; B2 rel. 9.3e-14; Partition vs. KKT 7e-13; cho_factor(KKT) → LinAlgError.
2. Mechanismus (nur u0,v0 gelagert) und ΣM-Residuum B1: siehe Findings 1–2.
3. `dir(scipy.sparse.linalg)`: kein chol/ldl. 4. PyNite 3.2.2: Kragarm 1 El. rel. 2e-16 zu EB (A6 machbar). 5. mypy 2.3.1 --strict + scipy: 4 Fehler.

## Quellen
#1, CALFEM PyPI, https://pypi.org/project/calfem-python
#2, CALFEM GitHub, https://github.com/calfem/calfem-python
#3, anaStruct eco, https://science.ecosyste.ms/projects/60313
#4, PyNite spec, https://eur.openeuler.openatom.cn/results/mywaaagh_admin/pypi/openeuler-22.03-x86_64/00056607-python-pynitefea/python-pynitefea.spec
#5, OpenSeesPy, https://github.com/OpenSeesPy-pip/openseespy-pip
#6, OpenSees Lizenz, https://openseesdocumentation.readthedocs.io/en/latest/developer/license.html
#7, OpenSees Forum, https://opensees.berkeley.edu/community/viewtopic.php?p=123878

---

# REVIEW E3 · V&V/Benchmarks
VERDICT: FAIL   (0 CRIT / 3 MAJ / 3 MIN)

## Findings
| # | Sev | Abschnitt | Befund | Evidenz | Fix |
|---|---|---|---|---|---|
| 1 | MAJ | 5 Hinweis, B2/B3 | "knotenexakt" gilt nur an Knoten. B2/B3 geben w_m an Feldmitte ohne Elementzahl vor. Bei 1 Element (Mitte kein Knoten) liefert die Hermite-Interpolation 7.6934 mm statt 9.6167 mm (Fehler 20.0 %). | Lauf: B2 1 El. rel 0.2000; 2/4/8 El.: 3.7e-16 / 1.5e-15 / 2.9e-14 | B2/B3: "gerade Elementzahl, Knoten in Feldmitte" vorschreiben. Hinweis: "exakt an Knoten (u,φ), Feldwerte nur über N/V/M-Rekonstruktion." |
| 2 | MAJ | 5, B8 | "B1 um 30° gedreht" nicht eindeutig. Bleibt P vertikal, ist \|v\| ≠ B1. Der Test wäre dann falsch FAIL. | Vertikallast-Variante: \|u_y\|=30.787 vs 41.031 mm (rel 0.2497). Last ⊥ Stab: rel 9.6e-14, PASS. | B8 definieren: P ⊥ Stabachse, Vergleich mit lokaler Querverschiebung und φ. Zusätzlich Fall "vertikale Last" mit Zerlegungsformel (N und V). |
| 3 | MAJ | 2 (f_eq), 5 | Lastvektor nur für q⊥ definiert. Axiale Streckenlast p (T3 nennt p) und Gleichlast in globaler Richtung (Eigengewicht auf Schrägstab/Stütze) fehlen. Kein Benchmark dafür. | Plan 2: f_eq=[0,qL/2,qL²/12,0,qL/2,−qL²/12]; B1–B8 haben keine Streckenlast auf geneigtem Stab | f_eq um p·L/2 erweitern. Neuer Benchmark B9: Schrägstab (30°), Gleichlast global-vertikal, Reaktionen aus Statik (ΣV=qL·cosα…) |
| 4 | MIN | 5, B6 | "eingespannt, Stützensenkung" unvollständig (welches Auflager, Vorzeichen). Werte M=6EIΔ/L², V=12EIΔ/L³ stimmen bei beidseitiger Einspannung, Δ am Ende. | Lauf B6: M 29.246 kNm, V 9.7487 kN, rel ≤2e-16 | Systemskizze/Randbedingungen angeben. |
| 5 | MIN | 8 A2, A3 | A2: Rangtoleranz fehlt. A3: "1e-9·max\|F\|" mischt N und Nmm. | Singulärwertverhältnisse: kleinster nichtnuller 3.6e-8, Null-Moden ≤2.2e-17  | A2: tol=1e-12·σmax. A3: Kräfte und Momente getrennt normieren (max\|F\|, max\|M\|). |

**Fehlende Benchmarks:** Portalrahmen mit Horizontallast (Fremdcode-Referenz CALFEM/PyNite, vor WP9 festlegen), Schrägstab mit Gleichlast (#3), Federlager (Diagonalterm), Einzellast im Feld (f_eq_point ohne Test); Fachwerk nur bei Stabelement im Scope. Tests gegen Formeln statt gerundete Tabellenwerte (41.031 vs 41.03125214). Tol. 1e-9 sinnvoll: Maximum 9.6e-14 (B8); 1e-6 für Fremdcode unbelegt.

## Run-Evidenz
Solver: /home/claude/fem_plan/e3_check/e3_solver.py (numpy, Partition, Hermite, konsistente Lasten; B2/B3: 2 Elemente)

| ID | Plan-Wert | FE-Wert | rel. Fehler | PASS/FAIL |
|---|---|---|---|---|
| B1 w, φ | 41.03125 mm; 1.0258e-2 | identisch | 1.2e-15 | PASS |
| B2 w_m, M_m | 9.6167; 45.0 | identisch | 3.7e-16 | PASS |
| B3 M_E, w_m | 30.0; 1.9233 | identisch | 1.2e-16 | PASS |
| B4 R_B, M_A | 22.5; 45.0 | identisch | 0 | PASS |
| B5 M_B, R_B | 45.0; 75.0 | identisch | 3.3e-16 | PASS |
| B6 M, V | 29.246; 9.7487 | identisch | ≤2e-16 | PASS |
| B7 u [mm] | 0.053107 | 0.0531067 | 0 | PASS |
| B8 w, φ (Last ⊥) | 41.031 | 41.03125 | 9.6e-14 | PASS |

Checks:
- (a) Rang-Defizit: ungelagert (4 El., n=15) Rang 12, Defizit 3. OK.
- (b) Gleichgewicht, Portal mit H=20 kN, Gleichlast auf Riegel: ΣH 1.5e-10 N, ΣV 3.9e-10 N, ΣM −6.9e-7 Nmm (max Reaktion 3.4e7). OK.
- (c) Lagrange = Partition: max Δu/max u 1.1e-14. λ = −R (Vorzeichenkonvention festlegen). OK.
- (d) "knotenexakt": B2 mit 2/4/8 El.: w_m-Fehler 3.7e-16 / 1.5e-15 / 2.9e-14 (wächst leicht mit Elementzahl, Konditionierung), M 3e-16…2.6e-14. An Knoten bestätigt; im Feld mit 1 El. nicht (20 %, #1).
- (e) Feldmoment aus Stabendkräften: M(x)=V_i·x−q·x²/2 mit V_i aus Stabendkraft; x=L/8: 19687500.000000086 vs 19687500 Nmm; Feldmitte aus R_A: rel 9.6e-15. OK.

## Quellen
Keine URLs abgerufen; Referenzwerte durch eigenen Lauf und Standardformeln (Balkentafel) bestätigt, Plan-Quellenliste #1–#9 nicht geprüft.

---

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


## Run-Log Fortsetzung (append-only)
| t | Run | Executor | Reviewer | Verdikt | Output | SHA-256 (12) |
|---|---|---|---|---|---|---|
| 08:58 | Peer-Review ID04-Plan (T1–T4) | ID06 | — | ID04 FAIL 3 CRIT/8 MAJ/5 MIN | WORK 1i1jB06P… | 285182dfcc1b |
| 09:05 | Scope-Update ID01 → v1.2 + Autor-Lauf B13–B20 | ID06 | — | 18/18 PASS | proto_v12.py, run_v12.py | 1c7c3f81b546, fa55b2980fec |
| 09:06 | FEM-INDEX v1.2.0 (23 Quellen) | ID06 | Delta | deterministisch | fem_index.* | fa2eb06381e7 |
| 09:09 | Delta-Review v1.2 (frischer Kontext, eigener Solver) | Subagent Sonnet | — | PASS 0/0/9 MIN | DELTA_v12.md | eeae4edfb802 |
| 09:12 | Self-Refine v1.2 (9 MIN) | ID06 | Delta-Findings | eingearbeitet | PLAN v1.2.0 | b1770115b89e |
Offen: Re-Review N1/N2 (ID03, R1); C3 Starrkörpertest (R5).

---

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



## Run-Log Fortsetzung (append-only)
| t | Run | Executor | Reviewer | Verdikt | Output | SHA-256 (12) |
|---|---|---|---|---|---|---|
| 09:20 | Eingang ID04 Deep Research (Review v1.1) + ID04 Feedback (ACK + Gegen-Audit) | ID04 | — | Conditional Pass | Chat-Anhänge | — |
| 09:30 | Gegenprüfung: dpocon-Signatur, rcond, SymPy u_p, V-Vorzeichen, PyPI/sdist-Lizenzen, OpenAlex Tong/OpenSeesPy | ID06 | — | 9 übernommen / 5 zurück / 1 abgelehnt | Antwort WORK | a131433891fb |
| 09:33 | FEM-INDEX v1.3.0 (24 Quellen, Lizenzfelder) | ID06 | — | deterministisch | fem_index.* | 6f00694aa4ff |
| 09:35 | Plan v1.3.0 | ID06 | ID04-Befunde | eingearbeitet | PLAN | 16a6ebaaca09 |
Offen: unabhängige Prüfung der v1.3-Änderungen (Lizenzfelder, Mechanismus-Vorcheck, u_p) durch ID03 in R1; Ledger-Eintrag.

LOG: protokolliert in USECASES/FEM-EB-FRAME2D-MATRIX-SOLVER (Bundle v1.2, Vorversionen in _ALT) + Status in WORK.
#EOF
