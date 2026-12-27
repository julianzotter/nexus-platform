"""BSP/CLT-Deckenstreifen (b = 1 m), gamma-Verfahren EN 1995-1-1 Anh. B sinngemaess (Schickhofer)."""
from __future__ import annotations

import math

E0, G_R = 11600.0, 50.0  # MPa (C24-Lamellen, Rollschubmodul)
F_MK, F_RK = 24.0, 1.10  # MPa (BSP-Bemessung proHolz; ONORM B 1995-1-1 pruefen)


def ei_eff(layers: list[tuple[float, bool]], span_mm: float) -> tuple[float, float, list[float], list[tuple[float, float]]]:
    """EI_eff [Nmm2/m] fuer 3 Laengslagen + 2 Querlagen (5s); Laengslage Mitte gamma = 1."""
    z, pos = 0.0, []
    for t, longitudinal in layers:
        pos.append((t, longitudinal, z + t / 2.0))
        z += t
    lon = [(t, zc) for t, lng, zc in pos if lng]
    cross = [t for t, lng, _ in pos if not lng]
    gam = []
    for i, (t, _) in enumerate(lon):
        if i == 1 and len(lon) == 3:
            gam.append(1.0)
            continue
        tc = cross[0] if i == 0 else cross[-1]
        gam.append(1.0 / (1.0 + math.pi**2 * E0 * t * tc / (G_R * span_mm**2)))
    ea = [E0 * t * 1000.0 for t, _ in lon]
    zs = sum(g * a * zc for g, a, (_, zc) in zip(gam, ea, lon)) / sum(g * a for g, a in zip(gam, ea))
    ei = sum(E0 * 1000.0 * t**3 / 12.0 + g * a * (zc - zs) ** 2 for g, a, (t, zc) in zip(gam, ea, lon))
    return ei, zs, gam, lon


def clt_floor_check(layers: list[tuple[float, bool]], span_m: float, gk: float, qk: float,
                    k_m: float = 0.125, k_v: float = 0.625, kmod: float = 0.8, gamma_m: float = 1.25) -> dict:
    """ULS Biegung + Rollschub, Eigenfrequenz (Einfeld-Ersatz) - 2-Feld-Beiwerte als Standard."""
    l = span_m * 1000.0
    ei, zs, gam, lon = ei_eff(layers, l)
    qd = 1.35 * gk + 1.5 * qk
    m_d = k_m * qd * span_m**2 * 1e6
    v_d = k_v * qd * span_m * 1e3
    z_edge = max(abs(lon[0][1] - zs) * gam[0] + lon[0][0] / 2.0, abs(lon[-1][1] - zs) * gam[-1] + lon[-1][0] / 2.0)
    sig = m_d / ei * E0 * z_edge
    s_out = gam[0] * E0 * lon[0][0] * 1000.0 * abs(lon[0][1] - zs)
    tau_r = v_d * s_out / (ei * 1000.0)
    f1 = math.pi / (2.0 * span_m**2) * math.sqrt(ei * 1e-9 * 1e3 / (gk * 1e3 / 9.81))
    return {"EI_kNm2_m": ei * 1e-9, "q_Ed": qd, "M_Ed_kNm_m": m_d * 1e-6,
            "eta_m": sig / (kmod * F_MK / gamma_m), "eta_rollschub": tau_r / (kmod * F_RK / gamma_m),
            "f1_Hz": f1, "f1_ok_8Hz": f1 >= 8.0}
