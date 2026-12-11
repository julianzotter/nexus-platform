"""Tests for rfem_mapping.py (run: python test_rfem_mapping.py, or pytest)."""

from __future__ import annotations

import itertools

import numpy as np

import fem2d
from rfem_mapping import (
    Axes,
    U,
    forces_from_rfem,
    forces_to_rfem,
    model_from_rfem,
    nodal_from_rfem,
    nodal_to_rfem,
    station_disp_to_rfem,
    tau,
)

AXES = [Axes(True), Axes(False), Axes(False, True)]
ORIENT = [((0, 0), (5, 0)), ((5, 0), (0, 0)), ((0, 0), (0, 4)), ((0, 4), (0, 0)), ((0, 0), (3, 2)), ((3, 2), (0, 0))]
E_KN, A_M2, I_M4, L, Q, P, H = 2.1e8, 5.38e-3, 8.356e-5, 6.0, 10.0, 20.0, 4.0
RTOL = 1e-9


def close(a: float, b: float) -> bool:
    return abs(a - b) <= RTOL * max(abs(b), 1e-12)


def test_roundtrip() -> None:
    rng = np.random.default_rng(0)
    for ax, (xi, xj) in itertools.product(AXES, ORIENT):
        t = tau(xi, xj, ax)
        N, V, M = rng.normal(size=3) * [1e4, 1e4, 1e7]
        back = forces_from_rfem(**{"t": t, "ax": ax, **forces_to_rfem(N, V, M, t, ax)})
        assert close(back["N"], N) and close(back["V"], V) and close(back["M"], M)
        for kind in ("disp", "force"):
            u = list(rng.normal(size=3))
            assert np.allclose(nodal_from_rfem(nodal_to_rfem(u, ax, kind), ax, kind), u, rtol=RTOL)


def test_local_z_rules() -> None:
    """KB 001449 / manual 004142: z has positive Z-part (Z down -> physically down); vertical: y || Y."""
    ax = Axes(True)
    assert tau((0, 0), (5, 0), ax) == -1.0 and tau((5, 0), (0, 0), ax) == 1.0
    assert tau((0, 0), (0, 4), ax) == -1.0 and tau((0, 4), (0, 0), ax) == -1.0  # vertical: y || +Y either way


def ss_beam(reverse: bool) -> dict:
    i, j = ("B", "A") if reverse else ("A", "B")
    return {
        "nodes": [{"id": "A", "X": 0.0, "Z": 0.0}, {"id": "B", "X": L, "Z": 0.0}],
        "materials": {"S": {"E": E_KN}},
        "sections": {"P": {"A": A_M2, "I": I_M4, "h": 0.3}},
        "elements": [{"id": "E1", "i": i, "j": j, "mat": "S", "sec": "P"}],
        "supports": [{"node": "A", "dofs": ["uX", "uZ"]}, {"node": "B", "dofs": ["uZ"]}],
        "load_cases": {"LC1": {"member": [{"el": "E1", "dir": "Z", "q1": Q}]}},
    }


def test_simply_supported_z_down() -> None:
    """q_Z = +10 kN/m downward: My_mid = +qL^2/8, Vz(0+) = +qL/2, uZ_mid = +5qL^4/(384EI), both member directions."""
    ax = Axes(True)
    for rev in (False, True):
        fm = model_from_rfem(ss_beam(rev), ax)
        r = fem2d.run(fm, 11)["cases"]["LC1"]
        st = r["elements"][0]["stations"]
        xi, xj = [(n["x"], n["y"]) for n in fm["nodes"] if n["id"] == fm["elements"][0]["i"]][0], [
            (n["x"], n["y"]) for n in fm["nodes"] if n["id"] == fm["elements"][0]["j"]
        ][0]
        t = tau(xi, xj, ax)
        mid = forces_to_rfem(st[5]["N"], st[5]["V"], st[5]["M"], t, ax)
        left = st[0] if not rev else st[-1]
        vl = forces_to_rfem(left["N"], left["V"], left["M"], t, ax)["Vz"]
        assert close(mid["My"], Q * L**2 / 8)
        assert close(vl, Q * L / 2) if not rev else close(vl, -Q * L / 2)
        uz = station_disp_to_rfem(st[5]["u"], st[5]["v"], xi, xj, ax)["uZ"]
        assert close(uz, 5 * Q * (L * 1e3) ** 4 / (384 * E_KN * 1e-3 * I_M4 * 1e12) * 1.0)


def test_cantilever_column_z_down() -> None:
    """Column fixed at base, PX = +20 kN at top (H = 4 m): My_base = -P*H (tension on -X face, local z = +X)."""
    ax = Axes(True)
    rm = {
        "nodes": [{"id": "A", "X": 0.0, "Z": 0.0}, {"id": "B", "X": 0.0, "Z": -H}],
        "materials": {"S": {"E": E_KN}},
        "sections": {"P": {"A": A_M2, "I": I_M4}},
        "elements": [{"id": "C", "i": "A", "j": "B", "mat": "S", "sec": "P"}],
        "supports": [{"node": "A", "dofs": ["uX", "uZ", "phiY"]}],
        "load_cases": {"LC1": {"nodal": [{"node": "B", "PX": P, "PZ": 0.0, "MY": 0.0}]}},
    }
    fm = model_from_rfem(rm, ax)
    st = fem2d.run(fm, 11)["cases"]["LC1"]["elements"][0]["stations"]
    t = tau((0, 0), (0, H * 1e3), ax)
    base = forces_to_rfem(st[0]["N"], st[0]["V"], st[0]["M"], t, ax)
    assert close(base["My"], -P * H)


def test_units() -> None:
    assert U["stress"] * E_KN == 210000.0 and close(U["area"] * A_M2, 5380.0) and close(U["inertia"] * I_M4, 8.356e7)


if __name__ == "__main__":
    tests = [
        test_roundtrip,
        test_local_z_rules,
        test_simply_supported_z_down,
        test_cantilever_column_z_down,
        test_units,
    ]
    for f in tests:
        f()
        print("PASS", f.__name__)
    print(f"SUMMARY mapping: {len(tests)}/{len(tests)} PASS")
