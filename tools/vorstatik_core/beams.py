"""Durchlauftraeger mit Gleichstreckenlast - Dreimomentengleichung (EI konstant), ohne numpy."""
from __future__ import annotations


def _solve_tridiagonal(lower: list[float], diag: list[float], upper: list[float], rhs: list[float]) -> list[float]:
    """Thomas-Algorithmus fuer tridiagonale Systeme (Diagonale dominant)."""
    n = len(diag)
    c, d = [0.0] * n, [0.0] * n
    c[0], d[0] = (upper[0] / diag[0] if n > 1 else 0.0), rhs[0] / diag[0]
    for i in range(1, n):
        den = diag[i] - lower[i] * c[i - 1]
        c[i] = upper[i] / den if i < n - 1 else 0.0
        d[i] = (rhs[i] - lower[i] * d[i - 1]) / den
    x = [0.0] * n
    x[-1] = d[-1]
    for i in range(n - 2, -1, -1):
        x[i] = d[i] - c[i] * x[i + 1]
    return x


def _support_moments(spans: list[float], q: float) -> list[float]:
    n = len(spans)
    m = [0.0] * (n + 1)
    if n > 1:
        lower = [spans[i - 1] if i > 1 else 0.0 for i in range(1, n)]
        diag = [2.0 * (spans[i - 1] + spans[i]) for i in range(1, n)]
        upper = [spans[i] if i < n - 1 else 0.0 for i in range(1, n)]
        rhs = [-q * (spans[i - 1] ** 3 + spans[i] ** 3) / 4.0 for i in range(1, n)]
        m[1:n] = _solve_tridiagonal(lower, diag, upper, rhs)
    return m


def continuous_beam_udl(spans: list[float], q: float) -> dict:
    """Stuetzmomente, Feldmomente, Auflagerkraefte; Endauflager gelenkig. Vorzeichen: Stuetzmoment negativ.

    M_field = groesstes Moment innerhalb des Feldes (kurze Randfelder: Randwert, kann 0 oder negativ sein)."""
    m = _support_moments(spans, q)
    reactions = [0.0] * (len(spans) + 1)
    field, v_max = [], 0.0
    for i, l in enumerate(spans):
        v_left = q * l / 2.0 + (m[i + 1] - m[i]) / l
        v_right = q * l - v_left
        reactions[i] += v_left
        reactions[i + 1] += v_right
        x0 = min(max(v_left / q, 0.0), l)  # Querkraftnullpunkt; ausserhalb des Feldes gilt der Randwert
        field.append(m[i] + v_left * x0 - q * x0**2 / 2.0)
        v_max = max(v_max, abs(v_left), abs(v_right))
    sum_v = sum(reactions)
    return {"M_support_kNm": m, "M_field_kNm": field, "R_kN": reactions, "V_max_kN": v_max,
            "check_sumV": abs(sum_v - q * sum(spans)) < 1e-6 * max(1.0, sum_v)}
