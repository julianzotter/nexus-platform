"""B12 cross-solver check: fem2d vs. PyNite (MIT) and calfem-python (MIT).

Optional run (needs `pip install PyNiteFEA calfem-python`). Both are used as
independent oracles only; nothing is vendored. Units N, mm.
Usage: python b12_crosscheck.py [--json out.json]
"""

from __future__ import annotations

import json
import sys
from typing import Any, Callable

import numpy as np

import fem2d

E, NU, A, I, J = 210000.0, 0.3, 5380.0, 8.356e7, 2.0e5
TOL = 1e-6
N_ST = 11


def base(
    nodes: list[tuple[str, float, float]],
    elems: list[tuple[str, str, str]],
    supports: list[dict[str, Any]],
    member: list[dict[str, Any]],
    nodal: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a fem2d model dict with one load case LC."""
    return {
        "nodes": [{"id": n, "x": x, "y": y} for n, x, y in nodes],
        "materials": {"S": {"E": E, "alpha": 1.2e-5}},
        "sections": {"P": {"A": A, "I": I, "h": 300.0}},
        "elements": [{"id": e, "i": i, "j": j, "mat": "S", "sec": "P", "release": []} for e, i, j in elems],
        "supports": supports,
        "load_cases": {"LC": {"member": member, "nodal": nodal or []}},
    }


def cases() -> dict[str, dict[str, Any]]:
    """Six cross-check models C1-C6."""
    c: dict[str, dict[str, Any]] = {}
    c["C1_two_span"] = base(
        [("A", 0, 0), ("B", 6000, 0), ("C", 14000, 0)],
        [("AB", "A", "B"), ("BC", "B", "C")],
        [{"node": "A", "dofs": ["u", "v"]}, {"node": "B", "dofs": ["v"]}, {"node": "C", "dofs": ["v"]}],
        [
            {"el": "AB", "type": "dist", "dir": "global_Y", "q1": -10.0},
            {"el": "BC", "type": "dist", "dir": "global_Y", "q1": -10.0},
            {"el": "BC", "type": "point", "Px": 0.0, "Py": -50000.0, "a": 2500.0},
        ],
    )
    portal: tuple[Any, ...] = (
        [("A", 0, 0), ("B", 0, 4000), ("C", 6000, 4000), ("D", 6000, 0)],
        [("AB", "A", "B"), ("BC", "B", "C"), ("DC", "D", "C")],
        [{"node": "A", "dofs": ["u", "v", "phi"]}, {"node": "D", "dofs": ["u", "v", "phi"]}],
        [{"el": "BC", "type": "dist", "dir": "global_Y", "q1": -15.0}],
        [{"node": "B", "Fx": 20000.0, "Fy": 0.0, "M": 0.0}],
    )
    c["C2_portal"] = base(*portal)
    c["C3_portal_hinge"] = base(*portal)
    c["C3_portal_hinge"]["elements"][1]["release"] = ["phi_j"]
    c.update(cases_more())
    return c


def cases_more() -> dict[str, dict[str, Any]]:
    """Cross-check models C4-C6 (inclined trapezoid, truss, spring + settlement)."""
    c: dict[str, dict[str, Any]] = {}
    c["C4_inclined_trapez"] = base(
        [("A", 0, 0), ("B", 5000, 3000)],
        [("AB", "A", "B")],
        [{"node": "A", "dofs": ["u", "v"]}, {"node": "B", "dofs": ["v"]}],
        [
            {
                "el": "AB",
                "type": "dist",
                "dir": "global_Y",
                "q1": -5.0,
                "q2": -12.0,
                "a": 1000.0,
                "b": 4500.0,
                "basis": "length",
            }
        ],
    )
    c["C5_truss"] = base(
        [("A", 0, 0), ("B", 4000, 0), ("C", 2000, 3000)],
        [("AB", "A", "B"), ("AC", "A", "C"), ("BC", "B", "C")],
        [{"node": "A", "dofs": ["u", "v"]}, {"node": "B", "dofs": ["v"]}],
        [],
        [{"node": "C", "Fx": 10000.0, "Fy": -30000.0, "M": 0.0}],
    )
    for e in c["C5_truss"]["elements"]:
        e["release"] = ["phi_i", "phi_j"]
    c["C6_spring_settlement"] = base(
        [("A", 0, 0), ("B", 5000, 0), ("C", 10000, 0)],
        [("AB", "A", "B"), ("BC", "B", "C")],
        [
            {"node": "A", "dofs": ["u", "v", "phi"]},
            {"node": "B", "dofs": [], "springs": {"v": 5000.0}},
            {"node": "C", "dofs": ["v"], "prescribed": {"v": -10.0}},
        ],
        [
            {"el": "AB", "type": "dist", "dir": "global_Y", "q1": -8.0},
            {"el": "BC", "type": "dist", "dir": "global_Y", "q1": -8.0},
        ],
    )
    return c


def pynite_model(m: dict[str, Any]) -> Any:
    """Translate a fem2d model into PyNite (2D frame in the XY plane)."""
    from Pynite import FEModel3D

    p = FEModel3D()
    p.add_material("S", E, E / (2 * (1 + NU)), NU, 0.0)
    p.add_section("P", A, I, I, J)
    for n in m["nodes"]:
        p.add_node(n["id"], n["x"], n["y"], 0.0)
    for e in m["elements"]:
        p.add_member(e["id"], e["i"], e["j"], "S", "P")
        r = e["release"]
        if r:
            p.def_releases(e["id"], Rzi="phi_i" in r, Rzj="phi_j" in r)
    sup = {s["node"]: s for s in m["supports"]}
    truss_nodes = all("phi_i" in e["release"] and "phi_j" in e["release"] for e in m["elements"])
    for n in m["nodes"]:
        d = sup.get(n["id"], {}).get("dofs", [])
        p.def_support(
            n["id"],
            "u" in d,
            "v" in d or "v" in sup.get(n["id"], {}).get("prescribed", {}),
            True,
            True,
            True,
            "phi" in d or truss_nodes,
        )
    for nid, s in sup.items():
        for dof, k in s.get("springs", {}).items():
            p.def_support_spring(nid, {"u": "DX", "v": "DY", "phi": "RZ"}[dof], k)
        for dof, val in s.get("prescribed", {}).items():
            p.def_node_disp(nid, {"u": "DX", "v": "DY", "phi": "RZ"}[dof], val)
    pynite_loads(p, m)
    p.analyze_linear(check_statics=False)
    return p


def pynite_loads(p: Any, m: dict[str, Any]) -> None:
    """Apply LC loads to the PyNite model."""
    lc = m["load_cases"]["LC"]
    for nl in lc["nodal"]:
        for k, d in (("Fx", "FX"), ("Fy", "FY"), ("M", "MZ")):
            if nl.get(k):
                p.add_node_load(nl["node"], d, nl[k])
    for ld in lc["member"]:
        if ld["type"] == "dist":
            q2 = ld.get("q2", ld["q1"])
            x1, x2 = ld.get("a"), ld.get("b")
            p.add_member_dist_load(ld["el"], "FY", ld["q1"], q2, x1, x2)
        elif ld["type"] == "point":
            p.add_member_pt_load(ld["el"], "FY", ld["Py"], ld["a"])


def pynite_results(p: Any, m: dict[str, Any], st: dict[str, list[float]]) -> dict[str, Any]:
    """Nodal u/R and member station N, V, M from PyNite ('Combo 1')."""
    out: dict[str, Any] = {"u": {}, "R": {}, "M": {}, "V": {}, "N": {}}
    for n in m["nodes"]:
        nd = p.nodes[n["id"]]
        out["u"][n["id"]] = [nd.DX["Combo 1"], nd.DY["Combo 1"], nd.RZ["Combo 1"]]
        out["R"][n["id"]] = [nd.RxnFX["Combo 1"], nd.RxnFY["Combo 1"], nd.RxnMZ["Combo 1"]]
    for e in m["elements"]:
        mem = p.members[e["id"]]
        out["M"][e["id"]] = [mem.moment("Mz", x) for x in st[e["id"]]]
        out["V"][e["id"]] = [mem.shear("Fy", x) for x in st[e["id"]]]
        out["N"][e["id"]] = [mem.axial(x) for x in st[e["id"]]]
    return out


def fem2d_results(m: dict[str, Any]) -> tuple[dict[str, Any], dict[str, list[float]], dict[str, float]]:
    """Nodal u/R, station N, V, M and station positions from fem2d."""
    r = fem2d.run(m, N_ST)["cases"]["LC"]
    out: dict[str, Any] = {
        "u": {k: v["u"] for k, v in r["nodes"].items()},
        "R": {k: v["R"] for k, v in r["nodes"].items()},
        "M": {},
        "V": {},
        "N": {},
    }
    st: dict[str, list[float]] = {}
    for e in r["elements"]:
        st[e["id"]] = [s["x"] for s in e["stations"]]
        for q in ("M", "V", "N"):
            out[q][e["id"]] = [s[q] for s in e["stations"]]
    return out, st, r["checks"]


def calfem_solve(
    nodes: dict[str, tuple[float, float]],
    elems: list[tuple[str, str, str, float]],
    bc: dict[tuple[str, int], float],
    springs: dict[tuple[str, int], float],
    loads: dict[tuple[str, int], float],
) -> dict[str, Any]:
    """Solve a 2D frame with calfem beam2e/beam2s. elems: (id, i, j, local q_y)."""
    import calfem.core as cfc

    ids = list(nodes)
    dof = {n: [3 * k + 1, 3 * k + 2, 3 * k + 3] for k, n in enumerate(ids)}
    nd = 3 * len(ids)
    K, f = np.zeros((nd, nd)), np.zeros((nd, 1))
    data = []
    for eid, i, j, qy in elems:
        ex, ey = [nodes[i][0], nodes[j][0]], [nodes[i][1], nodes[j][1]]
        ep, eq = [E, A, I], [0.0, qy]
        Ke, fe = cfc.beam2e(ex, ey, ep, eq)
        edof = np.array([dof[i] + dof[j]])
        cfc.assem(edof, K, Ke, f, fe)
        data.append((eid, ex, ey, ep, eq, edof))
    for (n, k), kv in springs.items():
        K[dof[n][k] - 1, dof[n][k] - 1] += kv
    for (n, k), P in loads.items():
        f[dof[n][k] - 1, 0] += P
    bcp = np.array([dof[n][k] for (n, k) in bc])
    a, r = cfc.solveq(K, f, bcp, np.array([bc[key] for key in bc]))
    out: dict[str, Any] = {
        "u": {n: [float(a[d - 1, 0]) for d in dof[n]] for n in ids},
        "R": {n: [float(r[d - 1, 0]) for d in dof[n]] for n in ids},
        "end_M": {},
    }
    for eid, ex, ey, ep, eq, edof in data:
        ed = cfc.extract_ed(edof, a)
        es = cfc.beam2s(ex, ey, ep, ed[0], eq, nep=2)
        es = es[0] if isinstance(es, tuple) else es
        out["end_M"][eid] = [float(es[0, 2]), float(es[-1, 2])]
    for (n, k), kv in springs.items():
        out["R"][n][k] -= kv * out["u"][n][k]
    return out


def calfem_cases() -> dict[str, dict[str, Any]]:
    """calfem equivalents of C1 (span 2 split at the point load), C2, C6."""
    c1 = dict(
        nodes={"A": (0, 0), "B": (6000, 0), "P": (8500, 0), "C": (14000, 0)},
        elems=[("AB", "A", "B", -10.0), ("BP", "B", "P", -10.0), ("PC", "P", "C", -10.0)],
        bc={("A", 0): 0.0, ("A", 1): 0.0, ("B", 1): 0.0, ("C", 1): 0.0},
        springs={},
        loads={("P", 1): -50000.0},
    )
    c2 = dict(
        nodes={"A": (0, 0), "B": (0, 4000), "C": (6000, 4000), "D": (6000, 0)},
        elems=[("AB", "A", "B", 0.0), ("BC", "B", "C", -15.0), ("DC", "D", "C", 0.0)],
        bc={(n, k): 0.0 for n in ("A", "D") for k in range(3)},
        springs={},
        loads={("B", 0): 20000.0},
    )
    c6 = dict(
        nodes={"A": (0, 0), "B": (5000, 0), "C": (10000, 0)},
        elems=[("AB", "A", "B", -8.0), ("BC", "B", "C", -8.0)],
        bc={("A", 0): 0.0, ("A", 1): 0.0, ("A", 2): 0.0, ("C", 1): -10.0},
        springs={("B", 1): 5000.0},
        loads={},
    )
    return {"C1_two_span": c1, "C2_portal": c2, "C6_spring_settlement": c6}


def rel(a: list[float], b: list[float], scale: float) -> float:
    """Max abs difference relative to a case-level scale (floor 1e-12)."""
    return float(np.max(np.abs(np.asarray(a) - np.asarray(b)))) / max(scale, 1e-12)


def scales(f: dict[str, Any], o: dict[str, Any], lchar: float) -> dict[str, float]:
    """Case-level magnitudes: F forces, M=max(|M|, F*L), t=max(|u|, |phi|*L), r=max(|phi|, |u|/L)."""

    def mx(vals: list[float]) -> float:
        return float(np.max(np.abs(vals))) if len(vals) else 0.0

    R = [v for d in (f["R"], o["R"]) for n in d for v in d[n]]
    U = [v for d in (f["u"], o["u"]) for n in d for v in d[n]]
    Ff = [v for q in ("N", "V") for e in f[q] for v in f[q][e]] if "N" in f else []
    F = max(mx(R[0::3] + R[1::3]), mx(Ff))
    Mm = max(mx(R[2::3]), mx([v for e in f.get("M", {}) for v in f["M"][e]]))
    t0, r0 = mx(U[0::3] + U[1::3]), mx(U[2::3])
    return {"F": F, "M": max(Mm, F * lchar), "t": max(t0, r0 * lchar), "r": max(r0, t0 / lchar)}


def cmp_nodal(f: dict[str, Any], o: dict[str, Any], key: str, nodes: list[str], sc: dict[str, float]) -> list[float]:
    """Per-component relative error of nodal vectors (u or R), scaled by case magnitudes."""
    keys = ("t", "t", "r") if key == "u" else ("F", "F", "M")
    return [rel([f[key][n][k] for n in nodes], [o[key][n][k] for n in nodes], sc[keys[k]]) for k in range(3)]


def cmp_field(f: dict[str, Any], o: dict[str, Any], q: str, sc: dict[str, float]) -> tuple[float, int]:
    """Station-wise comparison; one sign factor per quantity (0 = quantity negligible in this case)."""
    a = np.concatenate([np.asarray(f[q][e]) for e in f[q]])
    b = np.concatenate([np.asarray(o[q][e]) for e in f[q]])
    scale = sc["M"] if q == "M" else sc["F"]
    s = 1 if float(a @ b) >= 0 else -1
    s_rep = s if float(np.max(np.abs(a))) > 1e-6 * scale else 0
    return rel(a.tolist(), (s * b).tolist(), scale), s_rep


def lchar(m: dict[str, Any]) -> float:
    """Longest member length of a fem2d model."""
    xy = {n["id"]: (n["x"], n["y"]) for n in m["nodes"]}
    return max(float(np.hypot(xy[e["j"]][0] - xy[e["i"]][0], xy[e["j"]][1] - xy[e["i"]][1])) for e in m["elements"])


def run_pynite(models: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """B12a: fem2d vs. PyNite for all cases."""
    rows = []
    for name, m in models.items():
        f, st, checks = fem2d_results(m)
        o = pynite_results(pynite_model(m), m, st)
        nodes = [n["id"] for n in m["nodes"]]
        sup = [s["node"] for s in m["supports"]]
        sc = scales(f, o, lchar(m))
        row: dict[str, Any] = {
            "case": name,
            "oracle": "PyNite",
            "u": cmp_nodal(f, o, "u", nodes, sc),
            "R": cmp_nodal(f, o, "R", sup, sc),
        }
        for q in ("M", "V", "N"):
            row[q], row["sign_" + q] = cmp_field(f, o, q, sc)
        row["fem2d_checks_ok"] = checks["rel_force"] <= 1e-9 and checks["rel_moment"] <= 1e-9
        rows.append(row)
    return rows


def run_calfem(models: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """B12b: fem2d vs. calfem for C1, C2, C6 (nodal u, R, element end moments)."""
    rows = []
    for name, cm in calfem_cases().items():
        f, _, _ = fem2d_results(models[name])
        o = calfem_solve(**cm)
        nodes = [n["id"] for n in models[name]["nodes"]]
        sup = [s["node"] for s in models[name]["supports"]]
        sc = scales(f, o, lchar(models[name]))
        row: dict[str, Any] = {
            "case": name,
            "oracle": "calfem",
            "u": cmp_nodal(f, o, "u", nodes, sc),
            "R": cmp_nodal(f, o, "R", sup, sc),
        }
        fe = {e: [f["M"][e][0], f["M"][e][-1]] for e in f["M"] if e in o["end_M"]}
        a = np.concatenate([fe[e] for e in fe])
        b = np.concatenate([o["end_M"][e] for e in fe])
        s = 1 if float(a @ b) >= 0 else -1
        row["M_end"], row["sign_M"] = rel(a.tolist(), (s * b).tolist(), sc["M"]), s
        rows.append(row)
    return rows


def verdict(rows: list[dict[str, Any]]) -> tuple[int, int, dict[str, set[int]]]:
    """Count PASS/FAIL (all errors <= TOL) and collect sign factors per oracle/quantity."""
    ok = 0
    signs: dict[str, set[int]] = {}
    for r in rows:
        errs = list(r["u"]) + list(r["R"]) + [r[k] for k in ("M", "V", "N", "M_end") if k in r]
        r["verdict"] = "PASS" if max(errs) <= TOL else "FAIL"
        ok += r["verdict"] == "PASS"
        for k in [k for k in r if k.startswith("sign_") and r[k] != 0]:
            signs.setdefault(r["oracle"] + ":" + k, set()).add(r[k])
    return ok, len(rows) - ok, signs


def main() -> None:
    models = cases()
    rows = run_pynite(models) + run_calfem(models)
    ok, bad, signs = verdict(rows)
    for r in rows:
        e = max(list(r["u"]) + list(r["R"]) + [r[k] for k in ("M", "V", "N", "M_end") if k in r])
        print(f"{r['case']:<24} {r['oracle']:<7} max_rel={e:.2e} {r['verdict']}")
    consistent = all(len(v) == 1 for v in signs.values())
    print("sign mapping:", {k: sorted(v) for k, v in signs.items()}, "consistent" if consistent else "INCONSISTENT")
    print(
        f"SUMMARY B12: {ok}/{ok + bad} PASS (tol {TOL:g}); "
        f"sign mapping {'consistent' if consistent else 'INCONSISTENT'}"
    )
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        json.dump(
            {"rows": rows, "signs": {k: sorted(v) for k, v in signs.items()}, "tol": TOL},
            open(out, "w", encoding="utf-8"),
            indent=1,
            default=float,
        )
    sys.exit(0 if bad == 0 and consistent else 1)


if __name__ == "__main__":
    main()
