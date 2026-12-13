"""Synthetic reference: simply supported Euler-Bernoulli beam under full-span UDL."""
from math import isfinite

VERSION = "1.2.0"

def beam_udl(L_mm: float, q_N_per_mm: float, E_MPa: float, I_mm4: float) -> dict:
    vals = (L_mm, q_N_per_mm, E_MPa, I_mm4)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not isfinite(v) for v in vals):
        raise ValueError("All values must be finite real numbers")
    if min(L_mm, E_MPa, I_mm4) <= 0 or q_N_per_mm < 0:
        raise ValueError("L, E, I must be positive; q must be nonnegative (downward)")
    r = q_N_per_mm * L_mm / 2
    m = q_N_per_mm * L_mm**2 / 8
    w = 5 * q_N_per_mm * L_mm**4 / (384 * E_MPa * I_mm4)
    if not all(map(isfinite, (r, m, w))):
        raise ValueError("Nonfinite output")
    return {"reaction_left_N": r, "reaction_right_N": r, "max_sagging_moment_Nmm": m,
            "max_downward_deflection_mm": w, "kernel_version": VERSION, "scope": "analytic_reference_not_design_check"}
