"""Durchlauftraeger mit Gleichstreckenlast - Dreimomentengleichung (EI konstant)."""
from __future__ import annotations

import numpy as np


def continuous_beam_udl(spans: list[float], q: float) -> dict:
    """Stuetzmomente, Feldmomente, Auflagerkraefte; Endauflager gelenkig. Vorzeichen: Stuetzmoment negativ."""
    n = len(spans)
    m = np.zeros(n + 1)
    if n > 1:
        a = np.zeros((n - 1, n - 1))
        rhs = np.zeros(n - 1)
        for i in range(1, n):
            l1, l2 = spans[i - 1], spans[i]
            a[i - 1, i - 1] = 2.0 * (l1 + l2)
            if i - 2 >= 0:
                a[i - 1, i - 2] = l1
            if i < n - 1:
                a[i - 1, i] = l2
            rhs[i - 1] = -q * (l1**3 + l2**3) / 4.0
        m[1:n] = np.linalg.solve(a, rhs)
    reactions = np.zeros(n + 1)
    field = []
    for i, l in enumerate(spans):
        v_left = q * l / 2.0 + (m[i + 1] - m[i]) / l
        reactions[i] += v_left
        reactions[i + 1] += q * l - v_left
        x0 = v_left / q
        field.append(m[i] + v_left * x0 - q * x0**2 / 2.0)
    v_max = max(max(abs(q * l / 2.0 + (m[i + 1] - m[i]) / l), abs(q * l / 2.0 - (m[i + 1] - m[i]) / l))
                for i, l in enumerate(spans))
    sum_v = float(reactions.sum())
    return {"M_support_kNm": m.tolist(), "M_field_kNm": field, "R_kN": reactions.tolist(),
            "V_max_kN": v_max, "check_sumV": abs(sum_v - q * sum(spans)) < 1e-6 * max(1.0, sum_v)}
