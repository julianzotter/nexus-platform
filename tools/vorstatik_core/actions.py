"""Einwirkungen: Wind (ONORM B 1991-1-4 / EN 1991-1-4), Erdbeben (EN 1998-1 + ONORM B 1998-1)."""
from __future__ import annotations

from dataclasses import dataclass

G_ACC = 9.81  # m/s2

# ONORM B 1991-1-4 Tab. 2: qp(z) = a * qb0 * (z/10)^b je Gelaendekategorie (zmin = 5 m angenommen)
_TERRAIN = {"II": (2.10, 0.24), "III": (1.75, 0.29), "IV": (1.20, 0.38)}
# EN 1998-1 Tab. 3.2, Spektrum Typ 1: S, TB, TC, TD
GROUND_TYPE1 = {"A": (1.0, 0.15, 0.4, 2.0), "B": (1.2, 0.15, 0.5, 2.0), "C": (1.15, 0.20, 0.6, 2.0)}


def qp_wind(z: float, qb0: float, terrain: str = "III") -> float:
    """Boeengeschwindigkeitsdruck qp(z) [kN/m2]."""
    a, b = _TERRAIN[terrain]
    return a * qb0 * (max(z, 5.0) / 10.0) ** b


def _interp(x: float, x0: float, x1: float, y0: float, y1: float) -> float:
    if x <= x0:
        return y0
    if x >= x1:
        return y1
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def wind_base_shear(qp: float, b: float, d: float, h: float) -> dict:
    """Gesamtwindkraft auf Baukoerper, EN 1991-1-4 Tab. 7.1 (D/E) + §7.2.2(3) Korrelationsbeiwert.

    b = angestroemte Breite, d = Tiefe in Windrichtung, h = Hoehe [m]."""
    hd = h / d
    c_d = _interp(hd, 0.25, 1.0, 0.7, 0.8)
    c_e = _interp(hd, 0.25, 1.0, -0.3, -0.5) if hd <= 1.0 else _interp(hd, 1.0, 5.0, -0.5, -0.7)
    f_corr = _interp(hd, 1.0, 5.0, 0.85, 1.0)
    force = qp * (c_d - c_e) * f_corr * b * h
    return {"h_d": hd, "cpe_D": c_d, "cpe_E": c_e, "f_corr": f_corr, "F_kN": force,
            "M0_kNm": force * h / 2.0}


def sd_design(t: float, ag: float, ground: str, q: float, beta: float = 0.2) -> float:
    """Bemessungsspektrum Sd(T) [m/s2], EN 1998-1 §3.2.2.5 Gl. (3.13)-(3.16)."""
    s, tb, tc, td = GROUND_TYPE1[ground]
    if t <= tb:
        return ag * s * (2.0 / 3.0 + t / tb * (2.5 / q - 2.0 / 3.0))
    if t <= tc:
        return ag * s * 2.5 / q
    if t <= td:
        return max(ag * s * 2.5 / q * tc / t, beta * ag)
    return max(ag * s * 2.5 / q * tc * td / t**2, beta * ag)


@dataclass(frozen=True)
class Storey:
    z: float  # Hoehe der Deckenebene ueber Einspannung [m]
    w: float  # seismisches Gewicht G + psi_E*Q der Ebene [kN]


def lateral_force_method(storeys: list[Storey], height: float, ag: float, ground: str, q: float,
                         ct: float = 0.05, gamma_i: float = 1.0) -> dict:
    """Vereinfachtes Antwortspektrenverfahren, EN 1998-1 §4.3.3.2 (Gl. 4.5, 4.6, 4.11)."""
    t1 = ct * height**0.75
    _, _, tc, _ = GROUND_TYPE1[ground]
    lam = 0.85 if (t1 <= 2 * tc and len(storeys) > 2) else 1.0
    sd = sd_design(t1, ag * gamma_i, ground, q)
    w_tot = sum(s.w for s in storeys)
    fb = sd / G_ACC * w_tot * lam
    zw = sum(s.z * s.w for s in storeys)
    forces = [fb * s.z * s.w / zw for s in storeys]
    m0 = sum(f * s.z for f, s in zip(forces, storeys))
    return {"T1_s": t1, "lambda": lam, "Sd_ms2": sd, "W_kN": w_tot, "Fb_kN": fb,
            "Fb_over_W": fb / w_tot, "M0_kNm": m0, "F_i_kN": forces}
