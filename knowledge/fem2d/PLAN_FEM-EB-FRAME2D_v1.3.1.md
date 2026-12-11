---
name: FEM-EB-FRAME2D-IMPLPLAN
doc_type: PLAN
version: v1.3.1
status: ENTSCHIEDEN – ID01 GO 2026-12-11 15:42 für Q3, QA, QB, QC (Empfehlung ID06=ID04); Prototyp fem2d 46/46 PASS; Fremd-Review ID03 + B12 laufen
timestamp: "2026-12-11T15:45:00+01:00"
agent_id: ID06
tasks_done: #0 Bestand+Recherche+FEM-INDEX v1.2 (SQLite/JSONL), Plan v0, MoE-Review E1/E2/E3 + Closure (L1/L2), Scope-Update v1.2 (2D-MVP/3D-ready, Modellbildung, Lasten) + Delta-Review PASS
tasks_open: Run N1 Review ID03; Run N2 B12 PyNite/calfem; Run N3 RFEM-Mapping-Schicht (QA) + Einheiten-I/O (QB); HBV-Cross-Check; R9 3D
problems: keine Blocker; L1 14 MAJ, L2 1 MAJ, Delta 9 MIN, ID04 6 Punkte eingearbeitet (§10); N1/N2-Fix nur autorseitig belegt; Ledger-Eintrag fehlt
open_questions: keine offenen ID01-Entscheide; Q1/Q2 (09:01) und Q3/QA/QB/QC (15:42) ENTSCHIEDEN
result: Plan prüffähig; B1–B11 + B13–B20 unabhängig nachgerechnet (rel. ≤1e-12 gegen Formel)
registration_status: LEDGER 0294–0296 (nexus-platform), file-registry PENDING
---

# Implementierungsplan: Matrix-FEM (Lagrange + Bernoulli) in Python — v1.2

## TL;DR
- Workflow: #0 Preparsing/Source-Inventory (FEM-INDEX) → #1 Plan v0 → #2 MoE-Review-Loops (getrennte Runs) + Self-Refine → v1.
- 2D-Stabwerke (Rahmen, Durchlaufträger, Fachwerke), 3 DOF/Knoten (u, v, φ), Euler-Bernoulli, linear-elastisch, Theorie I. O.; Datenmodell/DOF-Registry 3D-fähig (6 DOF später ohne Umbau).
- Baustatische Modellbildung im MVP: Auflager S1–S4 (starr, Feder, geneigt, Setzung), Knoten-/Stabendbedingungen K1–K5 (Gelenke via Kondensation, Fachwerk), Lastkatalog L1–L6 + Lastfälle/Kombinationen (§2a).
- Herleitung: Π → δΠ=0 → Hermite/Lagrange-Ansatz → k, f → Tᵀ k T → Assemblierung → Partition (+ Lagrange-Multiplikatoren als Kontrollweg).
- 12 Arbeitspakete, 8 Implementierungs-Runs, je Run Executor ≠ Reviewer.
- Abnahme binär: 20 Benchmarks (B1–B20) + 3 Kontrollfälle (C1–C3) + Gleichgewicht + Rang + Fremdcode-Δ.

## 0 Scope · Intent · Main Goals · Constraints
- **Intent:** eigenes, auditierbares FEM-Kernmodul; Theorie → Code lückenlos rückverfolgbar ("KI plant – Python rechnet").
- **MG1** Herleitung aus Strukturmechanik in Matrixnotation (SymPy-Beweis).
- **MG2** Python-Solver 2D-Rahmen, numerische Gleichungslösung.
- **MG3** Validierung: analytisch + 2 unabhängige Orakel (E3-Prototyp, PyNite).
- **Constraints:** N–mm intern; Python 3.12; Type Hints; Funktionen ≤50 Zeilen (AST-Check); deterministisch; ΣH=ΣV=ΣM=0 Pflichtcheck; Reuse vor Neubau.
- **In Scope MVP (Entscheid ID01 2026-12-11 09:01):** 2D-Systeme + baustatische Modellbildung (Auflager-, Knoten-, Stabendbedingungen) + Lasten (§2a).
- **Vorbereitet, nicht MVP:** 3D-Rahmenelement 12×12 (GJ, Iy, Iz, Orientierung), Kopplungen/Exzentrizitäten (Constraint-Matrix C, KKT-Pfad vorhanden), Winkler-Bettung, Federgelenke.
- **Out of Scope:** P-Δ/Th. II. O., Imperfektionen, Timoshenko, einseitige Lager (nichtlinear), Dynamik, Flächentragwerke, Bemessung, EC0-Kombinationsbeiwerte (nur Faktor-Input).
- **Annahme „Lagrange“** (nicht spezifiziert → so entschieden): (a) Lagrange-Prinzip Π→min (≙ PvV), (b) Lagrange-Ansatz linear für Längsdehnung, (c) Lagrange-Multiplikatoren als 2. Lagerweg.

## 1 Bestand / Reuse
- Drive: kein Stabwerks-FEM-Solver; HBV-Diskretmethode (`hbv_discrete_matrix.py`, `hbv_discrete_solver.py`) → nur Code-Muster (Dataclasses, Docstrings).
- SILOFEM++ (Diss. 2008): nicht im Drive gefunden → nicht nutzbar.
- Nachtrag (Lücke ID06-#0, gefunden durch ID04, geprüft): `12_hbv_fem_validation.py` (1D-Balken, 4×4) – **defekt**: EI in N·mm² mit L[m]/q[kN/m] → w Faktor 1e9 falsch; nicht wiederverwenden. `13_…_plot.py` (Plot), `14_FEM_REFERENCE_MODEL.md` (6 Phasennamen, KB-Prozess), `rfem6_model_export.json`/`rfem6_mcp_bridge.py` (RFEM 6.06, global_z_down, 3 Duplikate) → I/O-Mapping-Referenz.
- **Neu verfügbar:** `e3_solver.py` (unabhängiger Review-Prototyp, B1–B8 bestanden) → Test-Orakel #1, nicht Kerncode.
- **Lizenzpolicy (öffentliches Repo nexus-platform, Stand v1.3):** calfem-python (MIT, PyPI 3.6.16) und PyNite (MIT, PyPI 3.2.2) = PERMISSIVE → B12-Orakel in der Repo-Testsuite, Kopie nur mit Copyright-Hinweis, Kern selbst herleiten. anaStruct = LGPL-3.0 laut LICENSE.txt im sdist 1.7.1, PyPI-Metadaten aber GPL-3.0-or-later (Widerspruch) → WEAK_COPYLEFT, nur unverändert und dev-only, nie vendorisieren. OpenSees/OpenSeesPy = UC-Regents, nicht kommerziell → RESTRICTED_NC / DO-NOT-BUNDLE, nur lokaler Handvergleich, nicht in CI. Paper-Lizenz (CC-BY) ≠ Software-Lizenz. Keine Rechtsberatung.

## 1a #0 PREPARSING · SOURCE-INVENTORY → FEM-INDEX (durchgeführt)
- **Ablauf:** Drive-Bestand (Keyword-Suche) → Web/OpenAlex-Recherche → Quelleninventar → FEM-INDEX → Seed-Export für jeden Folge-Run.
- **Speicher:** SQLite + FTS5 (`fem_index.sqlite`, Tabellen sources/sources_fts/links/meta) + `fem_index.jsonl` (ML-lesbar, deterministisch, SHA-256 in meta) + `fem_index_linklist.md`.
- **Begründung SQLite statt Chroma/pgvector:** 18 Quellen, 96 Links → kein Embedding nötig; dateibasiert, Drive-/Git-tauglich, analog AnythingSearch.db. Upgrade-Pfad: JSONL → Chroma/pgvector ohne Schemaänderung.
- **Stand v1.3.0:** 24 Quellen, Lizenzfelder getrennt vom Quellenstatus (license_spdx, license_status, license_evidence); JSONL = SSoT, SQLite deterministisch daraus gebaut. **Inhalt v1.0.0:** 18 Quellen (3 Drive, 15 Web/Repo/Paper/Artefakt; Status VER/CHK), 96 generierte Such-URLs (8 Queries × 12 Engines: OpenAlex, arXiv, Scholar, CORE, BASE, Semantic Scholar, ScienceDirect, IEEE, MDPI, repositUm TU Wien, site:tugraz.at, GitHub; Status GEN = nicht abgerufen).
- **Nutzung:** `query_fem_index.py <db> search "hermite"` · `query_fem_index.py <db> seed [domain]` → kompakter MD-Seed (#NR, NAME, URL | Status | Planbezug).
- **Gate:** Build deterministisch (2× Build → identische Bytes, geprüft); v1.3.0: 24 Quellen, jsonl_sha256 `6f00694aa4ff…`; FTS-Freitext wird als Phrase gequotet (Bindestrich-Terme).
- **Status-Regel:** VER nur mit Primärbeleg; Lizenz anaStruct/OpenSees/PyNite = CHK bis LICENSE-Datei geprüft (R1).

## 2 Theorie-Kette (CoT, Formeln vor Zahlen)
**Konventionen (SPEC, verbindlich):** global X→, Y↑, φ CCW+; lokal x: i→j, y = 90° CCW zu x; Lasten q_y, p_x positiv in lokal +y/+x; Stabendkräfte s_e = Kräfte der Knoten auf den Stab, lokale Achsen, CCW+; Schnittgrößen: N Zug+, M positiv bei Zug an Faser −y („sagging“), V = dM/dx. Schnittgrößen N, V, M sind damit vorzeichengleich mit der klassischen Baustatik (z↓, Q=dM/dx) – Lauf: Einfeldträger q abwärts V(0)=+qL/2, V(L)=−qL/2, M=+qL²/8 identisch. RFEM-Mapping betrifft nur Kinematik (v, φ) und Lastrichtungen; Nachweis per Round-Trip-Test B21 im I/O-Run.

| # | Schritt | Gleichung |
|---|---|---|
| T1 | Bernoulli-Kinematik | u(x,y)=u₀(x)−y·v′(x); ε=u₀′−y·v″ |
| T2 | Werkstoff | σ=E·ε → N=EA·u₀′, M=EI·v″ |
| T3 | Starke Form | (EA u₀′)′+p=0; (EI v″)″=q |
| T4 | Lagrange-Funktional | Π=½∫(EA u₀′²+EI v″²)dx − ∫(p u₀+q v)dx − dᵀF; δΠ=0 |
| T5 | Ansatz | u₀=N_L d_a (linear, C⁰); v=H d_b (Hermite, C¹) |
| T6 | Element | k=∫BᵀDB dx; f_eq=∫Nᵀ(p,q)dx + Nᵀ(a)P |
| T7 | Transformation | T=blockdiag(R,R), R=[[c,s,0],[−s,c,0],[0,0,1]]; k_g=TᵀkT; f_g=Tᵀf_l |
| T8 | Assemblierung | K=Σ L_eᵀk_eL_e (Index-Scatter) |
| T9 | Lager | Partition K_ff u_f=f_f−K_fp u_p; KKT [K Cᵀ;C 0][u;λ]=[f;g], R=−Cᵀλ |
| T10 | Lösung | Partition: Cholesky (SPD); KKT: LDLᵀ/LU (indefinit) |
| T11 | Rückrechnung | r=K_pf u_f+K_pp u_p−f_p (f_p inkl. Ersatzlasten an gestützten DOF); s_e=k_l T u_e−f_l,eq |
| T12 | Schnittgrößen | N(x)=−s_ui−∫₀ˣp ds−ΣP_x⟨x−a⟩⁰; V(x)=s_vi+∫₀ˣq_y ds+ΣP_y⟨x−a⟩⁰; M(x)=−s_mi+s_vi·x+∫₀ˣq_y(s)(x−s)ds+ΣP_y⟨x−a⟩¹−ΣM₀⟨x−a⟩⁰ (Macaulay, M₀ CCW+); Kontrolle M(L)=+s_mj |
| T13 | Feldverformung | v(x)=H(x)d_b+v_p(x); v_p = Lösung des beidseitig eingespannten Stabs unter den Elementlasten (Superposition): q → q·x²(L−x)²/(24EI); P_y bei a → P_y·b²x²[3aL−(3a+b)x]/(6EIL³) für x≤a, gespiegelt (a↔b, x→L−x) für x≥a; allgemein (Trapez, M₀): 2× Integration M₀/EI mit v=v′=0 an beiden Enden. Axial: p konst. → u_p=p·x(L−x)/(2EA); P_x bei a → u_p=P_x(L−a)x/(EAL) für x≤a, P_x·a(L−x)/(EAL) für x≥a; allgemein 2× Integration. Temperatur: v_p=u_p=0. Gelenkstäbe: erst d_b rückrechnen, dann v_p/u_p superponieren |

Hermite (ξ=x/L): H₁=1−3ξ²+2ξ³; H₂=L(ξ−2ξ²+ξ³); H₃=3ξ²−2ξ³; H₄=L(−ξ²+ξ³).
k_l (u_i,v_i,φ_i,u_j,v_j,φ_j): Stab EA/L·[1 −1;−1 1] auf (1,4); Biegung EI/L³·[[12,6L,−12,6L],[6L,4L²,−6L,2L²],[−12,−6L,12,−6L],[6L,2L²,−6L,4L²]] auf (2,3,5,6). SymPy-geprüft (E1).
f_l,eq (lokal):
- Gleichlast q⊥: [0, qL/2, qL²/12, 0, qL/2, −qL²/12]
- Axiallast p: [pL/2, 0, 0, pL/2, 0, 0]
- Einzellast P⊥ bei a, b=L−a: [0, Pb²(L+2a)/L³, Pab²/L², 0, Pa²(L+2b)/L³, −Pa²b/L²]
- Globale Streckenlast → lokal zerlegen (p=q_g·sinα-Anteil, q⊥=q_g·cosα-Anteil), dann f_g=Tᵀf_l. Eigengewicht je Lauflänge; Projektionslast: q_Lauf=q_proj·cosα.
- „Knotenexakt“ gilt nur für Knotengrößen (u, φ, s_e) bei EA, EI konstant; Feldwerte nur über T12/T13.

## 2a Baustatische Modellbildung + Lastkatalog (MVP, per Lauf verifiziert → B13–B20)
**Auflagerbedingungen (S)**
| ID | Typ | Umsetzung |
|---|---|---|
| S1 | starr je DOF (u, v, φ): fest, verschieblich, eingespannt | Partition (T9) |
| S2 | elastisch je DOF (k_u, k_v, k_φ), drehfedernde Einspannung | Diagonalzuschlag in K (im Lagersystem); Federkraft −k·u wird als Reaktion ausgegeben und im Gleichgewichts-Gate mitgezählt |
| S3 | geneigtes Lager (Winkel β) | Knoten-DOF ins Lagersystem: K̃=QᵀKQ, F̃=QᵀF, Q_node=[[c,−s],[s,c]]; Reaktion im Lagersystem; u=Q·ũ |
| S4 | vorgeschriebene Verschiebung/Verdrehung (Setzung) | u_p≠0 in Partition |

**Knoten- und Stabendbedingungen (K)**
| ID | Typ | Umsetzung |
|---|---|---|
| K1 | biegesteifer Knoten | Standard |
| K2 | Momentengelenk am Stabende (φ_i/φ_j gelöst) | Kondensation k*=k_aa−k_ab k_bb⁻¹k_ba; **f*=f_a−k_ab k_bb⁻¹f_b**; Rückrechnung d_b=k_bb⁻¹(f_b−k_ba d_a) vor s_e=k·d−f |
| K3 | Normal-/Querkraftgelenk (u bzw. v gelöst) | gleicher Release-Vektor je Stabende; Regularitätscheck rcond(k_bb)<1e-12 → `ReleaseError` (z. B. u_i und u_j gelöst) |
| K4 | Fachwerkstab (φ_i und φ_j gelöst) | K2 an beiden Enden |
| K5 | Gelenkknoten (alle angeschlossenen Stabenden gelöst) | Knotenrotation ohne Steifigkeit → **automatisch gesperrt** + Hinweis; Kriterium strukturell: alle angeschlossenen Enden φ-gelöst UND kein Lager/keine Feder auf dem φ-DOF (Translationslager zählen nicht) → nicht numerisch, kein Verwechseln mit Mechanismus (C2). Knotenmoment auf so einem DOF → `LoadOnReleasedDOF` |

**Lasten (L) – Richtung lokal x/y oder global X/Y; Bezug Lauflänge oder Projektion (q_Lauf=q_proj·cosα)**
| ID | Lastart | konsistenter Knotenlastvektor (lokal) |
|---|---|---|
| L1 | Knotenkraft/-moment | direkt in F (global oder Lagersystem) |
| L2 | Streckenlast linear veränderlich p(x), q_y(x), voll oder Teilbereich [a,b] (Gleich-, Trapez-, Dreieckslast) | f=∫ₐᵇNᵀ(p,q)dx, 3-Punkt-Gauss (exakt bis Grad 5); Kontrolle geschlossen: Trapez [L(7q₁+3q₂)/20, L²(3q₁+2q₂)/60, L(3q₁+7q₂)/20, −L²(2q₁+3q₂)/60], axial [L(2p₁+p₂)/6, L(p₁+2p₂)/6] (SymPy-geprüft) |
| L3 | Einzellast P_x, P_y und Einzelmoment M₀ im Feld bei a | f_P=Nᵀ(a)·P; f_M=M₀·H′(a) |
| L4 | Temperatur ΔT_N (gleichmäßig), ΔT_M=T_oben−T_unten über h | κ₀=αΔT_M/h; f_T=[−EAαΔT_N, 0, +EIκ₀, +EAαΔT_N, 0, −EIκ₀]; M=EI(v″+κ₀) |
| L5 | Eigengewicht ρAg | global −Y je Lauflänge → L2 |
| L6 | Setzung/Lagerverdrehung | S4 |
| LF/LK | Lastfälle + Kombinationen LK=Σγᵢψᵢ·LFᵢ (Faktoren als Input) | eine Faktorisierung, Mehrfach-RHS; Superposition als Test (B18) |

## 2b 3D-Vorbereitung (Architektur-Invarianten)
- DOF-Registry mit Labels: 2D-Rahmen (ux, uy, rz) ⊂ 3D (ux, uy, uz, rx, ry, rz); Assemblierung über Label→Index, nie über feste „3·n“-Arithmetik.
- Element-Protocol (`typing.Protocol`): dofs, k_local, transform, f_equiv(load), condense(releases), recover, **section_forces(x), deflection(x)** (T12/T13 elementseitig, damit 3D ohne Umbau). 2D-Frame 6×6 jetzt, 3D-Frame 12×12 später (GJ, Iy, Iz; Orientierung über Referenzvektor oder Rollwinkel).
- K5-Sperre in 3D als Rang-/Nullraumkriterium des Knoten-Rotationsblocks (nicht label-weise; z. B. nur Torsionssteifigkeit vorhanden).
- Lager-Lokalsystem dreht in 3D Translations- und Rotationstripel; Constraint-Entität (Kopplung/Exzentrizität) im Schema reserviert, Lösung über KKT-Pfad.
- Transformation generisch: Richtungskosinusmatrix λ (2D: c, s; 3D: 3×3) → blockdiag(λ, …).
- Node (x, y, z) mit z=0 in 2D; Section mit A, Iz + reserviert Iy, J, Avy, Avz; Support/Release je DOF-Label + optionales lokales System (2D β, 3D 3×3).
- Lasten mit Richtungsvektor + Bezugssystem; Ergebnisse je DOF-Label; JSON-Schema mit Feld `dimension`.
- Abnahme später (R9): 2D-Modell in 3D-DOF-Satz eingebettet (Out-of-Plane gesperrt) = identische Ergebnisse.

## 3 Numerik (SPEC)
- **Solver MVP (n≤5000 DOF):** dicht `scipy.linalg.cho_factor/cho_solve`. Sparse-Pfad optional: `scipy.sparse.linalg.splu(permc_spec="MMD_AT_PLUS_A")` (kein sparse-Cholesky in SciPy).
- **KKT:** `scipy.linalg.ldl` oder `lu_factor`; C auf Größenordnung mean(diag K) skalieren.
- **Skalierung:** symmetrische Diagonalskalierung S=diag(K_ff)^-½ vor Faktorisierung; Messgröße cond vor/nach (E2: N–mm, 10 El. cond=4.2e9, mit φ·L-Skalierung 4.9e5).
- **Mechanismus (alle n, dicht):** Vorcheck K_ii≤0 → `MechanismError` mit DOF-ID (sonst ist S nicht definiert); anorm=‖S·K_ff·S‖₁ VOR der Faktorisierung; `lapack.dpotrf` auf S·K_ff·S; `lapack.dpocon(c, anorm, uplo=…)` passend zu dpotrf (Keyword `lower` existiert in dpocon nicht → TypeError, Lauf SciPy 1.18.1); Skalierung Pflicht: unskaliert rcond 2.6e-13 (Kragarm L/h=500, N–mm) bzw. 9.7e-14 (+Feder 1e12) → Fehlalarm, skaliert 9.8e-6 bzw. 2.2e-4 → OK; info≠0 → `MechanismError`; sonst `lapack.dpocon` → rcond<1e-12 → `MechanismError` (cho_factor allein wirft NICHT verlässlich, Closure-Run). Diagnose n≤2000: eigvalsh → instabile DOF aus Eigenvektor. Sparse-Pfad: splu-Pivotverhältnis + Residuum. Immer: rel. Residuum ‖Ku−f‖/‖f‖>1e-8 → Fehler.
- **Rang (ungelagert):** Toleranz 1e-12·λ_max (nicht matrix_rank-Default); Soll-Defizit = 3.
- **Toleranz-Gates:** tol=max(1e-9, 10·eps·cond_est), cond_est = 1/rcond der SKALIERTEN Matrix; Kräfte: ‖ΣF‖≤tol·Σ|F_i|; Momente: ‖ΣM‖≤tol·(Σ|F_i|·L_char+Σ|M_i|), L_char = max. Stablänge.
- **Lastvorzeichen Benchmarks:** „q abwärts“ = −q_y (global −Y); Tabellenwerte §6 als Beträge.
- **Bandbreite:** irrelevant <1000 DOF; sonst `reverse_cuthill_mckee`.

## 4 Architektur
```
fem2d/
  model.py    # frozen dataclasses Node(x,y,z), Material(E,G,α,ρ), Section(A,Iz,h|Iy,J,h_y,h_z reserv.), Element(releases), Support(S1–S4), Load(L1–L6), LoadCase, Combination, Constraint (reserv.)
  registry.py # DOF-Labels je Dimension (2D ⊂ 3D), Label→Index
  io.py       # JSON-Schema (IDs, Einheiten), Ergebnis-JSON, Hash
  element.py  # Protocol + Frame2D: k_local, transform, f_equiv (L2 Gauss, L3, L4), condense/recover (K2–K5), load_global_to_local
  dofmap.py   # DOF-Nummerierung, Partition
  assembly.py # COO-Triplets → dicht/CSR
  supports.py # S2 Federn, S3 Lagersystem Q, S4 u_p, K5 Auto-Sperre (strukturell)
  solve.py    # partition_solve (Mehrfach-RHS je LF), kkt_solve, scaling, MechanismError
  post.py     # Reaktionen, s_e, N/V/M/v-Linien (T12/T13)
  checks.py   # Symmetrie, Rang, Gleichgewicht, Energie ½uᵀKu=½fᵀu, Betti
derivation/sympy_beam.py
tests/ (unit, benchmarks, differential, test_function_length.py)
```
Toolchain: Python 3.12, uv-Lockfile (numpy, scipy, sympy, pytest, hypothesis, mypy, ruff gepinnt); mypy --strict mit Override `ignore_missing_imports` für scipy; Ergebnis-Hash = SHA-256 über Input-JSON + auf 12 sig. Stellen gerundete Ergebnisse; Hypothesis mit festem Seed (`derandomize=True`).

## 5 Arbeitspakete + Runs (je Run passt ins Kontextfenster; Executor ≠ Reviewer)
| Run | WP | Inhalt | Output | Gate | Exec/Review |
|---|---|---|---|---|---|
| R1 | WP0 | SPEC.md (§2/§2a/§2b-Konventionen, §3), schema.json (dimension, S/K/L-Katalog), model.py, registry.py, io.py | 5 Dateien | Review PASS | ID06/ID03 |
| R1 | WP1 | SymPy-Herleitung k, f (L2 Trapez, L3 P/M₀, L4 Temperatur) aus Π | sympy_beam.py | simplify(Δ)=0 | ID06/ID03 |
| R2 | WP2 | element.py inkl. Kondensation K2–K5 | Modul + Tests | K=Kᵀ; k·d_starr=0; Elementtest f* (Feldlast, Gelenk j: Endmoment i = qL²/8); ReleaseError | ID06/ID03 |
| R2 | WP3 | registry, dofmap, assembly (labelbasiert) | Module | Rang-Defizit 3 | ID06/ID03 |
| R3 | WP4/5 | supports.py (S1–S4, K5-Sperre), Partition + KKT, Skalierung, MechanismError | Module | Δ(Partition,KKT)≤tol; C2 wirft; B17 sperrt | ID06/ID03 |
| R4 | WP6/7 | post.py (T12 allgemein), checks.py | Module | Gleichgewicht-Gates §3 | ID06/ID03 |
| R5 | WP8 | Benchmarks B1–B20, C1–C3 gegen Formeln; LF/LK | tests/benchmarks | rel. ≤tol | ID06/ID03 |
| R6 | WP9 | Differential: E3-Orakel + PyNite (eigenes venv), 50 Zufallsrahmen, Seed | Report | rel. Δ≤1e-6 | ID06/ID03 |
| R7 | WP10 | Code-Qualität: mypy, ruff, Coverage, AST-Zeilencheck | CI-Report | grün, ≥90 % | ID03/ID06 |
| R8 | WP11 | Archiv Drive WORK + GitHub-Sync, Status, Log | Report | 3 Pflichtebenen | ID06/ID01 |
| R9 | später | 3D-Frame 12×12 + 3D-Benchmarks + Einbettungstest §2b | Modul + Tests | 2D⊂3D identisch | ID06/ID03 |

## 6 Benchmarks (Testsoll = Formel, Tabelle nur Orientierung)
Daten: IPE300, E=210000 N/mm², A=5380 mm², I=8.356e7 mm⁴, L=6000 mm, q=10 N/mm, P=10 kN, Δ=10 mm.
| ID | System | Formel | Wert |
|---|---|---|---|
| B1 | Kragarm, P am Ende | w=PL³/3EI; φ=PL²/2EI | 41.03125 mm; 1.02578e-2 |
| B2 | Einfeldträger q, gerade El.-Zahl ≥2 | w_m=5qL⁴/384EI; M_m=qL²/8 | 9.61670 mm; 45.0 kNm |
| B3 | beidseitig eingespannt q, ≥2 El. | M_E=−qL²/12; w_m=qL⁴/384EI | −30.0 kNm; 1.92334 mm |
| B4 | einseitig eingespannt q | R_B=3qL/8; M_A=−qL²/8 | 22.5 kN; −45.0 kNm |
| B5 | Zweifeldträger 2×L, q | M_B=−qL²/8; R_B=10qL/8 | −45.0 kNm; 75.0 kN |
| B6 | beidseitig eingespannt, Ende j um Δ gesenkt | M=6EIΔ/L²; V=12EIΔ/L³ | 29.246 kNm; 9.7487 kN |
| B7 | Zugstab | u=PL/EA | 0.0531067 mm |
| B8a | Kragarm 30° gedreht, P ⊥ Stab | wie B1 (lokal) | 41.03125 mm |
| B8b | Kragarm 30°, P vertikal | w⊥=P cosα L³/3EI; u=P sinα L/EA | 35.5341 mm; 0.026553 mm |
| B9 | Schrägstab 30°, Gelenk/vertikales Rollenlager, g=10 N/mm je Lauflänge vertikal | M_m=gL²cosα/8; R_v=gL/2; R_h=0 | 38.971 kNm; 30.0 kN |
| B10 | Einfeldträger, P bei L/3 innerhalb Element (1 El.: w_P via T13; Variante Knoten bei a) | M_P=Pab/L; w_P=Pa²b²/(3EIL) | 13.333 kNm; 2.02623 mm |
| B11 | Kragarm + Feder k=3EI/L³ am Ende | w=P/(k+3EI/L³) | 20.5156 mm |
| B12 | Portalrahmen eingespannt, H am Riegel + q; + 50 Zufallsrahmen (Seed) | Orakel PyNite (MIT) + calfem-python (MIT) in Repo-CI; E3-Prototyp lokal; OpenSees nur lokal manuell | Δ≤1e-6 |
| B21 | RFEM-Round-Trip (I/O-Run): Modell → RFEM-Konvention → zurück | identische Knotenwerte; N, V, M vorzeichengleich | exakt |
| B13 | Gerberträger: Einspannung A, Stabendgelenk bei a=2000 mm, Rolle B, q | Reaktionsmoment A=+qa²/2+q(L−a)a/2 (CCW), d. h. M_A=−60 kNm; R_B=q(L−a)/2; M_Gelenk=0 | −60.0 kNm; 20.0 kN; 0 |
| B14 | Einfeldträger Dreieckslast 0→q | R_A=qL/6; R_B=qL/3; M_max=qL²/(9√3) bei x=L/√3 | 10.0 kN; 20.0 kN; 23.094 kNm |
| B15 | Einfeldträger, Rolle B geneigt β=+30° (Rollrichtung (cosβ, sinβ)), q vertikal abwärts | R_n=qL/(2cosβ); H_A=+R_n·sinβ; N=−R_n·sinβ (Druck) | 34.641 kN; +17.321 kN; −17.321 kN (Autor + Reviewer unabhängig) |
| B16 | beidseitig eingespannt, ΔT_N=ΔT_M=10 K, h=300 mm, α=1.2e-5 | N=−EAαΔT_N; M=EIαΔT_M/h | −135.576 kN; 7.019 kNm |
| B17 | Zweistab-Fachwerk 45°, Knoten (0,0),(3000,3000),(6000,0) mm, L_b=3000√2 mm, P am Scheitel (K4/K5) | N=−P/(2sin45°); v=P·L_b/(2EA·sin²45°); Rotations-DOF auto-gesperrt | −7.0711 kN; 0.037552 mm |
| B18 | Superposition LF1(q)+LF2(P) | u(LF1)+u(LF2)=u(LF1+LF2) | ≤1e-12 |
| B19 | Einfeldträger: P bei 2000 mm + Teilgleichlast [3000, 6000] mm | R_A=P·b/L+q·3000·1500/L | 14.1667 kN |
| B20 | Einfeldträger, Einzelmoment M₀=10 kNm (CCW) bei a=2000 mm | R_A=+M₀/L; R_B=−M₀/L; M(a⁻)=+M₀a/L; M(a⁺)=−M₀b/L | 1.6667 kN; 3.333 / −6.667 kNm |
| C3 | Patch: Starrkörperbewegung → s_e=0; Endmomente ±M₀ → konstante Krümmung, φ=M₀L/EI | exakt | — |
| C1 | ungelagerter Rahmen | Rang-Defizit 3; k·d_starr=0 | — |
| C2 | Mechanismus (nur u,v gelagert) | MechanismError | — |

## 7 MoE-Router + Self-Refine (durchgeführt)
| Expert | Domäne | Methode | Verdikt v0 |
|---|---|---|---|
| E1 | Strukturmechanik/FEM-Theorie | SymPy-Herleitung + Handrechnung | FAIL (4 MAJ, 3 MIN) |
| E2 | Numerik/Software/Lizenzen | numpy/scipy-Läufe, Lizenzrecherche | FAIL (7 MAJ, 3 MIN) |
| E3 | V&V | eigener Solver, B1–B8 nachgerechnet | FAIL (3 MAJ, 3 MIN) |
Loop: v0 → 3 getrennte Runs → Merge → v1 → Closure-Review (frischer Run) → offen/geschlossen. 2. FAIL wird als offen geführt, nicht geglättet.

## 8 Abnahme (binär, messbar)
A1 B1–B11, B13–B20, C3 rel. ≤tol · A2 K=Kᵀ (‖K−Kᵀ‖≤1e-12‖K‖), Rang-Defizit 3 (Tol 1e-12·λ_max) · A3 Gleichgewicht nach §3 getrennt F/M · A4 Partition=KKT ≤tol · A5 SymPy=geschlossen (exakt) · A6 B12 + 50 Zufallsrahmen vs. Orakel ≤1e-6 · A7 mypy --strict, ruff, pytest grün, Coverage ≥90 %, alle Funktionen ≤50 Zeilen · A8 C1/C2 bestanden.

## 9 Quellen
#1, CALFEM beam2e, https://calfem-python-manual.readthedocs.io/en/latest/beam2e.html
#2, CALFEM GitHub, https://github.com/calfem/calfem-python
#3, PyNite, https://github.com/JWock82/Pynite
#4, anaStruct, https://github.com/ritchie46/anaStruct
#5, OpenSees Lizenz, https://openseesdocumentation.readthedocs.io/en/latest/developer/license.html
#6, MGZ MSA 2nd, https://digitalcommons.bucknell.edu/books/7/
#7, Bathe FEP OCW, https://ocw.mit.edu/courses/res-2-002-finite-element-procedures-for-solids-and-structures-spring-2010/
#8, Regueiro FEA, https://ceae.colorado.edu/~regueiro/courses/CVEN4511_5511_notes.pdf
#9, Østergaard MSA, https://www.hochschule-rhein-waal.de/sites/default/files/documents/2019/07/30/lecturesnotes_chapter10_matrixmethods.pdf
#10, MacNeal-Harder, https://doi.org/10.1016/0168-874X(85)90003-4
Felippa IFEM (CU Boulder, Kap. 12–13): offizielle URL unbelegt → vor Zitat prüfen.

## 10 Delta v0 → v1
| Finding | Sev | Änderung v1 |
|---|---|---|
| E1-1/E3-1 knotenexakt, B2/B3 Elementzahl | MAJ | §2 Einschränkung; B2/B3 ≥2 El.; T13 v_p |
| E1-2 Vorzeichen s_e→M(x) | MAJ | §2 SPEC-Konventionen + T12 |
| E1-3/E3-3 Lastvektoren p, P(a), global, Eigengewicht, f_p | MAJ | §2 f_l,eq; T11; B9, B10 |
| E1-4/E3-2 B8 mehrdeutig | MAJ | B8a/B8b |
| E2-1/E3-5 Gleichgewichts-Gate N vs. Nmm | MAJ | §3 getrennte F/M-Normen |
| E2-2 Mechanismus still | MAJ | §3 MechanismError, Vorcheck, Residuum; C2 |
| E2-3 Rangtoleranz | MAJ | §3 1e-12·λ_max |
| E2-4 kein sparse-Cholesky | MAJ | §3 cho_factor dicht / splu |
| E2-7 Reproduzierbarkeit | MAJ | §4 uv-Lock, Hash gerundet, Seed |
| E2-8 mypy/50-Zeilen ungeprüft | MAJ | §4 Override, AST-Test |
| E2-9 Lizenzpolicy | MAJ | §1 Policy |
| E1-5 T undefiniert | MIN | T7 |
| E1-6/E2-5 λ-Vorzeichen, KKT indefinit | MIN | T9/T10, §3 |
| E1-7/E3-4 B6 Randbed. | MIN | B6 präzisiert |
| E2-6 Konditionierung | MIN | §3 Skalierung + tol-Formel |
| E2-10 WP für model/io, Schema | MIN | R1/WP0 |
| E3 Formel statt Tabellenwert; B11, B12 fehlen | MIN | §6 |
| eigen: Felippa-URL unbelegt | MIN | §9 markiert |

### Loop 2 (Closure-Run, frischer Kontext) → v1.1
Ergebnis Closure: 22/22 v0-Findings CLOSED; neu 1 MAJ + 5 MIN → Refine:
| Finding | Sev | Änderung v1.1 | Nachweis |
|---|---|---|---|
| N1 Punktlast-Feldwerte fehlen | MAJ | T12 Macaulay-Terme, T13 v_p für P(a) | Run ID06: B10 1 El. Hermite −1.57596 + v_p −0.45027 = −2.026234673, rel. 2.2e-16 |
| N2 cho_factor wirft nicht verlässlich | MIN | §3 dpotrf+dpocon, rcond<1e-12, Residuum 1e-8 | Run ID06: Mechanismus n=10/100 rcond 4.7e-18/7.5e-18, n=500 info≠0; stabil rcond 9.8e-6 |
| N3 cond_est-Basis offen | MIN | §3 skaliert | — |
| N4 FTS-Bindestrich-Fehler | MIN | query: Phrase-Quoting | Run: „Bernoulli-Euler“, „T1-T12“, „e3-solver“ OK |
| N5 L_char, Lastvorzeichen | MIN | §3 | — |
| N6 VER ohne Primärbeleg | MIN | Index v1.1.0: CHK | — |
Offen: unabhängiger Re-Review von N1/N2 durch ID03 in R1 (Fixes nur durch Lauf des Autors belegt).

### v1.1 → v1.2 (Scope-Entscheid ID01 09:01 + Übernahmen aus Review ID04)
| Änderung | Quelle | Nachweis |
|---|---|---|
| Scope: 2D-MVP, 3D vorbereitet (§0, §2b, R9) | ID01 | — |
| §2a Auflager S1–S4 inkl. geneigt + Feder | ID01 | B11, B15 Autor-Lauf PASS |
| §2a Knoten/Stabende K1–K5, Kondensation inkl. f* + Rückrechnung, strukturelle Auto-Sperre | ID01 + ID04 (#P10 korrigiert) | B13, B17 PASS |
| §2a Lastkatalog L1–L6 (Trapez/Teil/Dreieck via Gauss, P/M₀ im Feld, Temperatur), LF/LK | ID01 + ID04 (Trapez) | SymPy Trapez = geschlossen; B14, B16, B18–B20 PASS |
| T12 allgemein (∫q, P, M₀) | E1/Closure | B14, B20 PASS |
| C3 Patch-Test | ID04 | — |
| Bestand 12/13/14 + RFEM-Export registriert; 12_ als defekt markiert | Review ID04 | Drive-Read + Lauf T4 |
Autor-Lauf: `v12_check/run_v12.py` 17/17 PASS + B20 PASS (rel. ≤1e-12).
Unabhängiger Delta-Review (frischer Run, eigener Solver, Autor-Code nicht gelesen): **PASS**, 0 CRIT/0 MAJ/9 MIN; B13–B20 rel. ≤1e-12 gegen Formel; SymPy L2/L4/L3 Δ=0. Alle 9 MIN eingearbeitet (S2 Federreaktion, K5-Kriterium + LoadOnReleasedDOF, K3 ReleaseError, B15 Vorzeichen, B17 L_b, R2-Gate, TL;DR, Material α/Section h, §2b 3D-Lücken). Offen: C3 Starrkörpertest noch nicht gerechnet → R5.

### v1.2 → v1.3 (Gegenreview ID04: Deep Research + ergänzendes Feedback, geprüft per Lauf/Primärquelle)
| ID04-Punkt | Bewertung | Änderung v1.3 | Nachweis |
|---|---|---|---|
| Paper-Status ≠ Software-Lizenz (S009) | übernommen | Index: getrennte Felder license_spdx/status/evidence | Index v1.3.0 |
| anaStruct LGPL-3.0 | übernommen (ID06 lag falsch) | Policy WEAK_COPYLEFT; Metadaten-Widerspruch dokumentiert | sdist LICENSE.txt vs. PyPI-Metadaten |
| PyNite/CALFEM MIT | bestätigt | VER, PERMISSIVE, B12-Orakel | PyPI-Metadaten |
| OpenSees DO-NOT-BUNDLE | übernommen | RESTRICTED_NC, nicht in CI | E2-Lizenzseite |
| K_ii≤0-Vorcheck, anorm vor Faktorisierung, dpocon ohne `lower` | übernommen | §3 | Lauf: TypeError mit `lower`; unskaliert Fehlalarm |
| B12 gegen PyNite + calfem-python | übernommen | §6 | — |
| Axiale Partikulärlösung u_p | übernommen (Lücke) | T13 | SymPy: EA·u″+p=0, Sprung EA·Δu′=P ✓ |
| Tong 1969 als Knotenexaktheits-Referenz | übernommen | Index S024 | OpenAlex DOI 10.2514/3.5067 |
| „UDL-Feldfehler von ID06 nicht erwähnt“ | zurückgewiesen | — | seit v1.0 T13 v_p=q·x²(L−x)²/(24EI); E1-1 |
| „KKT indefinit unerwähnt“ | zurückgewiesen | — | seit v1.1 T9/T10/§3 LDLᵀ/LU |
| „FIELDS ohne license“ | zurückgewiesen (teilweise) | Feld existierte; jetzt typisiert | build_fem_index.py v1.0 |
| T12 nur konstante p, q | bereits erledigt | v1.2 Integralform | v1.2 §2 |
| V=+dM/dx widerspricht Baustatik; V_RFEM=−V_Kern | zurückgewiesen | SPEC-Satz + B21 | Lauf: V, M identisch mit klassisch (z↓, Q=dM/dx) |
| Ein Status-Feld mit Werten INDEXED/VERIFIED/DEFECTIVE/DO_NOT_BUNDLE | abgelehnt (mischt Quelle und Lizenz) | zwei getrennte Felder | — |

## 11 Entscheide ID01 (2026-12-11 15:42) – v1.3.1
| ID | Entscheid | Umsetzung |
|---|---|---|
| Q3 | Ziel-Repo nexus-platform: `skills/fem2d-nexus`, `knowledge/fem2d` | PR #233 (Draft) |
| QA | Kernkonvention X→, Y↑, φ CCW+ bleibt; RFEM-Vorzeichen über eigene Mapping-Schicht | Run N3 |
| QB | Einheiten intern N–mm; Ein-/Ausgabe-Umrechnung (kN, m) in der Mapping-Schicht | Run N3 |
| QC | `12_hbv_fem_validation.py` als DEFEKT markieren, nicht löschen | Defekt-Marker (Sidecar), Original unverändert |

LOG: protokolliert in WORK (diese Datei) + Review-Bundle (E1–E3, Closure, Run-Log, SHA-256).
#EOF
