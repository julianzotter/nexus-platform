"""Bauplatz I (OeSW / ss|plus): Hoftrakt BTH (Holz) + Strassentrakt BTS (FT-Beton)."""
from __future__ import annotations

import math

from ec5_core import checks as ec5

from . import actions, ec2
from .beams import continuous_beam_udl
from .ec5_clt import clt_floor_check
from .inputs import BPL_I, SITE, v


def _site() -> tuple[float, str, float, float]:
    qb0 = 0.5 * 1.25 * v(SITE["vb0_ms"]) ** 2 / 1000.0
    return v(SITE["ag_ms2"]) * v(SITE["gamma_I"]), v(SITE["ground"]), v(SITE["q_behaviour"]), qb0


def bth_vertical() -> dict:
    """CLT 160, Traeger 360/360, Mittelstuetze - Lastweg + EC5 (Audit 03.12. reproduziert)."""
    p = {k: v(x) for k, x in BPL_I["BTH"].items()}
    qk = p["qk"] + p["q_tw"]
    clt = clt_floor_check([(40, True), (20, False), (40, True), (20, False), (40, True)], p["raster"], p["gk"], qk)
    trib = p["raster"] * 1.25  # Mittelauflager 2-Feld-CLT
    g_beam = 0.36 * 0.36 * 4.2
    q_d = (1.35 * p["gk"] + 1.5 * qk) * trib + 1.35 * g_beam
    beam = continuous_beam_udl([p["beam_span"]] * 2, q_d)
    m_ed, v_ed = abs(beam["M_support_kNm"][1]), beam["V_max_kN"]
    bend = ec5.check_bending(material="GL24h", b=360, h=360, My=m_ed).to_dict()
    shear = ec5.check_shear(material="GL24h", b=360, h=360, V=v_ed).to_dict()
    a_trib = p["raster"] * 1.25 * (p["beam_span"] + 3.55) / 2.0 * 1.25
    n_ed = 3 * (1.35 * p["gk"] + 1.5 * qk) * a_trib + (1.35 * p["g_roof_max"] + 1.5 * p["q_roof"]) * a_trib
    col = ec5.check_column_buckling(material="GL24h", b=360, h=360, L=p["h_storey"] * 1000, N=n_ed).to_dict()
    n_k = 3 * (p["gk"] + qk) * a_trib + (p["g_roof_max"] + p["q_roof"]) * a_trib
    return {"clt160": clt, "beam_M_Ed": m_ed, "beam_V_Ed": v_ed, "beam_sumV_ok": beam["check_sumV"],
            "beam_bending_GL24h": bend["utilization"], "beam_shear_GL24h": shear["utilization"],
            "col_A_trib": a_trib, "col_N_Ed": n_ed, "col_eta_GL24h": col["utilization"],
            "col_N_k_pile": n_k}


def _horizontal(storeys: list[actions.Storey], height: float, h_wind: float, b_x: float, b_y: float) -> dict:
    ag, ground, q, qb0 = _site()
    qp = actions.qp_wind(h_wind, qb0, v(SITE["terrain"]))
    eq = actions.lateral_force_method(storeys, height, ag, ground, q)
    eq_c = actions.lateral_force_method(storeys, height, ag, "C", q)
    wx = actions.wind_base_shear(qp, b_y, b_x, h_wind)  # Wind in x: angestroemte Breite b_y
    wy = actions.wind_base_shear(qp, b_x, b_y, h_wind)
    return {"qb0": qb0, "qp_h": qp, "EQ": {k: v_ for k, v_ in eq.items() if k != "F_i_kN"},
            "EQ_ground_C_Fb": eq_c["Fb_kN"], "wind_x": wx, "wind_y": wy,
            "H_Ed_x_kN": max(eq["Fb_kN"], 1.5 * wx["F_kN"]), "H_Ed_y_kN": max(eq["Fb_kN"], 1.5 * wy["F_kN"])}


def bth_horizontal() -> dict:
    p = {k: v(x) for k, x in BPL_I["BTH"].items()}
    area = p["L"] * p["B"]
    w_floor = (p["gk"] + p["g_walls"] + 0.3 * p["qk"]) * area
    w_roof = (p["g_roof_mean"] + 0.3 * p["qk"]) * area
    st = [actions.Storey(z, w_floor) for z in p["z_decks"][:-1]] + [actions.Storey(p["z_decks"][-1], w_roof)]
    res = _horizontal(st, p["z_decks"][-1], p["h_wind"], p["L"], p["B"])
    for v_rd in (40.0, 80.0):  # kN/m: HRW beidseitig beplankt / BSP-Wand mit Winkeln (UNBELEGT)
        res[f"wall_length_req_m_at_{int(v_rd)}kNm"] = res["EQ"]["Fb_kN"] / v_rd
    return res


def bts_floor_q() -> tuple[float, float, float]:
    p = {k: v(x) for k, x in BPL_I["BTS"].items()}
    gk = p["g_slab"] + p["g_floor"]
    qk = p["qk"] + p["q_tw"]
    return gk, qk, 1.35 * gk + 1.5 * qk


def bts_slab_and_columns() -> dict:
    """Durchstanzen Pilz (u1, u_out), l/d, FT-Stuetze EG (kalt + R90 mu_fi)."""
    p = {k: v(x) for k, x in BPL_I["BTS"].items()}
    gk, qk, q_ed = bts_floor_q()
    v_floor = q_ed * p["raster"] ** 2 * 1.15  # Durchlaufbeiwert Innenstuetze
    pun_in = ec2.punching(v_floor, 1.15, ec2.u1_rect(p["col_b"], p["col_h"], p["d_pilz"]), p["d_pilz"], 0.008,
                          p["fck"], u0=2 * (p["col_b"] + p["col_h"]))
    pun_out = ec2.punching(v_floor, 1.15, ec2.u1_rect(p["pilz_b"], p["pilz_h"], p["d_slab"]), p["d_slab"], 0.008, p["fck"])
    ld = p["raster"] * 1000 / p["d_slab"]
    ld_lim = {f"rho_{r}": ec2.ld_limit(r / 100, p["fck"], 1.2) for r in (0.3, 0.4, 0.5)}
    n_decks = len(p["z_decks"]) - 1
    a = p["raster"] ** 2
    n_ed = n_decks * q_ed * a * 1.15 + (1.35 * p["g_roof"] + 1.5 * p["q_roof"]) * a * 1.15
    col = ec2.column_axial(n_ed, p["col_b"], p["col_h"], p["fck"], 0.01)
    fire = ec2.column_fire_mu_fi(col["eta"], p["col_b"], "R90")
    b_need = next(b for b in range(240, 401, 10)
                  if ec2.column_fire_mu_fi(ec2.column_axial(n_ed, b, p["col_h"], p["fck"])["eta"], b)["eta"] <= 1.0)
    return {"q_Ed": q_ed, "V_floor_kN": v_floor, "punch_u1_pilz": pun_in, "punch_uout_pilzrand": pun_out,
            "l_d_vorh": ld, "l_d_lim_K1.2": ld_lim, "col_N_Ed_EG": n_ed, "col_cold": col, "col_R90": fire,
            "col_b_min_R90_mm": b_need}


def bts_edge_beam() -> dict:
    """Randbalken 3 x 3,70 m mit Balkon am Balken (Isokorb) - Biegung, Querkraft, Torsion §6.3."""
    p = {k: v(x) for k, x in BPL_I["BTS"].items()}
    _, _, q_ed = bts_floor_q()
    m_bal = (1.35 * p["balcony_g"] + 1.5 * p["balcony_q"]) * p["balcony_a"] ** 2 / 2.0  # kNm/m
    r_bal = (1.35 * p["balcony_g"] + 1.5 * p["balcony_q"]) * p["balcony_a"]  # kN/m
    q_line = q_ed * p["raster"] / 2 + 1.35 * 0.6 * 2.95 + 1.35 * 0.24 * 0.33 * 25 + r_bal
    cb = continuous_beam_udl([p["raster"]] * 3, q_line)
    m_ed = max(abs(min(cb["M_support_kNm"])), max(cb["M_field_kNm"]))
    d = p["rb_h"] - 45
    bend = ec2.bending_rect(m_ed, p["rb_b"], d, p["fck"])
    shear = ec2.shear_beam(cb["V_max_kN"], p["rb_b"], d, 0.012, p["fck"])
    t_ed = m_bal * p["raster"] / 2.0
    tors = ec2.torsion_box(t_ed, cb["V_max_kN"], p["rb_b"], p["rb_h"], 45, p["fck"])
    alt = {f"{b // 10}/{h // 10}": ec2.torsion_box(t_ed, cb["V_max_kN"], b, h, 45, p["fck"])["interaction"]
           for b, h in ((300, 450), (300, 500), (350, 500), (400, 500))}
    return {"q_line_kN_m": q_line, "m_balcony_kNm_m": m_bal, "M_Ed": m_ed, "sumV_ok": cb["check_sumV"],
            "bending": bend, "shear": shear, "T_Ed_kNm": t_ed, "torsion_24_33": tors,
            "torsion_interaction_alternatives": alt}


def bts_horizontal() -> dict:
    p = {k: v(x) for k, x in BPL_I["BTS"].items()}
    gk, _, _ = bts_floor_q()
    a = p["A_floor"]
    side = math.sqrt(a)
    st = [actions.Storey(z, (gk + p["g_walls"] + 0.3 * p["qk"]) * a) for z in p["z_decks"][:-1]]
    st.append(actions.Storey(p["z_decks"][-1], (p["g_roof"] + 0.3 * p["q_roof"]) * a))
    res = _horizontal(st, p["z_decks"][-1], p["h_wind"], side, side)
    # FT-Schubwand 14 cm mit horizontaler Bewehrung rho_w = 0,20 %: V_Rd,s je m Wand (z = 0,8 L)
    v_rd_per_m = 0.002 * 140 * 1000 * ec2.fyd() * 0.8 / 1e6 * 1000  # kN je m Wandlaenge
    res["wall14_V_Rd_s_kN_per_m"] = v_rd_per_m
    res["wall14_length_req_m"] = res["EQ"]["Fb_kN"] / v_rd_per_m
    return res


def bts_base_slab() -> dict:
    """Bodenplatte 45 cm unter FT-Stuetze UG: Durchstanzen mit Abzug Sohldruck (EN 1992-1-1 §6.4.4(2))."""
    p = {k: v(x) for k, x in BPL_I["BTS"].items()}
    _, _, q_ed = bts_floor_q()
    a = p["raster"] ** 2
    n_ed = bts_slab_and_columns()["col_N_Ed_EG"] + q_ed * a * 1.15  # + Decke ueber UG
    d = p["bp_h"] - 60
    sigma = n_ed / (a * 1.15)
    best = None
    for frac in (0.5, 1.0, 1.5, 2.0):  # Rundschnitt a = frac*d, massgebend = Minimum v_Rd/v_Ed
        r = frac * d
        u = 2 * (p["col_b"] + p["col_h"]) + 2 * math.pi * r
        area = (p["col_b"] * p["col_h"] + 2 * r * (p["col_b"] + p["col_h"]) + math.pi * r**2) / 1e6
        v_red = n_ed - sigma * area
        v_ed = 1.15 * v_red * 1e3 / (u * d)
        v_rd = ec2.v_rd_c(d, 0.005, p["fck"]) * 2 * d / r
        eta = v_ed / v_rd
        if best is None or eta > best["eta"]:
            best = {"a_over_d": frac, "u_mm": u, "V_red_kN": v_red, "v_Ed": v_ed, "v_Rd": v_rd, "eta": eta}
    return {"N_Ed_UG": n_ed, "sigma_soil_kPa_d": sigma, "punching": best}


def run() -> dict:
    return {"BTH_vertikal": bth_vertical(), "BTH_horizontal": bth_horizontal(),
            "BTS_decke_stuetzen": bts_slab_and_columns(), "BTS_randbalken": bts_edge_beam(),
            "BTS_horizontal": bts_horizontal(), "BTS_bodenplatte": bts_base_slab()}
