# Theorie & SPEC (Plan v1.3, verdichtet)

## SPEC-Konventionen
- Global X→, Y↑, φ CCW+. Lokal x: i→j, y = 90° CCW zu x. Einheiten intern N, mm.
- Lasten q_y, p_x positiv in lokal +y/+x. Stabendkräfte s_e = Kräfte der Knoten auf den Stab (lokal, CCW+).
- Schnittgrößen: N Zug +, M sagging + (Zug Faser −y), V = dM/dx. Diese sind vorzeichengleich mit der klassischen Baustatik (z↓, Q = dM/dx). RFEM-Mapping betrifft nur Kinematik (v, φ) und Lastrichtungen.

## Theoriekette
| # | Schritt | Gleichung |
|---|---|---|
| T1 | Bernoulli | u(x,y)=u₀−y·v′; ε=u₀′−y·v″ |
| T2 | Werkstoff | N=EA·u₀′, M=EI·v″ (+ Temperatur: M=EI(v″+κ₀)) |
| T3 | Starke Form | (EA u₀′)′+p=0; (EI v″)″=q |
| T4 | Lagrange-Funktional | Π=½∫(EA u₀′²+EI v″²)dx−∫(p u₀+q v)dx−dᵀF; δΠ=0 |
| T5 | Ansatz | u₀ linear (C⁰), v Hermite kubisch (C¹) |
| T6 | Element | k=∫BᵀDB dx; f=∫Nᵀ(p,q)dx (+ Nᵀ(a)P, M₀·H′(a)) |
| T7 | Transformation | T=blockdiag(R,R), R=[[c,s,0],[−s,c,0],[0,0,1]]; k_g=TᵀkT |
| T8 | Assemblierung | K=Σ L_eᵀ k_e L_e |
| T9 | Lager | Partition K_ff u_f=f_f−K_fp u_p; alternativ KKT mit R=−Cᵀλ |
| T10 | Lösung | Cholesky (SPD) nach Diagonalskalierung |
| T11 | Rückrechnung | R=K_pf u_f+K_pp u_p−f_p; s_e=k·d−f_eq (Gelenke: d_b zuerst) |
| T12 | Schnittgrößen | N=−s_ui−∫p−ΣP_x⟨x−a⟩⁰; V=s_vi+∫q+ΣP_y⟨x−a⟩⁰; M=−s_mi+s_vi·x+∫q(s)(x−s)ds+ΣP_y⟨x−a⟩¹−ΣM₀⟨x−a⟩⁰ |
| T13 | Feldverformung | v(x)=v_i+φ_i x+∫₀ˣ(x−s)(M/EI−κ₀)ds; u(x)=u_i+∫₀ˣ(N/EA+αΔT_N)ds (exakt, da M aus Gleichgewicht) |

Hermite (ξ=x/L): H₁=1−3ξ²+2ξ³; H₂=L(ξ−2ξ²+ξ³); H₃=3ξ²−2ξ³; H₄=L(−ξ²+ξ³).
Konsistente Lasten: Gleichlast [0,qL/2,qL²/12,0,qL/2,−qL²/12]; Trapez q₁→q₂: [L(7q₁+3q₂)/20, L²(3q₁+2q₂)/60, L(3q₁+7q₂)/20, −L²(2q₁+3q₂)/60]; Einzellast P bei a, b=L−a: [Pb²(L+2a)/L³, Pab²/L², Pa²(L+2b)/L³, −Pa²b/L²]; Temperatur f_T=[−EAαΔT_N,0,+EIκ₀,+EAαΔT_N,0,−EIκ₀], κ₀=αΔT_M/h.
Knotenexakt (Tong 1969) gilt nur für Knotengrößen; Feldwerte aus T12/T13.

## Modellbildung
- S1 starr, S2 Feder (Reaktion = −k·u), S3 geneigtes Lager (K̃=QᵀKQ), S4 Setzung (u_p).
- K1 biegesteif, K2 Momentengelenk (k*=k_aa−k_ab k_bb⁻¹k_ba, f*=f_a−k_ab k_bb⁻¹f_b, Rückrechnung d_b), K3 N-/V-Gelenk (ReleaseError bei Instabilität), K4 Fachwerkstab, K5 Gelenkknoten → φ strukturell gesperrt (nicht numerisch).
- L1 Knotenlasten, L2 linear veränderliche Streckenlast (Teilbereich, global/lokal, Lauflänge/Projektion), L3 P/M₀ im Feld, L4 Temperatur, L5 Eigengewicht (→L2), L6 Setzung; Lastfälle + Kombinationen (Faktoren als Input).

## Numerik
- Vorcheck K_ii≤0 → MechanismError; Skalierung S=diag(K_ff)^−½; anorm vor Faktorisierung; dpotrf; dpocon (kein `lower`-Keyword); rcond<1e-12 → MechanismError; Residuum im skalierten System ‖SKS·y − S·b‖ / max(‖SKS‖‖y‖, ‖S·b‖) > 1e-8 → MechanismError (v0.3, F4).
- Toleranzen: Kräfte ‖ΣF‖ ≤ tol·Σ(|F|+|R|) (mind. Σ|M|/L_char); Momente ‖ΣM‖ ≤ tol·(Σ(|F|+|R|)·L_char + Σ|M|); Feldschluss u, v, φ; tol = max(1e-9, 10·eps/rcond); erzwungen → GateError (v0.3, F5). Kraftnormierung mit Untergrenze 1e-4·max k_ii·max|u| (v0.4, N-1: Starrkörper-Setzung); NaN/inf → MechanismError bzw. ModelError (N-2).
- Gelenk-Kondensation: Kondition von k_bb diagonal skaliert bewertet (v0.3, F9).
- Unskaliert führt ein schlanker Kragarm (L/h=500, N–mm) bereits zu rcond 2.6e-13 (Fehlalarm) – Skalierung ist Pflicht.

## RFEM-Mapping (QA/QB, rfem_mapping.py)
- Physikalisch: e_Z = −e_up (Z↓) bzw. +e_up; e_Y = e_Z × e_X. Kern-Drehachse n = e_X × e_up.
- Lokal RFEM (β=0): nicht vertikal → z mit positivem Z-Anteil, y nach Rechtsschraube; vertikal → y ∥ +Y, z = x × y.
- τ = z_RFEM · y_Kern (±1). My = −τ·M; N = N; Vz = −τ·V (lokal z↓) bzw. +τ·V (lokal z↑).
- Verschiebung uZ = (e_up·e_Z)·v_global; φ_Y = (n·e_Y)·φ (Z↓: φ_Y = φ). Lasten: q_Z → global_Y mit (e_Z·e_up); q_z lokal → local_y mit τ.
- Einheiten: Länge ×1e3, Kraft ×1e3, Moment ×1e6, Linienlast ×1, E (kN/m²) ×1e-3, A ×1e6, I ×1e12.

