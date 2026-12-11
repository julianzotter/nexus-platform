#!/usr/bin/env python3
"""Benchmark suite for fem2d (Plan v1.3 §6): analytical targets, binary PASS/FAIL.

Usage: python benchmarks.py [--json out.json]   (exit code 1 on any FAIL)
Data: IPE300 E=210000 N/mm2, A=5380 mm2, I=8.356e7 mm4, h=300 mm, L=6000 mm, q=10 N/mm, P=10 kN.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fem2d  # noqa: E402

E, A, I, H, L, Q, P = 210000.0, 5380.0, 8.356e7, 300.0, 6000.0, 10.0, 10000.0
EI = E * I
TOL = 1e-9
MAT = {"S": {"E": E, "alpha": 1.2e-5}}
SEC = {"IPE300": {"A": A, "I": I, "h": H}}


def model(nodes: list[tuple[float, float]], els: list[tuple[int, int, list[str]]], sup: list[dict[str, Any]],
          member: list[dict[str, Any]] | None = None, nodal: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return {"nodes": [{"id": k, "x": x, "y": y} for k, (x, y) in enumerate(nodes)],
            "materials": MAT, "sections": SEC,
            "elements": [{"id": k, "i": i, "j": j, "mat": "S", "sec": "IPE300", "release": r}
                         for k, (i, j, r) in enumerate(els)],
            "supports": sup, "load_cases": {"LC1": {"member": member or [], "nodal": nodal or []}}}


def chain(n: int, length: float = L) -> tuple[list[tuple[float, float]], list[tuple[int, int, list[str]]]]:
    xs = np.linspace(0.0, length, n + 1)
    return [(float(x), 0.0) for x in xs], [(k, k + 1, []) for k in range(n)]


def udl(n: int, q: float = -Q) -> list[dict[str, Any]]:
    return [{"el": k, "type": "dist", "dir": "local_y", "q1": q} for k in range(n)]


def case(data: dict[str, Any], name: str = "LC1", n_st: int = 11) -> dict[str, Any]:
    return fem2d.run(data, n_st)["cases"][name]


def st(c: dict[str, Any], el: int, k: int) -> dict[str, float]:
    return c["elements"][el]["stations"][k]


def b1() -> list[tuple[str, float, float]]:
    n, e = chain(1)
    c = case(model(n, e, [{"node": 0, "dofs": ["u", "v", "phi"]}], nodal=[{"node": 1, "Fy": -P}]))
    return [("B1 v_tip", c["nodes"][1]["u"][1], -P * L**3 / (3 * EI)),
            ("B1 phi_tip", c["nodes"][1]["u"][2], -P * L**2 / (2 * EI))]


def b2() -> list[tuple[str, float, float]]:
    n, e = chain(2)
    c = case(model(n, e, [{"node": 0, "dofs": ["u", "v"]}, {"node": 2, "dofs": ["v"]}], udl(2)))
    n1, e1 = chain(1)
    c1 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}], udl(1)), n_st=3)
    return [("B2 v_mid (2 El.)", c["nodes"][1]["u"][1], -5 * Q * L**4 / (384 * EI)),
            ("B2 M_mid", st(c, 0, -1)["M"], Q * L**2 / 8),
            ("B2 v_mid 1 El. Feld (T13)", st(c1, 0, 1)["v"], -5 * Q * L**4 / (384 * EI))]


def b3_b4() -> list[tuple[str, float, float]]:
    n, e = chain(2)
    c3 = case(model(n, e, [{"node": 0, "dofs": ["u", "v", "phi"]}, {"node": 2, "dofs": ["u", "v", "phi"]}], udl(2)))
    n1, e1 = chain(1)
    c4 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v", "phi"]}, {"node": 1, "dofs": ["v"]}], udl(1)))
    return [("B3 M_end", st(c3, 0, 0)["M"], -Q * L**2 / 12),
            ("B3 v_mid", c3["nodes"][1]["u"][1], -Q * L**4 / (384 * EI)),
            ("B4 R_B", c4["nodes"][1]["R"][1], 3 * Q * L / 8), ("B4 M_A", st(c4, 0, 0)["M"], -Q * L**2 / 8)]


def b5_b6_b7() -> list[tuple[str, float, float]]:
    n, e = chain(2, 2 * L)
    sup5 = [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}, {"node": 2, "dofs": ["v"]}]
    c5 = case(model(n, e, sup5, udl(2)))
    n1, e1 = chain(1)
    c6 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v", "phi"]},
                             {"node": 1, "dofs": ["u", "phi"], "prescribed": {"v": -10.0}}]))
    c7 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v", "phi"]}], nodal=[{"node": 1, "Fx": P}]))
    return [("B5 M_B", st(c5, 0, -1)["M"], -Q * L**2 / 8), ("B5 R_B", c5["nodes"][1]["R"][1], 10 * Q * L / 8),
            ("B6 |M|", abs(st(c6, 0, 0)["M"]), 6 * EI * 10 / L**2),
            ("B6 |V|", abs(st(c6, 0, 0)["V"]), 12 * EI * 10 / L**3),
            ("B7 u", c7["nodes"][1]["u"][0], P * L / (E * A))]


def b8() -> list[tuple[str, float, float]]:
    a = math.radians(30.0)
    nodes = [(0.0, 0.0), (L * math.cos(a), L * math.sin(a))]
    sup = [{"node": 0, "dofs": ["u", "v", "phi"]}]
    ca = case(model(nodes, [(0, 1, [])], sup, nodal=[{"node": 1, "Fx": P * math.sin(a), "Fy": -P * math.cos(a)}]))
    cb = case(model(nodes, [(0, 1, [])], sup, nodal=[{"node": 1, "Fy": -P}]))
    da, db = ca["elements"][0]["end_disp_local"], cb["elements"][0]["end_disp_local"]
    return [("B8a v_local", da[4], -P * L**3 / (3 * EI)), ("B8b v_local", db[4], -P * math.cos(a) * L**3 / (3 * EI)),
            ("B8b u_local", db[3], -P * math.sin(a) * L / (E * A))]


def b9_b10_b11() -> list[tuple[str, float, float]]:
    a = math.radians(30.0)
    nodes = [(0.0, 0.0), (L * math.cos(a), L * math.sin(a))]
    c9 = case(model(nodes, [(0, 1, [])], [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}],
                    [{"el": 0, "type": "dist", "dir": "global_Y", "q1": -Q}]), n_st=3)
    n1, e1 = chain(1)
    c10 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}],
                     [{"el": 0, "type": "point", "dir": "local_y", "Py": -P, "a": 2000.0}]), n_st=4)
    k = 3 * EI / L**3
    c11 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v", "phi"]}, {"node": 1, "springs": {"v": k}}],
                     nodal=[{"node": 1, "Fy": -P}]))
    return [("B9 M_mid", st(c9, 0, 1)["M"], Q * L**2 * math.cos(a) / 8), ("B9 R_vA", c9["nodes"][0]["R"][1], Q * L / 2),
            ("B9 R_hA/R_vA (=0)", c9["nodes"][0]["R"][0] / c9["nodes"][0]["R"][1] + 1.0, 1.0),
            ("B10 M_P", st(c10, 0, 1)["M"], P * 2000 * 4000 / L), ("B10 v_P (1 El., T13)", st(c10, 0, 1)["v"],
                                                                     -P * 2000**2 * 4000**2 / (3 * EI * L)),
            ("B11 v_tip", c11["nodes"][1]["u"][1], -P / (k + 3 * EI / L**3))]


def b13_b14_b15() -> list[tuple[str, float, float]]:
    nodes = [(0.0, 0.0), (2000.0, 0.0), (L, 0.0)]
    c13 = case(model(nodes, [(0, 1, []), (1, 2, ["phi_i"])], [{"node": 0, "dofs": ["u", "v", "phi"]},
                                                            {"node": 2, "dofs": ["v"]}], udl(2)))
    n1, e1 = chain(1)
    d14 = model(n1, e1, [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}],
                [{"el": 0, "type": "dist", "dir": "local_y", "q1": 0.0, "q2": -Q}])
    c14 = case(d14)
    s14 = np.array(c14["elements"][0]["end_forces"])
    ld = [{"type": "dist", "a": 0.0, "b": L, "q1": 0.0, "q2": -Q}]
    m14 = fem2d.section_forces(s14, ld, L / math.sqrt(3))[2]
    c15 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"], "angle_deg": 30.0}], udl(1)))
    rn = Q * L / (2 * math.cos(math.radians(30)))
    return [("B13 M_A", st(c13, 0, 0)["M"], -6.0e7), ("B13 R_C", c13["nodes"][2]["R"][1], 2.0e4),
            ("B13 M_hinge/M_A (=0)", st(c13, 1, 0)["M"] / 6.0e7 + 1.0, 1.0),
            ("B14 R_A", c14["nodes"][0]["R"][1], Q * L / 6), ("B14 R_B", c14["nodes"][1]["R"][1], Q * L / 3),
            ("B14 M_max", m14, Q * L**2 / (9 * math.sqrt(3))),
            ("B15 H_A", c15["nodes"][0]["R"][0], rn * 0.5), ("B15 N", st(c15, 0, 5)["N"], -rn * 0.5)]


def b16_b17() -> list[tuple[str, float, float]]:
    n1, e1 = chain(1)
    c16 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v", "phi"]}, {"node": 1, "dofs": ["u", "v", "phi"]}],
                     [{"el": 0, "type": "temp", "dT_N": 10.0, "dT_M": 10.0}]))
    nodes = [(0.0, 0.0), (3000.0, 3000.0), (6000.0, 0.0)]
    c17 = case(model(nodes, [(0, 1, ["phi_i", "phi_j"]), (1, 2, ["phi_i", "phi_j"])],
                     [{"node": 0, "dofs": ["u", "v"]}, {"node": 2, "dofs": ["u", "v"]}], nodal=[{"node": 1, "Fy": -P}]))
    lb, s45 = 3000 * math.sqrt(2), math.sin(math.pi / 4)
    return [("B16 N", st(c16, 0, 5)["N"], -E * A * 1.2e-5 * 10), ("B16 M", st(c16, 0, 5)["M"], EI * 1.2e-5 * 10 / H),
            ("B17 N", st(c17, 0, 5)["N"], -P / (2 * s45)), ("B17 v_apex", c17["nodes"][1]["u"][1],
                                                              -P * lb / (2 * E * A * s45**2))]


def b18_b19_b20() -> list[tuple[str, float, float]]:
    n, e = chain(2)
    d = model(n, e, [{"node": 0, "dofs": ["u", "v"]}, {"node": 2, "dofs": ["v"]}], udl(2))
    d["load_cases"]["LC2"] = {"nodal": [{"node": 1, "Fy": -P}]}
    d["combinations"] = {"CO1": {"LC1": 1.0, "LC2": 1.0}}
    r = fem2d.run(d)["cases"]
    vs = r["LC1"]["nodes"][1]["u"][1] + r["LC2"]["nodes"][1]["u"][1]
    n1, e1 = chain(1)
    sup = [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}]
    c19 = case(model(n1, e1, sup, [{"el": 0, "type": "point", "Py": -P, "a": 2000.0},
                                   {"el": 0, "type": "dist", "q1": -Q, "a": 3000.0, "b": 6000.0}]))
    m0 = 1.0e7
    c20 = case(model(n1, e1, sup, [{"el": 0, "type": "moment", "M": m0, "a": 2000.0}]))
    s20 = np.array(c20["elements"][0]["end_forces"])
    ld = [{"type": "moment", "M": m0, "a": 2000.0}]
    return [("B18 superposition", r["CO1"]["nodes"][1]["u"][1], vs),
            ("B19 R_A", c19["nodes"][0]["R"][1], P * 4000 / L + Q * 3000 * 1500 / L),
            ("B20 R_A", c20["nodes"][0]["R"][1], m0 / L),
            ("B20 M(a-)", fem2d.section_forces(s20, ld, 2000.0 - 1e-9)[2], m0 * 2000 / L),
            ("B20 M(a+)", fem2d.section_forces(s20, ld, 2000.0 + 1e-9)[2], -m0 * 4000 / L)]


def c_checks() -> list[tuple[str, float, float]]:
    n, e = chain(3)
    m = fem2d.Model(model(n, e, []))
    K, _ = fem2d.assemble(m, [[] for _ in m.els], np.zeros(m.N))
    ev = np.linalg.eigvalsh(K)
    deficit = int(np.sum(np.abs(ev) < 1e-12 * ev.max()))
    k = fem2d.k_local(E, A, I, L)
    rigid = np.array([1.0, 2.0, 1e-3, 1.0, 2.0 + 1e-3 * L, 1e-3])  # translation + rotation 1e-3 rad
    n1, e1 = chain(1)
    try:
        case(model(n1, e1, [{"node": 0, "dofs": ["u", "v"]}], nodal=[{"node": 1, "Fy": -P}]))
        mech = 0.0
    except fem2d.MechanismError:
        mech = 1.0
    m0 = 1.0e7
    c3 = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v", "phi"]}], nodal=[{"node": 1, "M": m0}]))
    return [("C1 rank deficit", float(deficit), 3.0),
            ("C1 |k d_rigid|/|k| (=0)", np.linalg.norm(k @ rigid) / np.linalg.norm(k) + 1, 1.0),
            ("C2 MechanismError raised", mech, 1.0),
            ("C3 phi_tip", c3["nodes"][1]["u"][2], m0 * L / EI),
            ("C3 v_tip", c3["nodes"][1]["u"][1], m0 * L**2 / (2 * EI)),
            ("C3 M const (mid)", st(c3, 0, 5)["M"], m0)]


def raises(data: dict[str, Any], exc: type[BaseException]) -> float:
    """1.0 if fem2d.run(data) raises exc, else 0.0."""
    try:
        fem2d.run(data)
    except exc:
        return 1.0
    return 0.0


def b21_b24() -> list[tuple[str, float, float]]:
    """Review N1 (F8): propped cantilever point load, projection basis, spring reaction, settlement."""
    n1, e1 = chain(10)
    a, b = 0.3 * L, 0.7 * L
    c = case(model(n1, e1, [{"node": 0, "dofs": ["u", "v", "phi"]}, {"node": 10, "dofs": ["v"]}],
                   nodal=[{"node": 3, "Fy": -P}]))
    beta = math.radians(30.0)
    nb: list[tuple[float, float]] = [(0.0, 0.0), (L * math.cos(beta), L * math.sin(beta))]
    eb: list[tuple[int, int, list[str]]] = [(0, 1, [])]
    w = 0.4
    cp = case(model(nb, eb, [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}],
                    member=[{"el": 0, "type": "dist", "dir": "global_Y", "q1": -w, "basis": "projection"}]))
    ns, es = chain(1)
    k = 3 * EI / L**3
    cs = case(model(ns, es, [{"node": 0, "dofs": ["u", "v", "phi"]}, {"node": 1, "springs": {"v": k}}],
                    nodal=[{"node": 1, "Fy": -P}]))
    dl = -5.0
    cd = case(model(ns, es, [{"node": 0, "dofs": ["u", "v", "phi"]},
                             {"node": 1, "dofs": ["v"], "prescribed": {"v": dl}}]))
    return [("B21 R_B propped", c["nodes"][10]["R"][1], P * a**2 * (3 * L - a) / (2 * L**3)),
            ("B21 M(0) propped", c["nodes"][0]["R"][2], P * a * b * (L + b) / (2 * L**2)),
            ("B21 M under load", st(c, 3, 0)["M"], P * a**2 * (3 * L - a) / (2 * L**3) * b),
            ("B22 R_A projection", cp["nodes"][0]["R"][1], w * L * math.cos(beta) / 2),
            ("B22 M_mid projection", st(cp, 0, 5)["M"], w * (L * math.cos(beta))**2 / 8),
            ("B23 spring reaction", cs["nodes"][1]["R"][1], k * P / (k + 3 * EI / L**3)),
            ("B24 R_B settlement", cd["nodes"][1]["R"][1], 3 * EI * dl / L**3),
            ("B24 M(0) settlement", st(cd, 0, 0)["M"], 3 * EI * dl / L**2)]


def b25_b27() -> list[tuple[str, float, float]]:
    """Rotational spring, slender cantilever L/h=1000, temperature gradient field value."""
    ns, es = chain(1)
    kphi = 5.0e10
    cr = case(model(ns, es, [{"node": 0, "dofs": ["u", "v"], "springs": {"phi": kphi}}], nodal=[{"node": 1, "Fy": -P}]))
    hs, Ls = 10.0, 10000.0
    slim = model([(0.0, 0.0), (Ls, 0.0)], [(0, 1, [])], [{"node": 0, "dofs": ["u", "v", "phi"]}],
                 nodal=[{"node": 1, "Fy": -1.0}])
    slim["sections"] = {"IPE300": {"A": hs * hs, "I": hs**4 / 12, "h": hs}}
    csl = case(slim)
    dT, alpha = 20.0, 1.2e-5
    nt, et = chain(1)
    ct = case(model(nt, et, [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}],
                    member=[{"el": 0, "type": "temp", "dT_M": dT}]))
    return [("B25 v_tip rot. spring", cr["nodes"][1]["u"][1], -P * (L**3 / (3 * EI) + L**2 / kphi)),
            ("B26 v_tip L/h=1000", csl["nodes"][1]["u"][1], -Ls**3 / (3 * E * hs**4 / 12)),
            ("B27 v_mid temp gradient", st(ct, 0, 5)["v"], alpha * dT * L**2 / (8 * H))]


def v_checks() -> list[tuple[str, float, float]]:
    """Review N1 F1/F2/F3/F6/F9: invalid input must raise; valid edge cases must solve."""
    n, e = chain(1)
    sup = [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}]
    bad = {"V1 key typo q": [{"el": 0, "type": "dist", "q": -Q}],
           "V2 unknown type": [{"el": 0, "type": "udl", "q1": -Q}],
           "V3 unknown dir": [{"el": 0, "type": "dist", "dir": "global_y", "q1": -Q}],
           "V4 Px with global dir": [{"el": 0, "type": "point", "dir": "global_Y", "Py": -P, "a": 1000.0}],
           "V5 a > L": [{"el": 0, "type": "point", "Py": -P, "a": 2 * L}],
           "V6 a >= b": [{"el": 0, "type": "dist", "q1": -Q, "a": 3000.0, "b": 2000.0}]}
    rows = [(k + " -> ModelError", raises(model(n, e, sup, member=m), fem2d.ModelError), 1.0) for k, m in bad.items()]
    noh = model(n, e, sup, member=[{"el": 0, "type": "temp", "dT_M": 10.0}])
    noh["sections"] = {"IPE300": {"A": A, "I": I}}
    zero = model([(0.0, 0.0), (0.0, 0.0)], [(0, 1, [])], sup)
    combo = model(n, e, sup)
    combo["combinations"] = {"CO": {"LCX": 1.0}}
    rows += [("V7 dT_M without h -> ModelError", raises(noh, fem2d.ModelError), 1.0),
             ("V8 zero length -> ModelError", raises(zero, fem2d.ModelError), 1.0),
             ("V9 unknown LC in combination", raises(combo, fem2d.ModelError), 1.0),
             ("V10 ReleaseError [u_i,u_j]", raises(model(n, [(0, 1, ["u_i", "u_j"])], sup), fem2d.ReleaseError), 1.0)]
    return rows + f2_f4_f9()


def f2_f4_f9() -> list[tuple[str, float, float]]:
    """F2 global point load on inclined member, F4 axially stiff portal, F9 long member with [phi_i, v_j]."""
    nb: list[tuple[float, float]] = [(0.0, 0.0), (4000.0, 3000.0)]
    eb: list[tuple[int, int, list[str]]] = [(0, 1, [])]
    c = case(model(nb, eb, [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}],
                   member=[{"el": 0, "type": "point", "dir": "global_Y", "P": -P, "a": 1500.0}]))
    stiff = model([(0, 0), (0, 4000), (8000, 4000), (8000, 0)], [(0, 1, []), (1, 2, []), (3, 2, [])],
                  [{"node": 0, "dofs": ["u", "v", "phi"]}, {"node": 3, "dofs": ["u", "v", "phi"]}],
                  nodal=[{"node": 1, "Fx": 2e4}])
    stiff["sections"] = {"IPE300": {"A": 1e10, "I": I, "h": H}}
    longm = model([(0.0, 0.0), (1e6, 0.0)], [(0, 1, ["phi_i", "v_j"])],
                  [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["u", "v", "phi"]}],
                  member=[{"el": 0, "type": "dist", "q1": -Q}])
    return [("F2 R_A global point load", c["nodes"][0]["R"][1], P * (4000.0 - 1500.0 * 0.8) / 4000.0),
            ("F4 stiff portal solves", 1.0 - raises(stiff, fem2d.MechanismError), 1.0),
            ("F9 long member [phi_i,v_j] solves", 1.0 - raises(longm, Exception), 1.0)]


def n5_checks() -> list[tuple[str, float, float]]:
    """Review N5: pure settlement on a determinate system (N-1) and invalid-number/ID inputs (N-2..N-6)."""
    n, e = chain(1)
    sup = [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}]
    ds = -50.0
    cs = case(model(n, e, [sup[0], {"node": 1, "dofs": ["v"], "prescribed": {"v": ds}}]))
    rows = [("B28 settlement determinate v_B", cs["nodes"][1]["u"][1], ds),
            ("B28 settlement determinate |R|+1", abs(cs["nodes"][1]["R"][1]) + 1.0, 1.0),
            ("B28 settlement determinate phi", cs["nodes"][0]["u"][2], ds / L)]
    nan = model(n, e, sup, member=[{"el": 0, "type": "dist", "q1": float("nan")}])
    strq = model(n, e, sup, member=[{"el": 0, "type": "dist", "q1": "-10"}])
    boolq = model(n, e, sup, member=[{"el": 0, "type": "dist", "q1": True}])
    dup = model(n, [(0, 1, []), (0, 1, [])], sup)
    dup["elements"][1]["id"] = 0
    coll = model(n, e, sup)
    coll["combinations"] = {"LC1": {"LC1": 2.0}}
    negh = model(n, e, sup)
    negh["sections"] = {"IPE300": {"A": A, "I": I, "h": -H}}
    cases_ = {"V11 NaN load": nan, "V12 string load": strq, "V13 bool load": boolq, "V14 duplicate element id": dup,
              "V15 combination name = load case": coll, "V16 negative h": negh}
    return rows + [(k + " -> ModelError", raises(v, fem2d.ModelError), 1.0) for k, v in cases_.items()]


def gate_teeth(rel_err: float) -> float:
    """N7-9: inject an equilibrium error of rel_err * P into a reaction; strict run must raise GateError."""
    orig = fem2d.solve_case

    def bad(mdl: Any, factors: dict[str, float]) -> dict[str, Any]:
        r = orig(mdl, factors)
        r["R"] = r["R"].copy()
        r["R"][1] += rel_err * P
        return r

    n, e = chain(1)
    fem2d.solve_case = bad  # type: ignore[assignment]
    try:
        fem2d.run(model(n, e, [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}], udl(1)))
        return 0.0
    except fem2d.GateError:
        return 1.0
    finally:
        fem2d.solve_case = orig  # type: ignore[assignment]


def n7_checks() -> list[tuple[str, float, float]]:
    """Review N7: key whitelists on all levels, alpha for temperature, support conflicts, run arguments, gate teeth."""
    n, e = chain(1)
    sup = [{"node": 0, "dofs": ["u", "v"]}, {"node": 1, "dofs": ["v"]}]
    typo_el = model(n, e, sup)
    typo_el["elements"][0]["releases"] = typo_el["elements"][0].pop("release")
    typo_top = model(n, e, sup)
    typo_top["combination"] = {"CO": {"LC1": 1.0}}
    no_alpha = model(n, e, sup, member=[{"el": 0, "type": "temp", "dT_N": 20.0}])
    no_alpha["materials"] = {"S": {"E": E}}
    two_sup = model(n, e, sup + [{"node": 1, "prescribed": {"v": -5.0}}])
    lord = model(n, [(0, 1, ["phi_j"])], [{"node": 0, "dofs": ["u", "v", "phi"]}], nodal=[{"node": 1, "M": 1e6}])
    bad = {"V17 element key typo 'releases'": (typo_el, fem2d.ModelError),
           "V18 model key typo 'combination'": (typo_top, fem2d.ModelError),
           "V19 temperature without alpha": (no_alpha, fem2d.ModelError),
           "V20 two support entries one node": (two_sup, fem2d.ModelError),
           "V21 moment on released node": (lord, fem2d.LoadOnReleasedDOF)}
    rows = [(k + " -> raises", raises(m, x), 1.0) for k, (m, x) in bad.items()]
    try:
        fem2d.run(model(n, e, sup), n_st=1)
        nst = 0.0
    except fem2d.ModelError:
        nst = 1.0
    return rows + [("V22 n_st=1 -> ModelError", nst, 1.0),
                   ("G1 gate catches 1e-6 equilibrium error", gate_teeth(1e-6), 1.0)]


SUITES: list[Callable[[], list[tuple[str, float, float]]]] = [
    b1, b2, b3_b4, b5_b6_b7, b8, b9_b10_b11, b13_b14_b15, b16_b17, b18_b19_b20, c_checks,
    b21_b24, b25_b27, v_checks, n5_checks, n7_checks]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    args = ap.parse_args()
    rows, fails = [], 0
    for suite in SUITES:
        for name, got, ref in suite():
            rel = abs(got - ref) / max(abs(ref), 1e-300)
            ok = rel <= TOL
            fails += not ok
            rows.append(dict(id=name, value=got, target=ref, rel_err=rel, verdict="PASS" if ok else "FAIL"))
            print(f"{'PASS' if ok else 'FAIL'}  {name:30s} {got: .6e}  ref {ref: .6e}  rel {rel:.1e}")
    print(f"SUMMARY: {len(rows) - fails}/{len(rows)} PASS (tol {TOL}); B12 cross-solver: see b12_crosscheck.py")
    if args.json:
        Path(args.json).write_text(json.dumps(dict(tol=TOL, rows=rows, fails=fails), indent=1), encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
