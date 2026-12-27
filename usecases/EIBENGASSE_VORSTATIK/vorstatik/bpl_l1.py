"""Bauplatz L1 (Punkthaus, BWM / immo360grad): Gurtstreifen-FT-System, EG + 9 OG (Plaene 25.11.2026)."""
from __future__ import annotations

from . import actions, ec2
from .beams import continuous_beam_udl
from .inputs import BPL_L1, SITE, v


def _p() -> dict:
    return {k: v(x) for k, x in BPL_L1.items()}


def floor_loads() -> tuple[float, float, float]:
    p = _p()
    gk = p["g_slab"] + p["g_floor"]
    qk = p["qk"] + p["q_tw"]
    return gk, qk, 1.35 * gk + 1.5 * qk


def slab_and_bands(band_h: float | None = None, slab_d: float | None = None) -> dict:
    """Deckenstreifen 3-Feld zwischen Gurtstreifen; Gurtstreifen 3-Feld zwischen Stuetzen (EI konst.)."""
    p = _p()
    _, _, q_ed = floor_loads()
    spans = p["spans"]
    slab = continuous_beam_udl(spans, q_ed)  # je m Breite
    d_s = slab_d or p["d_slab"]
    ld = max(spans) * 1000 / d_s
    ld_lim = ec2.ld_limit(0.005, 30.0, 1.5)  # Innenfeld Durchlaufplatte K = 1,5, rho = 0,5 %
    d_req_slab = max(spans) * 1000 / ld_lim
    r_inner = max(slab["R_kN"][1], slab["R_kN"][2])
    h_b = band_h or p["band_h"]
    q_band = r_inner + 1.35 * (h_b - 160) / 1000 * p["band_b"] / 1000 * 25
    band = continuous_beam_udl(spans, q_band)
    m_ed = max(abs(min(band["M_support_kNm"])), max(band["M_field_kNm"]))
    d_b = h_b - 50
    bend = ec2.bending_rect(m_ed, p["band_b"], d_b, p["fck_band"])
    shear = ec2.shear_beam(band["V_max_kN"], p["band_b"], d_b, 0.015, p["fck_band"])
    h_req = ec2.d_required(m_ed, p["band_b"], p["fck_band"], 0.25) + 50
    return {"q_Ed": q_ed, "slab_l_d": ld, "slab_l_d_lim": ld_lim, "slab_d_req_mm": d_req_slab,
            "slab_R_inner_kN_m": r_inner, "band_q_kN_m": q_band, "band_M_support": band["M_support_kNm"],
            "band_M_field": band["M_field_kNm"], "band_M_Ed": m_ed, "band_V_Ed": band["V_max_kN"],
            "band_R_kN": band["R_kN"], "band_bending": bend, "band_shear": shear,
            "band_h_req_mm_mu025": h_req, "sumV_ok": slab["check_sumV"] and band["check_sumV"]}


def columns(sb: dict, col_in: tuple[float, float] | None = None, fck: float | None = None) -> dict:
    """Innenstuetze EG: Summe Gurtstreifen-Auflagerkraefte ueber 9 Decken + Dach (Dach reduziert)."""
    p = _p()
    gk, qk, q_ed = floor_loads()
    r_floor = max(sb["band_R_kN"][1], sb["band_R_kN"][2])
    roof_ratio = (1.35 * p["g_roof"] + 1.5 * p["q_roof"]) / q_ed
    n_decks = len(p["z_decks"]) - 1
    n_ed = r_floor * (n_decks + roof_ratio)
    b, h = col_in or p["col_in"]
    c = ec2.column_axial(n_ed, b, h, fck or p["fck_col"], 0.02)
    fire = ec2.column_fire_mu_fi(c["eta"], min(b, h), "R90")
    n_k = n_ed / ((1.35 * gk + 1.5 * qk) / (gk + qk))
    return {"N_Ed_inner_EG": n_ed, "section": f"{int(b / 10)}/{int(h / 10)}", "cold": c, "R90": fire,
            "N_k_pile_approx": n_k}


def punching_variant(sb: dict, pilz_d: float, pilz_h: float, col: float = 450.0) -> dict:
    """Variante Flachdecke mit rundem Pilz (Verifikation 05/2026) - V_Ed JE DECKE, nicht kumuliert."""
    p = _p()
    _, _, q_ed = floor_loads()
    a_trib = ((p["spans"][0] + p["spans"][1]) / 2) ** 2
    v_ed = q_ed * a_trib * 1.1
    d_p = pilz_h - 40
    inner = ec2.punching(v_ed, 1.15, ec2.u1_circ(col, d_p), d_p, 0.01, 30.0, u0=4 * col)
    outer = ec2.punching(v_ed, 1.15, ec2.u1_circ(pilz_d, p["d_slab"]), p["d_slab"], 0.008, 30.0)
    return {"V_Ed_per_floor_kN": v_ed, "pilz": f"D{pilz_d / 1000:.1f}/h{pilz_h / 10:.0f}", "u1_pilz": inner,
            "u_out_slab": outer}


def horizontal() -> dict:
    p = _p()
    gk, _, _ = floor_loads()
    a = p["B"] ** 2
    st = [actions.Storey(z, (gk + p["g_walls"] + 0.3 * p["qk"]) * a) for z in p["z_decks"][:-1]]
    st.append(actions.Storey(p["z_decks"][-1], (p["g_roof"] + 0.3 * p["q_roof"]) * a))
    ag = v(SITE["ag_ms2"]) * v(SITE["gamma_I"])
    eq = actions.lateral_force_method(st, p["z_decks"][-1], ag, v(SITE["ground"]), v(SITE["q_behaviour"]))
    eq_c = actions.lateral_force_method(st, p["z_decks"][-1], ag, "C", v(SITE["q_behaviour"]))
    qb0 = 0.5 * 1.25 * v(SITE["vb0_ms"]) ** 2 / 1000.0
    wind = actions.wind_base_shear(actions.qp_wind(31.5, qb0, v(SITE["terrain"])), p["B"], p["B"], 31.5)
    out = {"EQ": {k: x for k, x in eq.items() if k != "F_i_kN"}, "EQ_ground_C_Fb": eq_c["Fb_kN"], "wind": wind}
    for rho_w in (0.0025, 0.004):
        v_wall = rho_w * p["wall_t"] * ec2.fyd() * 0.8 * p["wall_L"] * 1000 / 1e3  # kN je Wand (z = 0,8 L)
        out[f"walls_req_per_dir_rho{rho_w * 100:.2f}%"] = eq["Fb_kN"] / v_wall
        out[f"V_Rd_s_per_wall_kN_rho{rho_w * 100:.2f}%"] = v_wall
    return out


def run() -> dict:
    p = _p()
    base = slab_and_bands()
    h_fix = int(-(-base["band_h_req_mm_mu025"] // 50) * 50)
    fixed = slab_and_bands(band_h=h_fix)
    return {
        "basis_80_27": base, "columns_basis_24_72_C40": columns(base),
        "variante_band_h": h_fix, "band_variante": fixed,
        "columns_variante_40_80_C50": columns(fixed, (400.0, 800.0), 50.0),
        "columns_variante_50_50_C50": columns(fixed, (500.0, 500.0), 50.0),
        "punching_flachdecke_D2.0_h35": punching_variant(base, 2000.0, 350.0),
        "horizontal": horizontal(), "walls_basis": {"t_mm": p["wall_t"], "L_m": p["wall_L"], "n": p["walls_per_dir"]},
    }
