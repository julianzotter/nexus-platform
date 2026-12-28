"""EN 1992-1-1 / -1-2 Vorbemessungsfunktionen (Querschnitt). Eingaben mm, kN, kNm, MPa."""
from __future__ import annotations

import math

GAMMA_C, GAMMA_S, F_YK = 1.5, 1.15, 550.0  # B550 (ONORM B 4707)
ALPHA_CC = 0.85  # konservativ; ONORM B 1992-1-1 NDP pruefen (Reserve falls 1,0)
MU_LIM = 0.296  # xi_lim = 0,45 (EN 1992-1-1 §5.6.3, C <= 50/60)


def fcd(fck: float) -> float:
    return ALPHA_CC * fck / GAMMA_C


def fyd() -> float:
    return F_YK / GAMMA_S


def bending_rect(m_ed: float, b: float, d: float, fck: float) -> dict:
    """Rechteckquerschnitt ohne Druckbewehrung, Parabel-Rechteck vereinfacht (omega = 1-sqrt(1-2mu))."""
    mu = m_ed * 1e6 / (b * d**2 * fcd(fck))
    if mu > MU_LIM:
        return {"mu_Eds": mu, "eta": mu / MU_LIM, "As_mm2": None, "note": "mu > mu_lim: Querschnitt zu klein"}
    omega = 1.0 - math.sqrt(1.0 - 2.0 * mu)
    a_s = omega * b * d * fcd(fck) / fyd()
    return {"mu_Eds": mu, "eta": mu / MU_LIM, "As_mm2": a_s, "rho_l": a_s / (b * d)}


def d_required(m_ed: float, b: float, fck: float, mu_target: float = MU_LIM) -> float:
    """Erforderliche statische Hoehe d [mm] fuer mu_Eds = mu_target."""
    return math.sqrt(m_ed * 1e6 / (b * fcd(fck) * mu_target))


def v_rd_c(d: float, rho_l: float, fck: float, sigma_cp: float = 0.0) -> float:
    """Schubspannungswiderstand ohne Querkraftbewehrung [MPa], EN 1992-1-1 Gl. (6.2a/b), (6.47)."""
    k = min(2.0, 1.0 + math.sqrt(200.0 / d))
    v_min = 0.035 * k**1.5 * math.sqrt(fck)
    return max(0.18 / GAMMA_C * k * (100.0 * min(rho_l, 0.02) * fck) ** (1 / 3), v_min) + 0.1 * sigma_cp


def shear_beam(v_ed: float, b: float, d: float, rho_l: float, fck: float, theta_deg: float = 45.0) -> dict:
    """Querkraft Balken: V_Rd,c, V_Rd,max (alpha_cw=1, nu1 = 0,6(1-fck/250)), erf. asw/s [cm2/m]."""
    vrdc = v_rd_c(d, rho_l, fck) * b * d / 1e3
    z = 0.9 * d
    nu1 = 0.6 * (1.0 - fck / 250.0)
    th = math.radians(theta_deg)
    vrdmax = b * z * nu1 * fcd(fck) / (1 / math.tan(th) + math.tan(th)) / 1e3
    asw_s = max(0.0, v_ed) * 1e3 / (z * fyd() / math.tan(th)) * 1e3 / 100.0  # mm2/mm -> cm2/m
    return {"V_Rd_c_kN": vrdc, "V_Rd_max_kN": vrdmax, "eta_c": v_ed / vrdc, "eta_max": v_ed / vrdmax,
            "asw_s_cm2_m": asw_s if v_ed > vrdc else 0.0}


def punching(v_ed: float, beta: float, u1: float, d: float, rho_l: float, fck: float,
             u0: float | None = None, k_max: float = 1.5) -> dict:
    """Durchstanzen, EN 1992-1-1 §6.4.3-6.4.5. v_ed [kN] je Deckenebene (nicht kumuliert!).

    Ohne u0 wird der Nachweis am Stuetzenrand (v_Rd,max) nicht gefuehrt; status gilt dann nur fuer u1."""
    ved = beta * v_ed * 1e3 / (u1 * d)
    vrdc = v_rd_c(d, rho_l, fck)
    out = {"v_Ed": ved, "v_Rd_c": vrdc, "eta_c": ved / vrdc, "eta_with_reinf": ved / (k_max * vrdc)}
    if u0:
        nu = 0.6 * (1.0 - fck / 250.0)
        out["eta_max_u0"] = beta * v_ed * 1e3 / (u0 * d) / (0.4 * nu * fcd(fck))
    face_ok = out.get("eta_max_u0", 0.0) <= 1  # Stuetzenrand: immer massgebend, auch ohne Durchstanzbewehrung
    out["status"] = ("FAIL" if not face_ok else "PASS" if out["eta_c"] <= 1 else
                     "PASS mit Durchstanzbewehrung" if out["eta_with_reinf"] <= 1 else "FAIL")
    return out


def u1_rect(c1: float, c2: float, d: float) -> float:
    return 2.0 * (c1 + c2) + 4.0 * math.pi * d


def u1_circ(diameter: float, d: float) -> float:
    return math.pi * (diameter + 4.0 * d)


def ld_limit(rho: float, fck: float, k_sys: float, rho_comp: float = 0.0) -> float:
    """Grenzschlankheit l/d, EN 1992-1-1 §7.4.2 Gl. (7.16a/b)."""
    rho0 = math.sqrt(fck) * 1e-3
    sf = math.sqrt(fck)
    if rho <= rho0:
        return k_sys * (11 + 1.5 * sf * rho0 / rho + 3.2 * sf * (rho0 / rho - 1) ** 1.5)
    return k_sys * (11 + 1.5 * sf * rho0 / (rho - rho_comp) + sf / 12 * math.sqrt(rho_comp / rho0))


def column_axial(n_ed: float, b: float, h: float, fck: float, rho_s: float = 0.01) -> dict:
    """Zentrischer Druck N_Rd = Ac*fcd + As*fyd (ohne Theorie II. O./Imperfektion -> Vorbemessung)."""
    ac = b * h
    n_rd = (ac * fcd(fck) + rho_s * ac * fyd()) / 1e3
    return {"N_Rd_kN": n_rd, "eta": n_ed / n_rd, "rho_s": rho_s}


# EN 1992-1-2 Tab. 5.2a Methode A, Stuetzen mehrseitig beflammt: b_min [mm] je mu_fi (0,2 / 0,5 / 0,7)
_FIRE_BMIN = {"R60": (200.0, 250.0, 350.0), "R90": (200.0, 300.0, 350.0)}


def column_fire_mu_fi(eta_cold: float, b_min_side: float, rating: str = "R90", eta_fi: float = 0.7) -> dict:
    """mu_fi = eta_fi * N_Ed/N_Rd (EN 1992-1-2 §2.4.2(3), §5.3.2(3)); zulaessiges mu_fi fuer b vorhanden."""
    mu_fi = eta_fi * eta_cold
    b02, b05, b07 = _FIRE_BMIN[rating]
    if b_min_side < b02:
        mu_allow = 0.0
    elif b_min_side <= b05:
        mu_allow = 0.2 + 0.3 * (b_min_side - b02) / (b05 - b02)
    else:
        mu_allow = min(0.7, 0.5 + 0.2 * (b_min_side - b05) / (b07 - b05))
    return {"mu_fi": mu_fi, "mu_fi_allow": mu_allow, "eta": mu_fi / mu_allow if mu_allow else math.inf,
            "rating": rating, "note": "gilt fuer l0,fi <= 3 m, e <= 0,15 b, As <= 4 % Ac"}


def torsion_box(t_ed: float, v_ed: float, b: float, h: float, cover_axis: float, fck: float,
                theta_deg: float = 45.0) -> dict:
    """Torsion duennwandiger Ersatzhohlquerschnitt, EN 1992-1-1 §6.3.2 Gl. (6.26)-(6.30)."""
    area, perim = b * h, 2.0 * (b + h)
    tef = max(area / perim, 2.0 * cover_axis)
    ak = (b - tef) * (h - tef)
    uk = 2.0 * ((b - tef) + (h - tef))
    th = math.radians(theta_deg)
    nu = 0.6 * (1.0 - fck / 250.0)
    trdmax = 2.0 * nu * fcd(fck) * ak * tef * math.sin(th) * math.cos(th) / 1e6
    vrdmax = shear_beam(v_ed, b, 0.9 * h, 0.01, fck, theta_deg)["V_Rd_max_kN"]
    inter = t_ed / trdmax + v_ed / vrdmax
    asw_s = t_ed * 1e6 / (2.0 * ak * fyd() / math.tan(th))  # mm2/mm je Schenkel
    asl = t_ed * 1e6 * uk / (2.0 * ak * fyd()) / math.tan(th)
    return {"t_ef_mm": tef, "T_Rd_max_kNm": trdmax, "interaction": inter,
            "asw_s_cm2_m_per_leg": asw_s * 10.0, "Asl_cm2": asl / 100.0,
            "status": "PASS" if inter <= 1.0 else "FAIL"}
