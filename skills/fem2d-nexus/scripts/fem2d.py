#!/usr/bin/env python3
"""fem2d - linear-elastic 2D Euler-Bernoulli frame solver (NEXUS FEM-EB-FRAME2D, Plan v1.3).

Units: N, mm internal. Conventions: X right, Y up, phi CCW+; local x i->j, local y = 90 deg CCW.
Internal forces: N tension +, M sagging + (tension at -y fibre), V = dM/dx (= classical Q, z down).
Usage: python fem2d.py model.json [-o result.json]
Status: prototype v0.5 (reviews N1, N5, N7 addressed); verified by benchmarks.py; not released.
"""
from __future__ import annotations

import argparse
import json
import math
from typing import Any

import numpy as np
from scipy.linalg import lapack

NDOF = 3
DOF = {"u": 0, "v": 1, "phi": 2}
EDOF = {"u_i": 0, "v_i": 1, "phi_i": 2, "u_j": 3, "v_j": 4, "phi_j": 5}
GP, GW = np.polynomial.legendre.leggauss(5)
RCOND_MIN = 1e-12
GATE_MIN = 1e-9
LOAD_KEYS = {"dist": {"el", "type", "dir", "basis", "q1", "q2", "p1", "p2", "a", "b"},
             "point": {"el", "type", "dir", "P", "Px", "Py", "a"},
             "moment": {"el", "type", "M", "a"},
             "temp": {"el", "type", "dT_N", "dT_M"}}
DIRS = ("local_y", "global_X", "global_Y")
SCALE_KEYS = ("q1", "q2", "p1", "p2", "P", "Px", "Py", "M", "dT_N", "dT_M")
SUPPORT_KEYS = {"node", "dofs", "springs", "prescribed", "angle_deg"}
LEVEL_KEYS = {"model": {"nodes", "materials", "sections", "elements", "supports", "load_cases", "combinations", "meta"},
              "node": {"id", "x", "y"}, "element": {"id", "i", "j", "mat", "sec", "release"},
              "material": {"E", "alpha"}, "section": {"A", "I", "h"}}


class MechanismError(RuntimeError):
    """System is kinematically unstable (singular K_ff)."""


class ReleaseError(ValueError):
    """Element releases make the element itself unstable."""


class LoadOnReleasedDOF(ValueError):
    """Nodal moment applied to an auto-locked (fully released) rotation."""


class ModelError(ValueError):
    """Invalid model input (unknown keys/values, references, ranges)."""


class GateError(RuntimeError):
    """A result check (equilibrium, field closure) exceeds its tolerance."""


def hermite(xi: float, L: float) -> np.ndarray:
    return np.array([1 - 3 * xi**2 + 2 * xi**3, L * (xi - 2 * xi**2 + xi**3),
                     3 * xi**2 - 2 * xi**3, L * (-xi**2 + xi**3)])


def hermite_d(xi: float, L: float) -> np.ndarray:
    return np.array([(-6 * xi + 6 * xi**2) / L, 1 - 4 * xi + 3 * xi**2,
                     (6 * xi - 6 * xi**2) / L, -2 * xi + 3 * xi**2])


def k_local(E: float, A: float, I: float, L: float) -> np.ndarray:
    k = np.zeros((6, 6))
    k[np.ix_([0, 3], [0, 3])] = E * A / L * np.array([[1, -1], [-1, 1]])
    b = E * I / L**3
    k[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = b * np.array(
        [[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
         [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    return k


def transform(c: float, s: float) -> np.ndarray:
    r = np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])
    t = np.zeros((6, 6))
    t[:3, :3] = r
    t[3:, 3:] = r
    return t


def gauss(a: float, b: float) -> list[tuple[float, float]]:
    """5-point Gauss nodes/weights on [a, b] (exact to degree 9)."""
    return [((a + b) / 2 + (b - a) / 2 * g, w * (b - a) / 2) for g, w in zip(GP, GW)]


def lin(v1: float, v2: float, a: float, b: float, x: float) -> float:
    return v1 + (v2 - v1) * (x - a) / (b - a) if b > a else v1


def to_local(ld: dict[str, Any], c: float, s: float, L: float) -> dict[str, Any]:
    """Normalise a member load to local components (L2/L3); global loads decomposed."""
    d = dict(ld)
    dirn = d.get("dir", "local_y")
    fac = 1.0
    if d.get("basis") == "projection":
        fac = abs(c) if dirn == "global_Y" else abs(s)
    if dirn not in ("global_X", "global_Y"):
        return d
    gx, gy = (1.0, 0.0) if dirn == "global_X" else (0.0, 1.0)
    for k1, kp, kq in (("q1", "p1", "q1"), ("q2", "p2", "q2"), ("P", "Px", "Py")):
        if k1 in ld:
            v = ld[k1] * (fac if k1 != "P" else 1.0)
            d[kp], d[kq] = (c * gx + s * gy) * v, (-s * gx + c * gy) * v
    d["dir"] = "local"
    return d


def f_equiv(L: float, ld: dict[str, Any], E: float, A: float, I: float, alpha: float | None,
            h: float | None) -> np.ndarray:
    """Consistent local nodal loads for one normalised member load."""
    f = np.zeros(6)
    t = ld["type"]
    if t == "dist":
        a, b = ld.get("a", 0.0), ld.get("b", L)
        for x, w in gauss(a, b):
            xi = x / L
            f[[0, 3]] += w * lin(ld.get("p1", 0.0), ld.get("p2", ld.get("p1", 0.0)), a, b, x) * np.array([1 - xi, xi])
            f[[1, 2, 4, 5]] += w * lin(ld.get("q1", 0.0), ld.get("q2", ld.get("q1", 0.0)), a, b, x) * hermite(xi, L)
    elif t == "point":
        xi = ld["a"] / L
        f[[0, 3]] = ld.get("Px", 0.0) * np.array([1 - xi, xi])
        f[[1, 2, 4, 5]] = ld.get("Py", 0.0) * hermite(xi, L)
    elif t == "moment":
        f[[1, 2, 4, 5]] = ld["M"] * hermite_d(ld["a"] / L, L)
    elif t == "temp":
        al = alpha or 0.0
        n0 = E * A * al * ld.get("dT_N", 0.0)
        m0 = E * I * al * ld["dT_M"] / h if ld.get("dT_M") and h else 0.0
        f = np.array([-n0, 0.0, m0, n0, 0.0, -m0])
    return f


def condense(k: np.ndarray, f: np.ndarray, rel: list[int]) -> tuple[np.ndarray, np.ndarray, Any]:
    """Static condensation K2-K5: k* and f* incl. load vector; returns recovery data."""
    a = [i for i in range(6) if i not in rel]
    kbb = k[np.ix_(rel, rel)]
    dg = np.sqrt(np.abs(np.diag(kbb)))
    if np.any(dg == 0) or np.linalg.cond(kbb / np.outer(dg, dg)) > 1 / RCOND_MIN:
        raise ReleaseError(f"releases {rel} make element unstable")
    kinv = np.linalg.inv(kbb)
    ks, fs = np.zeros((6, 6)), np.zeros(6)
    ks[np.ix_(a, a)] = k[np.ix_(a, a)] - k[np.ix_(a, rel)] @ kinv @ k[np.ix_(rel, a)]
    fs[a] = f[a] - k[np.ix_(a, rel)] @ kinv @ f[rel]
    return ks, fs, (a, rel, kinv)


def _need(cond: bool, msg: str) -> None:
    if not cond:
        raise ModelError(msg)


def _num(x: Any, where: str, positive: bool = False) -> None:
    """N-2/N-5: finite real number (no bool/str/None/NaN/inf); optionally > 0."""
    ok = isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
    kind = "positive finite number" if positive else "finite number"
    _need(ok and (not positive or x > 0), f"{where}: expected {kind}, got {x!r}")


def check_numbers(d: dict[str, Any]) -> None:
    """N-2/N-5/N-6: all numeric inputs finite, properties positive, required keys present."""
    for n in d["nodes"]:
        _need({"id", "x", "y"} <= set(n), f"node {n.get('id')!r}: needs id, x, y")
        _num(n["x"], f"node {n['id']!r} x")
        _num(n["y"], f"node {n['id']!r} y")
    for k, m in d["materials"].items():
        _num(m.get("E"), f"material {k!r} E", positive=True)
        if "alpha" in m:
            _num(m["alpha"], f"material {k!r} alpha")
    for k, s in d["sections"].items():
        for q in ("A", "I") + (("h",) if "h" in s else ()):
            _num(s.get(q), f"section {k!r} {q}", positive=True)
    for s in d.get("supports", []):
        for q, v in s.get("springs", {}).items():
            _num(v, f"support {s.get('node')!r} spring {q}", positive=True)
        for q, v in s.get("prescribed", {}).items():
            _num(v, f"support {s.get('node')!r} prescribed {q}")
        if "angle_deg" in s:
            _num(s["angle_deg"], f"support {s.get('node')!r} angle_deg")
    for lc, c in d["load_cases"].items():
        for nl in c.get("nodal", []):
            for q in ("Fx", "Fy", "M"):
                if q in nl:
                    _num(nl[q], f"load case {lc!r} nodal {q}")
        for k, ml in enumerate(c.get("member", [])):
            for q in SCALE_KEYS + ("a", "b"):
                if q in ml:
                    _num(ml[q], f"load case {lc!r} member load #{k} {q}")


def check_structure(d: Any) -> None:
    """N7-1/N7-4: container types and key whitelists on every level (typos never pass silently)."""
    _need(isinstance(d, dict), "model must be a dict")
    _need(not set(d) - LEVEL_KEYS["model"], f"model: unknown keys {sorted(set(d) - LEVEL_KEYS['model'])}")
    for key, typ in (("nodes", list), ("elements", list), ("supports", list), ("materials", dict), ("sections", dict),
                     ("load_cases", dict), ("combinations", dict)):
        _need(isinstance(d.get(key, typ()), typ), f"model: {key!r} must be a {typ.__name__}")
    groups = (("node", d.get("nodes", [])), ("element", d.get("elements", [])), ("support", d.get("supports", [])),
              ("material", list(d.get("materials", {}).values())), ("section", list(d.get("sections", {}).values())),
              ("load case", list(d.get("load_cases", {}).values())))
    for name, items in groups:
        for it in items:
            _need(isinstance(it, dict), f"{name} entries must be dicts, got {it!r}")
            allowed = LEVEL_KEYS.get(name)
            _need(allowed is None or not set(it) - allowed, f"{name} {it.get('id', '')!r}: unknown keys "
                  f"{sorted(set(it) - (allowed or set()))}")
    for e in d.get("elements", []):
        rel = e.get("release", [])
        _need(isinstance(rel, list) and len(rel) == len(set(rel)),
              f"element {e.get('id')!r}: release must be a list without repeats")
    for s in d.get("supports", []):
        ok = isinstance(s.get("dofs", []), list)
        ok = ok and all(isinstance(s.get(k, {}), dict) for k in ("springs", "prescribed"))
        _need(ok, f"support {s.get('node')!r}: dofs must be a list, springs/prescribed dicts")
    nodes_sup = [s.get("node") for s in d.get("supports", [])]
    dup = sorted({str(n) for n in nodes_sup if nodes_sup.count(n) > 1})
    _need(not dup, f"several support entries for nodes {dup} (merge them into one)")


def check_model(d: dict[str, Any]) -> None:
    """F1/F6: names, references, positive properties; raises ModelError with IDs."""
    check_structure(d)
    for key in ("nodes", "materials", "sections", "elements", "load_cases"):
        _need(key in d and len(d[key]) > 0, f"model needs non-empty {key!r}")
    _need(isinstance(d["load_cases"], dict) and isinstance(d.get("combinations", {}), dict),
          "load_cases/combinations must be dicts")
    ids = [n.get("id") for n in d["nodes"]]
    _need(len(ids) == len(set(ids)), "duplicate node ids")
    eids_l = [e.get("id") for e in d["elements"]]
    dup = sorted({str(x) for x in eids_l if eids_l.count(x) > 1})
    _need(not dup, f"duplicate element ids {dup}")
    check_numbers(d)
    for e in d["elements"]:
        w = f"element {e.get('id')!r}"
        _need(e.get("i") in ids and e.get("j") in ids, f"{w}: unknown node")
        _need(e.get("mat") in d["materials"] and e.get("sec") in d["sections"], f"{w}: unknown material/section")
        _need(not set(e.get("release", [])) - set(EDOF), f"{w}: unknown releases (allowed {sorted(EDOF)})")
    for s in d.get("supports", []):
        w = f"support at {s.get('node')!r}"
        _need(s.get("node") in ids, f"{w}: unknown node")
        _need(not set(s) - SUPPORT_KEYS, f"{w}: unknown keys {sorted(set(s) - SUPPORT_KEYS)}")
        dofs = set(s.get("dofs", [])) | set(s.get("springs", {})) | set(s.get("prescribed", {}))
        _need(dofs <= set(DOF), f"{w}: unknown dofs {sorted(dofs - set(DOF))}")
    eids = {e["id"] for e in d["elements"]}
    for lc, c in d["load_cases"].items():
        extra = sorted(set(c) - {"nodal", "member"})
        _need(not extra, f"load case {lc!r}: unknown keys {extra}")
        for nl in c.get("nodal", []):
            ok = nl.get("node") in ids and not set(nl) - {"node", "Fx", "Fy", "M"}
            _need(ok, f"load case {lc!r}: bad nodal load {nl}")
        for ml in c.get("member", []):
            _need(ml.get("el") in eids, f"load case {lc!r}: unknown element {ml.get('el')!r}")
    for co, f in d.get("combinations", {}).items():
        _need(co not in d["load_cases"], f"combination {co!r}: name collides with a load case")
        _need(isinstance(f, dict), f"combination {co!r}: factors must be a dict")
        unknown = sorted(set(f) - set(d["load_cases"]))
        _need(not unknown, f"combination {co!r}: unknown load cases {unknown}")
        for lc, v in f.items():
            _num(v, f"combination {co!r} factor {lc!r}")


def check_member_load(ld: dict[str, Any], e: dict[str, Any], where: str) -> None:
    """F1/F2/F3: schema, direction and range of one member load (raises ModelError)."""
    typ = str(ld.get("type"))
    _need(typ in LOAD_KEYS, f"{where}: unknown load type {typ!r} (allowed {sorted(LOAD_KEYS)})")
    _need(not set(ld) - LOAD_KEYS[typ], f"{where}: unknown keys {sorted(set(ld) - LOAD_KEYS[typ])} for type {typ!r}")
    dirn, L, keys = ld.get("dir", "local_y"), e["L"], set(ld)
    _need(dirn in DIRS, f"{where}: unknown dir {dirn!r} (allowed {DIRS})")
    glob, lim = dirn != "local_y", e["L"] * (1 + 1e-12)
    if typ == "dist":
        _need(not (glob and keys & {"p1", "p2"}), f"{where}: p1/p2 only with dir=local_y (global loads use q1/q2)")
        _need("q1" in keys or "p1" in keys, f"{where}: dist load needs q1 (or p1)")
        _need(("q2" not in keys or "q1" in keys) and ("p2" not in keys or "p1" in keys), f"{where}: q2/p2 need q1/p1")
        _need(ld.get("basis", "length") in ("length", "projection"), f"{where}: basis must be 'length' or 'projection'")
        _need(glob or ld.get("basis", "length") == "length", f"{where}: basis='projection' needs a global dir")
        a, b = ld.get("a", 0.0), ld.get("b", L)
        _need(0.0 <= a < b <= lim, f"{where}: need 0 <= a < b <= L={L:g} (a={a:g}, b={b:g})")
    elif typ == "point":
        _need(not glob or ("P" in keys and not keys & {"Px", "Py"}), f"{where}: global point load needs P (not Px/Py)")
        _need(glob or ("P" not in keys and bool(keys & {"Px", "Py"})),
              f"{where}: local point load needs Px/Py (P only with global dir)")
        _need("a" in keys and 0.0 <= ld["a"] <= lim, f"{where}: need 0 <= a <= L={L:g}")
    elif typ == "moment":
        _need("M" in keys and "a" in keys and 0.0 <= ld["a"] <= lim, f"{where}: moment needs M and 0 <= a <= L={L:g}")
    else:
        _need(bool(keys & {"dT_N", "dT_M"}), f"{where}: temp load needs dT_N and/or dT_M")
        _need(not ld.get("dT_M") or e["h"] is not None, f"{where}: dT_M needs section height h")
        _need(e["alpha"] is not None, f"{where}: temperature load needs material alpha")


class Model:
    """Parsed model with geometry, supports, releases and load cases."""

    def __init__(self, data: dict[str, Any]) -> None:
        check_model(data)
        self.d = data
        self.nid = {n["id"]: k for k, n in enumerate(data["nodes"])}
        self.X = np.array([[n["x"], n["y"]] for n in data["nodes"]], float)
        self.N = NDOF * len(self.X)
        self.els = [self._element(e) for e in data["elements"]]
        eix = {e["id"]: e for e in self.els}
        for lc, c in data["load_cases"].items():
            for k, ml in enumerate(c.get("member", [])):
                check_member_load(ml, eix[ml["el"]], f"load case {lc!r} member load #{k} on {ml['el']!r}")
        self.fixed, self.pres, self.spr, self.skew = self._supports()
        self.auto = self._auto_lock()
        self.labels = [f"{n['id']}.{q}" for n in data["nodes"] for q in DOF]

    def _element(self, e: dict[str, Any]) -> dict[str, Any]:
        i, j = self.nid[e["i"]], self.nid[e["j"]]
        dx, dy = self.X[j] - self.X[i]
        L = math.hypot(dx, dy)
        _need(L > 0, f"element {e['id']!r}: zero length")
        mat, sec = self.d["materials"][e["mat"]], self.d["sections"][e["sec"]]
        idx = [NDOF * i + q for q in range(3)] + [NDOF * j + q for q in range(3)]
        return dict(id=e["id"], i=i, j=j, L=L, c=dx / L, s=dy / L, E=mat["E"], alpha=mat.get("alpha"),
                    A=sec["A"], I=sec["I"], h=sec.get("h"), idx=idx,
                    rel=sorted(EDOF[r] for r in e.get("release", [])))

    def _supports(self) -> tuple[list[int], dict[int, float], dict[int, float], dict[int, float]]:
        fixed, pres, spr, skew = [], {}, {}, {}
        for sp in self.d.get("supports", []):
            n = self.nid[sp["node"]]
            fixed += [NDOF * n + DOF[q] for q in sp.get("dofs", [])]
            pres.update({NDOF * n + DOF[q]: v for q, v in sp.get("prescribed", {}).items()})
            spr.update({NDOF * n + DOF[q]: v for q, v in sp.get("springs", {}).items()})
            if "angle_deg" in sp:
                skew[n] = math.radians(sp["angle_deg"])
        return sorted(set(fixed) | set(pres)), pres, spr, skew

    def _auto_lock(self) -> list[int]:
        """K5: rotation DOF without stiffness by structure (all ends phi-released, no support/spring)."""
        out = []
        for n in range(len(self.X)):
            dof = NDOF * n + 2
            ends = [(e, 2 if e["i"] == n else 5) for e in self.els if n in (e["i"], e["j"])]
            if ends and all(k in e["rel"] for e, k in ends) and dof not in self.fixed and dof not in self.spr:
                out.append(dof)
        return out


def case_loads(model: Model, factors: dict[str, float]) -> tuple[np.ndarray, list[list[dict[str, Any]]]]:
    """Global nodal load vector + normalised local member loads for a (combined) case."""
    F = np.zeros(model.N)
    mloads: list[list[dict[str, Any]]] = [[] for _ in model.els]
    eid = {e["id"]: k for k, e in enumerate(model.els)}
    for lc, fac in factors.items():
        case = model.d["load_cases"][lc]
        for nl in case.get("nodal", []):
            n = model.nid[nl["node"]]
            F[NDOF * n:NDOF * n + 3] += fac * np.array([nl.get("Fx", 0.0), nl.get("Fy", 0.0), nl.get("M", 0.0)])
        for ml in case.get("member", []):
            k = eid[ml["el"]]
            e = model.els[k]
            ld = to_local(ml, e["c"], e["s"], e["L"])
            ld = {key: (val * fac if key in SCALE_KEYS else val) for key, val in ld.items()}
            ld.setdefault("a", 0.0)
            if ld["type"] == "dist":
                ld.setdefault("b", e["L"])
            mloads[k].append(ld)
    for dof in model.auto:
        if abs(F[dof]) > 0:
            raise LoadOnReleasedDOF(f"nodal moment on auto-locked rotation DOF {dof}")
    return F, mloads


def element_data(e: dict[str, Any],
                 loads: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, Any]:
    t = transform(e["c"], e["s"])
    k = k_local(e["E"], e["A"], e["I"], e["L"])
    f = sum((f_equiv(e["L"], ld, e["E"], e["A"], e["I"], e["alpha"], e["h"]) for ld in loads), np.zeros(6))
    ks, fs, cd = condense(k, f, e["rel"]) if e["rel"] else (k, f, None)
    return t, k, f, ks, fs, cd


def assemble(model: Model, mloads: list[list[dict[str, Any]]], F: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    K, Fg = np.zeros((model.N, model.N)), F.copy()
    for e, loads in zip(model.els, mloads):
        t, _, _, ks, fs, _ = element_data(e, loads)
        K[np.ix_(e["idx"], e["idx"])] += t.T @ ks @ t
        Fg[e["idx"]] += t.T @ fs
    return K, Fg


def support_q(model: Model) -> np.ndarray:
    """Q maps support-system DOFs to global DOFs (S3 inclined supports): u = Q u~."""
    Q = np.eye(model.N)
    for n, b in model.skew.items():
        Q[NDOF * n:NDOF * n + 2, NDOF * n:NDOF * n + 2] = [[math.cos(b), -math.sin(b)], [math.sin(b), math.cos(b)]]
    return Q


def factor_spd(K: np.ndarray, labels: list[str]) -> tuple[np.ndarray, np.ndarray, float]:
    """Mechanism guard (Plan v1.3 §3): K_ii<=0 check, diagonal scaling, dpotrf + dpocon."""
    d = np.diag(K).copy()
    if np.any(d <= 0):
        raise MechanismError(f"no stiffness at free DOFs {[labels[i] for i in np.where(d <= 0)[0]]}")
    s = 1.0 / np.sqrt(d)
    Ks = K * s[:, None] * s[None, :]
    anorm = np.linalg.norm(Ks, 1)
    c, info = lapack.dpotrf(Ks, lower=0, clean=1)
    if info != 0:
        raise MechanismError(f"dpotrf info={info}: not positive definite near DOF {labels[min(info, len(labels)) - 1]}")
    rc, _ = lapack.dpocon(c, anorm)
    if rc < RCOND_MIN:
        raise MechanismError(f"rcond={rc:.2e} < {RCOND_MIN}")
    return c, s, rc


def _need_finite(a: np.ndarray, what: str) -> None:
    """N-2: NaN/inf must never leave the solver silently."""
    if not np.all(np.isfinite(a)):
        raise MechanismError(f"non-finite {what} (check input values)")


def solve_case(model: Model, factors: dict[str, float]) -> dict[str, Any]:
    F, mloads = case_loads(model, factors)
    K, Fg = assemble(model, mloads, F)
    Q = support_q(model)
    Ks = Q.T @ K @ Q
    for dof, kv in model.spr.items():
        Ks[dof, dof] += kv
    Ft = Q.T @ Fg
    cfix = sorted(set(model.fixed) | set(model.auto))
    free = [i for i in range(model.N) if i not in cfix]
    ut = np.zeros(model.N)
    for dof, v in model.pres.items():
        ut[dof] = v
    rhs = Ft[free] - Ks[np.ix_(free, cfix)] @ ut[cfix]
    rc, res = 1.0, 0.0
    if free:                                  # fully constrained systems have no unknowns
        c, s, rc = factor_spd(Ks[np.ix_(free, free)], [model.labels[i] for i in free])
        y = lapack.dpotrs(c, s * rhs, lower=0)[0]
        ut[free] = s * y
        kss = Ks[np.ix_(free, free)] * s[:, None] * s[None, :]   # F4: residual in the scaled system
        den = max(np.linalg.norm(kss, 1) * np.linalg.norm(y), np.linalg.norm(s * rhs), 1e-300)
        res = np.linalg.norm(kss @ y - s * rhs) / den
        if res > 1e-8:
            raise MechanismError(f"residual {res:.1e} > 1e-8")
    Rt = np.zeros(model.N)
    Rt[cfix] = (Ks @ ut - Ft)[cfix]
    for dof, kv in model.spr.items():
        Rt[dof] -= kv * ut[dof]          # spring force on structure reported as reaction (S2)
    u = Q @ ut
    _need_finite(u, "displacements")
    tr = [i for i in range(model.N) if i % NDOF < 2]
    # N-1: force floor for rigid-body settlement (loads and reactions ~0)
    upres = max((abs(v) for k, v in model.pres.items() if k % NDOF < 2), default=0.0)   # N7-7: prescribed only
    fku = 1e-4 * float(np.max(np.abs(np.diag(Ks)[tr]))) * upres if tr else 0.0
    return dict(u=u, R=Q @ Rt, F=Fg, rcond=rc, residual=res, mloads=mloads, fku=fku)


def equilibrium(model: Model, r: dict[str, Any]) -> dict[str, float]:
    """Global check sum(F + R) = 0 for forces and moment about origin; F5: normalised with |F| + |R|."""
    tot = r["F"] + r["R"]
    fx, fy, m = tot[0::3], tot[1::3], tot[2::3]
    mz = float(np.sum(m) + np.sum(model.X[:, 0] * fy - model.X[:, 1] * fx))
    ab = np.abs(r["F"]) + np.abs(r["R"])
    lchar = max(e["L"] for e in model.els)
    fsum = max(float(np.sum(ab[0::3]) + np.sum(ab[1::3])), float(np.sum(ab[2::3])) / lchar, r["fku"])
    msum = fsum * lchar + float(np.sum(ab[2::3]))
    if fsum + msum == 0.0:
        return dict(rel_force=0.0, rel_moment=0.0)
    return dict(rel_force=float(math.hypot(np.sum(fx), np.sum(fy)) / max(fsum, 1e-300)), rel_moment=abs(mz) / msum)


def end_forces(e: dict[str, Any], u: np.ndarray, loads: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray]:
    """s_e = k_l d - f_l with recovery of released DOFs (K2-K5); returns (s_e, local end displacements)."""
    t, k, f, _, _, cd = element_data(e, loads)
    dl = t @ u[e["idx"]]
    if cd is not None:
        a, b, kinv = cd
        dl[b] = kinv @ (f[b] - k[np.ix_(b, a)] @ dl[a])
    return k @ dl - f, dl


def _breaks(loads: list[dict[str, Any]], x: float) -> list[float]:
    pts = {0.0, x}
    for ld in loads:
        for key in ("a", "b"):
            if key in ld and 0.0 < ld[key] < x:
                pts.add(ld[key])
    return sorted(pts)


def section_forces(s: np.ndarray, loads: list[dict[str, Any]], x: float) -> tuple[float, float, float]:
    """T12: N, V, M at x from end forces + equilibrium of the part [0, x] (exact)."""
    N, V, M = -s[0], s[1], -s[2] + s[1] * x
    for ld in loads:
        a = ld.get("a", 0.0)
        if ld["type"] == "dist":
            b = ld["b"]
            if x > a:
                for xs, w in gauss(a, min(x, b)):
                    p = lin(ld.get("p1", 0.0), ld.get("p2", ld.get("p1", 0.0)), a, b, xs)
                    q = lin(ld.get("q1", 0.0), ld.get("q2", ld.get("q1", 0.0)), a, b, xs)
                    N, V, M = N - w * p, V + w * q, M + w * q * (x - xs)
        elif ld["type"] == "point" and x > a:
            N, V, M = N - ld.get("Px", 0.0), V + ld.get("Py", 0.0), M + ld.get("Py", 0.0) * (x - a)
        elif ld["type"] == "moment" and x > a:
            M -= ld["M"]
    return N, V, M


def displacements(e: dict[str, Any], s: np.ndarray, dl: np.ndarray, loads: list[dict[str, Any]],
                  x: float) -> tuple[float, float, float]:
    """T13 exact: u=u_i+int(N/EA+a*dT_N), v=v_i+phi_i*x+int((x-s)(M/EI-k0)), phi=phi_i+int(M/EI-k0)."""
    k0 = sum(e["alpha"] * ld["dT_M"] / e["h"] for ld in loads if ld["type"] == "temp" and ld.get("dT_M"))
    eT = sum(e["alpha"] * ld.get("dT_N", 0.0) for ld in loads if ld["type"] == "temp")
    u, v, ph = dl[0], dl[1] + dl[2] * x, dl[2]
    pts = _breaks(loads, x)
    for lo, hi in zip(pts[:-1], pts[1:]):
        for xs, w in gauss(lo, hi):
            N, _, M = section_forces(s, loads, xs)
            u += w * (N / (e["E"] * e["A"]) + eT)
            v += w * (x - xs) * (M / (e["E"] * e["I"]) - k0)
            ph += w * (M / (e["E"] * e["I"]) - k0)
    return u, v, ph


def postprocess(model: Model, r: dict[str, Any], n_st: int = 11) -> tuple[list[dict[str, Any]], float]:
    out, closure = [], 0.0
    for e, loads in zip(model.els, r["mloads"]):
        s, dl = end_forces(e, r["u"], loads)
        st = []
        for x in np.linspace(0.0, e["L"], n_st):
            N, V, M = section_forces(s, loads, float(x))
            ux, vx, phx = displacements(e, s, dl, loads, float(x))
            st.append(dict(x=float(x), N=N, V=V, M=M, u=ux, v=vx))
        scale = max(1.0, float(np.max(np.abs(dl[[1, 4]]))))
        ph_scale = max(1.0 / e["L"], float(np.max(np.abs(dl[[2, 5]]))))
        closure = max(closure, abs(st[-1]["v"] - dl[4]) / scale, abs(st[-1]["u"] - dl[3]) / max(1.0, abs(dl[3])),
                      abs(phx - dl[5]) / ph_scale)
        out.append(dict(id=e["id"], end_forces=s.tolist(), end_disp_local=dl.tolist(), stations=st))
    return out, closure


def gates(name: str, checks: dict[str, float]) -> None:
    """F5: enforce equilibrium and field-closure gates; tol = max(1e-9, 10 eps cond_scaled)."""
    tol = max(GATE_MIN, 10 * np.finfo(float).eps / max(checks["rcond_scaled"], 1e-300))
    bad = {k: v for k, v in checks.items() if k in ("rel_force", "rel_moment", "field_closure") and not v <= tol}
    if bad:
        raise GateError(f"case {name!r}: checks above tol {tol:.1e}: {bad}")


def run(data: dict[str, Any], n_st: int = 11, strict: bool = True) -> dict[str, Any]:
    _need(isinstance(n_st, int) and not isinstance(n_st, bool) and n_st >= 2, f"n_st must be an int >= 2, got {n_st!r}")
    _need(isinstance(strict, bool), f"strict must be bool, got {strict!r}")
    model = Model(data)
    cases = {lc: {lc: 1.0} for lc in data["load_cases"]}
    cases.update(data.get("combinations", {}))
    res: dict[str, Any] = dict(units="N, mm", auto_locked_dofs=model.auto, cases={})
    for name, fac in cases.items():
        r = solve_case(model, fac)
        els, closure = postprocess(model, r, n_st)
        nodes = {nd["id"]: dict(u=r["u"][NDOF * k:NDOF * k + 3].tolist(), R=r["R"][NDOF * k:NDOF * k + 3].tolist())
                 for k, nd in enumerate(data["nodes"])}
        checks = dict(rcond_scaled=r["rcond"], residual=r["residual"], field_closure=closure, **equilibrium(model, r))
        if strict:
            gates(name, checks)
        res["cases"][name] = dict(nodes=nodes, elements=els, checks=checks)
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("model")
    ap.add_argument("-o", "--out")
    ap.add_argument("--stations", type=int, default=11)
    ap.add_argument("--no-strict", action="store_true", help="report gate violations instead of raising GateError")
    args = ap.parse_args()
    with open(args.model, encoding="utf-8") as fh:
        result = run(json.load(fh), args.stations, strict=not args.no_strict)
    txt = json.dumps(result, indent=1)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(txt)
    else:
        print(txt)


if __name__ == "__main__":
    main()
