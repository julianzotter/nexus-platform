---
report_nr: "0306"
author: ID06 (Claude, Session "Material+Bauteilkatalog-Dashboard(UI)")
date: 2026-12-30 00:12 Europe/Vienna
subject: Fachliche Absicherung PR #259 – tools/vorstatik_core (EC1/2/5/8)
reviewed_revision: main @ b5ce0fa (PR #259 Merge, Head d1cfee0923ad47cc23330c62e4f58e430a327d44)
review_type: Fachreview Statik, 1 von 3 Perspektiven nach AGENTS §8 (keine Freigabe)
independence: Autor-Session von PR #259 ist eine andere Claude-Session; Unabhängigkeit gilt nach ID01-Erklärung vom 2026-12-30, Protokollierung des Entscheids ausstehend
status: REVIEW_DONE · FINDINGS_OPEN · NOT_APPROVED
---

# Fachreview PR #259 · vorstatik_core

## TL;DR
- Die Formeln sind überwiegend normgerecht übertragen (EN 1998-1 Gl. 3.13–3.16, 4.5/4.6/4.11; EN 1992-1-1 Gl. 6.2, 6.8/6.9, 6.26–6.30, 6.38, 7.16; Dreimomentengleichung).
- **6 Befunde liegen auf der unsicheren Seite**: feldweise Lastanordnung (+18 %), Stütze N_Rd (+8 %), l/d bei B550 (+10 %), Mindestquerkraftbewehrung, BSP-Lagenaufbau ≠ 5s, „PASS mit Durchstanzbewehrung“ ohne Nachweis.
- Die Brandtabelle R60 und z_min für Wind sind gegen das Normoriginal zu verifizieren. Ich habe keinen Zugriff auf die Normtexte, die Werte sind daher **nicht** bestätigt.
- Gemergt am 28.12. **ohne Review** (0 Reviews; CodeRabbit übersprungen). Status laut README: PROTOTYP. Für Nachweise ist der Kern nicht verwendbar, bis B1–B6 behoben sind.

## Prüfumfang und Nachweis
- Dateien: `tools/vorstatik_core/{actions,beams,ec2,ec5_clt}.py`, `tests/test_vorstatik_core.py`.
- Tests auf b5ce0fa: `pytest tests/test_vorstatik_core.py tests/test_ec5_core.py` → 30 passed. CI auf d1cfee0: test = success.
- Die Auswirkungen sind mit dem Kern selbst nachgerechnet (Skript im Sitzungsprotokoll, Werte unten).

## Befunde (Schweregrad: K = Ergebnis auf der unsicheren Seite · M = Lücke oder Missverständnis · N = Hinweis)

| # | Grad | Funktion | Befund | Norm | Auswirkung (gerechnet) |
|---|---|---|---|---|---|
| B1 | K | `continuous_beam_udl` | Nur Volllast auf allen Feldern, keine feldweise Anordnung der veränderlichen Last | EN 1990 §6.4.3.2(3) / EN 1992-1-1 §5.1.3 | 2×5 m, g=10, q=10: M_F voll 50,10 → feldweise 59,27 kNm (**+18,3 %**) |
| B2 | K | `column_axial` | Stahlspannung = f_yd statt σ_s = E_s·ε_c2 = 400 MPa; Bruttofläche A_c; e₀ ≥ h/30 ≥ 20 mm fehlt | EN 1992-1-1 §6.1(4), §6.1(5), §3.1.7 | 300/300, C30, ρ=2 %: N_Rd 2391 → 2219 kN (**+7,7 %** unsicher) |
| B3 | K | `ld_limit` | Korrekturfaktor 310/σ_s ≈ 500/(f_yk·A_s,req/A_s,prov) fehlt, obwohl B550 gesetzt ist; 7/l_eff (8,5/l_eff bei Flachdecken) fehlt | EN 1992-1-1 §7.4.2(2), Gl. 7.17 | l/d **+10 %** zu hoch bei A_s,prov = A_s,req |
| B4 | K | `shear_beam` | `asw_s = 0` bei V_Ed ≤ V_Rd,c; bei Balken ist die Mindestbügelbewehrung immer erforderlich | EN 1992-1-1 §9.2.2(5), §6.2.1(4) | b=300, V_Ed=50 kN: 0 statt 2,39 cm²/m |
| B5 | K | `ec5_clt.ei_eff` | Nur 5s korrekt; 3s/7s laufen **ohne Fehlermeldung** durch. Bei 7s erhalten alle 4 Längslagen γ=0,948 (inneres Lagenpaar falsch) | EN 1995-1-1 Anh. B (sinngemäß) | falsches EI_eff, σ, τ_R bei 7s |
| B6 | K | `punching` | „PASS mit Durchstanzbewehrung“ ohne Bemessung A_sw (Gl. 6.52) und ohne u_out; k_max = 1,5 ohne Quelle (DIN-NA: 1,4; ETA-Systeme: eigene Werte) | EN 1992-1-1 §6.4.5(1),(4) | Status suggeriert einen Nachweis, der nicht geführt ist |
| B7 | M | `column_fire_mu_fi` | Achsabstand a wird **nicht** geprüft; Tab. 5.2a ist ein Wertepaar b_min/a. R60-Tripel (200/250/350) nach meiner Kenntnis inkonsistent (R60: 200/36 · 200/36 bzw. 300/31 · 250/46 bzw. 350/40). **VERIFY gegen Normoriginal** | EN 1992-1-2 Tab. 5.2a, §5.3.2 | Brandnachweis unvollständig |
| B8 | M | `qp_wind` | z_min = 5 m für alle Geländekategorien angenommen; in ÖNORM B 1991-1-4 Tab. 2 nach meiner Kenntnis kategorieabhängig (III/IV größer). **VERIFY** | ÖNORM B 1991-1-4 Tab. 2 | z=7 m, GK III, q_b0=0,5: 0,789 statt ggf. 0,875 kN/m² (−10 %) |
| B9 | M | `clt_floor_check` | γ mit voller Stützweite, obwohl Zweifeld-Beiwerte (0,125/0,625) verwendet werden; Anh. B nennt für Durchlaufträger l = 0,8·l (**VERIFY**). GZG-Durchbiegung (k_def, w_fin) fehlt; Schwingung nur f₁ ≥ 8 Hz (ÖNORM B 1995-1-1: zusätzlich Steifigkeits- und Beschleunigungskriterium, Masse ggf. g+ψ₂q) | EN 1995-1-1 Anh. B, §7.2, §7.3.3; ÖNORM B 1995-1-1 | EI_eff +5,4 % (l vs. 0,8 l) |
| B10 | M | `lateral_force_method` | Anwendungsgrenzen nicht geprüft: T₁ ≤ min(4T_C; 2 s), Regelmäßigkeit im Aufriss, H ≤ 40 m für Gl. 4.6; Torsionszuschlag δ fehlt | EN 1998-1 §4.3.3.2.1, §4.3.3.2.4 | Ergebnis ohne Gültigkeitsflag |
| B11 | N | `v_rd_c` | k₁·σ_cp = 0,1 (Gl. 6.47, Durchstanzen) wird auch für Balken verwendet, dort gilt k₁ = 0,15 (Gl. 6.2a); σ_cp ≤ 0,2 f_cd fehlt. Derzeit wirkungslos (σ_cp = 0) | EN 1992-1-1 §6.2.2(1) | – |
| B12 | N | `bending_rect` | Docstring „Parabel-Rechteck“, gerechnet ist der Spannungsblock (λ=0,8, η=1); A_s,min (§9.2.1.1) fehlt; cotθ ∈ [1; 2,5] nicht validiert | EN 1992-1-1 §3.1.7(3), §6.2.3(2) | – |
| B13 | N | `ec5_clt` | E₀ = 11600 MPa als „C24“ bezeichnet; EN 338 C24: E₀,mean = 11000 MPa. 11600 ist ein BSP-ETA-Wert, die Quelle (ETA-Nr.) fehlt; dasselbe gilt für f_R,k = 1,10 MPa | EN 338 Tab. 1; Produkt-ETA | – |
| B14 | N | Tests | C05 (ΣF = F_b), C06 (Formel = Formel) und C07 (0 < η < 1) sind keine Handrechnungswerte; ΣM-Kontrolle fehlt in `beams` | Nutzerregel ΣV/ΣM | Testabdeckung schwächer als im PR-Text angegeben |

## Bestätigt (normgerecht übertragen)
- `sd_design`: Gl. 3.13–3.16, Tab. 3.2 Typ 1 (A/B/C), β = 0,2.
- `lateral_force_method`: T₁ = C_t·H^0,75, λ = 0,85-Regel, F_i = F_b·z_i·m_i/Σz_j·m_j.
- `wind_base_shear`: c_pe,10 D/E aus Tab. 7.1, Interpolation, Korrelationsbeiwert 0,85…1,0 nach §7.2.2(3). Annahme c_s·c_d = 1, q_p(h) über die ganze Höhe (konservativ).
- `beams`: Dreimomentengleichung, Thomas-Algorithmus, Querkraft und Feldmaximum. C01/C02/C09/C10 nachvollzogen.
- `ec2`: γ_c = 1,5, γ_s = 1,15; v_Rd,c (Gl. 6.2a/b); V_Rd,max und A_sw/s (Gl. 6.8/6.9); u₁ für Rechteck und Kreis; v_Rd,max = 0,4·ν·f_cd (EN 1992-1-1/AC); Torsion (Gl. 6.26–6.30) einschließlich Einheiten.
- `ec5_clt` (5s): γ-Verfahren mit G_R, Randspannung (γa + t/2), Rollschub mit S = γ₁EA₁a₁, f₁ nach Gl. 7.5, k_mod 0,8 / γ_M 1,25.
- **Handwert C07** (zur Aufnahme als Test): EI_eff = 3183,2 kNm²/m, γ₁ = 0,8973, M_Ed = 14,10 kNm/m, σ = 3,79 MPa, η_m = 0,247, η_R = 0,196, f₁ = 10,02 Hz.

## Einheiten- und Plausibilitätscheck
- Einheiten kN/m/kNm (Lasten) und mm/MPa (Querschnitt) werden konsistent umgerechnet. Geprüft sind `shear_beam` (N, mm → cm²/m), `torsion_box` (mm²/mm × 10 = cm²/m) und `clt_floor_check` (Nmm²/m → kNm²/m).
- Gleichgewicht: ΣV wird in `beams` geprüft; ΣM ist nicht implementiert (B14).

## Empfehlung (nächster Schritt, eigener PR)
1. Zuerst B1–B6 beheben, Test-first mit Handwerten (C07-Werte oben, B1–B4 aus der Tabelle).
2. Für B7, B8 und B9 die Normoriginale (Ausgabe, Abschnitt) über ID01 bereitstellen. Ohne Quelle bleiben sie VERIFY, nicht PASS.
3. Ergebnisstatus vereinheitlichen: `PASS` / `FAIL` / `REQUIRES_REINFORCEMENT` / `OUT_OF_SCOPE`, mit Gültigkeitsflags.
4. Danach die zwei weiteren Perspektiven (Software-Architektur, Governance) und deine Freigabe nach AGENTS §8.

## Grenzen
- Keine Normoriginale verfügbar; Normwerte nach Fachkenntnis geprüft. Als VERIFY markierte Punkte sind **nicht** bestätigt.
- Projektdaten (P205) wurden nicht verwendet; das Repo ist öffentlich (D1).
