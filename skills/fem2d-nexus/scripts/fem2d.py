#!/usr/bin/env python3
"""fem2d - linear-elastic 2D Euler-Bernoulli frame solver (NEXUS FEM-EB-FRAME2D, Plan v1.3).

Units: N, mm internal. Conventions: X right, Y up, phi CCW+; local x i->j, local y = 90 deg CCW.
Internal forces: N tension +, M sagging + (tension at -y fibre), V = dM/dx (= classical Q, z down).
Usage: python fem2d.py model.json [-o result.json]
Status: prototype, verified by benchmarks.py (B1-B20, C1-C3); not a released product.
"""
from __future__ import annotations

import argparse
import json
import math
from typing import Any

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigsh, splu

NDOF = 3
DOF = {"u": 0, "v": 1, "phi": 2}
EDOF = {"u_i": 0, "v_i": 1, "phi_i": 2, "u_j": 3, "v_j": 4, "phi_j": 5}
GP, GW = np.polynomial.legendre.leggauss(5)
RCOND_MIN = 1e-12


class MechanismError(RuntimeError):
    """System is kinematically unstable (singular K_ff)."""


class ReleaseError(ValueError):
    """Element releases make the element itself unstable."""


class LoadOnReleasedDOF(ValueError):
    """Nodal moment applied to an auto-locked (fully released) rotation."""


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
    gx, gy = {"global_X": (1.0, 0.0), "global_Y": (0.0, 1.0)}.get(dirn, (None, None))
    if gx is None:
        return d
    for k1, kp, kq in (("q1", "p1", "q1"), ("q2", "p2", "q2"), ("P", "Px", "Py")):
        if k1 in ld:
            v = ld[k1] * (fac if k1 != "P" else 1.0)
            d[kp], d[kq] = (c * gx + s * gy) * v, (-s * gx + c * gy) * v
    d["dir"] = "local"
    return d


def f_equiv(L: float, ld: dict[str, Any], E: float, A: float, I: float, alpha: float, h: float) -> np.ndarray:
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
        n0, m0 = E * A * alpha * ld.get("dT_N", 0.0), E * I * alpha * ld.get("dT_M", 0.0) / h
        f = np.array([-n0, 0.0, m0, n0, 0.0, -m0])
    return f


def condense(k: np.ndarray, f: np.ndarray, rel: list[int]) -> tuple[np.ndarray, np.ndarray, Any]:
    """Static condensation K2-K5: k* and f* incl. load vector; returns recovery data."""
    a = [i for i in range(6) if i not in rel]
    kbb = k[np.ix_(rel, rel)]
    if np.linalg.cond(kbb) > 1 / RCOND_MIN:
        raise ReleaseError(f"releases {rel} make element unstable")
    kinv = np.linalg.inv(kbb)
    ks, fs = np.zeros((6, 6)), np.zeros(6)
    ks[np.ix_(a, a)] = k[np.ix_(a, a)] - k[np.ix_(a, rel)] @ kinv @ k[np.ix_(rel, a)]
    fs[a] = f[a] - k[np.ix_(a, rel)] @ kinv @ f[rel]
    return ks, fs, (a, rel, kinv)


class Model:
    """Parsed model with geometry, supports, releases and load cases."""

    def __init__(self, data: dict[str, Any]) -> None:
        self.d = data
        self.nid = {n["id"]: k for k, n in enumerate(data["nodes"])}
        self.X = np.array([[n["x"], n["y"]] for n in data["nodes"]], float)
        self.N = NDOF * len(self.X)
        self.els = [self._element(e) for e in data["elements"]]
        self.fixed, self.pres, self.spr, self.skew = self._supports()
        self.auto = self._auto_lock()

    def _element(self, e: dict[str, Any]) -> dict[str, Any]:
        i, j = self.nid[e["i"]], self.nid[e["j"]]
        dx, dy = self.X[j] - self.X[i]
        L = math.hypot(dx, dy)
        mat, sec = self.d["materials"][e["mat"]], self.d["sections"][e["sec"]]
        if not all(math.isfinite(v) and v > 0 for v in (L, mat["E"], sec["A"], sec["I"])):
            raise ValueError("L, E, A and I must be finite and positive")
        idx = [NDOF * i + q for q in range(3)] + [NDOF * j + q for q in range(3)]
        return dict(id=e["id"], i=i, j=j, L=L, c=dx / L, s=dy / L, E=mat["E"], alpha=mat.get("alpha", 0.0),
                    A=sec["A"], I=sec["I"], h=sec.get("h", 1.0), idx=idx,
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
            ld = {key: (val * fac if isinstance(val, (int, float)) and key not in ("a", "b") else val)
                  for key, val in ld.items()}
            ld.setdefault("a", 0.0)
            if ld["type"] == "dist":
                ld.setdefault("b", e["L"])
            mloads[k].append(ld)
    for dof in model.auto:
        if abs(F[dof]) > 0:
            raise LoadOnReleasedDOF(f"nodal moment on auto-locked rotation DOF {dof}")
    return F, mloads


def element_data(e: dict[str, Any], loads: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, Any]:
    t = transform(e["c"], e["s"])
    k = k_local(e["E"], e["A"], e["I"], e["L"])
    f = sum((f_equiv(e["L"], ld, e["E"], e["A"], e["I"], e["alpha"], e["h"]) for ld in loads), np.zeros(6))
    ks, fs, cd = condense(k, f, e["rel"]) if e["rel"] else (k, f, None)
    return t, k, f, ks, fs, cd


def assemble(model: Model, mloads: list[list[dict[str, Any]]], F: np.ndarray) -> tuple[sparse.csr_matrix, np.ndarray]:
    """COO scatter-add; conversion to CSR sums shared-node entries."""
    rows, cols, values = [], [], []
    Fg = F.copy()
    for e, loads in zip(model.els, mloads, strict=True):
        t, _, _, ks, fs, _ = element_data(e, loads)
        idx = e["idx"]
        rows.extend(np.repeat(idx, 6))
        cols.extend(np.tile(idx, 6))
        values.extend((t.T @ ks @ t).ravel())
        Fg[idx] += t.T @ fs
    K = sparse.coo_matrix((values, (rows, cols)), shape=(model.N, model.N)).tocsr()
    K.eliminate_zeros()
    return K, Fg


def support_q(model: Model) -> sparse.csr_matrix:
    """Map support-system DOFs to global DOFs."""
    Q = sparse.eye(model.N, format="lil")
    for n, b in model.skew.items():
        i = NDOF * n
        Q[i:i+2, i:i+2] = [[math.cos(b), -math.sin(b)], [math.sin(b), math.cos(b)]]
    return Q.tocsr()


def solve_scaled(K, rhs):
    """Jacobi scaling; spectral condition of free block, sparse LU solve."""
    d = K.diagonal()
    if not np.all(np.isfinite(d) & (d > 0)):
        raise MechanismError("invalid or unrestrained free DOF")
    scale = 1 / np.sqrt(d)
    S = sparse.diags(scale)
    H = (S @ K @ S).tocsc()
    if H.shape[0] <= 96:
        spectrum = np.linalg.eigvalsh(H.toarray())
        lo, hi = spectrum[0], spectrum[-1]
    else:
        start = np.random.default_rng(0).normal(size=len(d))
        lo, hi = (eigsh(H, k=1, which=which, v0=start, return_eigenvectors=False)[0]
                  for which in ("SA", "LA"))
    rc = lo / hi
    if not np.isfinite(rc) or rc < RCOND_MIN:
        raise MechanismError(f"singular or ill-conditioned scaled free block: rcond2={rc:.3e}")
    return scale * splu(H).solve(scale * rhs), float(rc)


def solve_case(model: Model, factors: dict[str, float]) -> dict[str, Any]:
    F, mloads = case_loads(model, factors)
    K, Fg = assemble(model, mloads, F)
    Q = support_q(model)
    Ks = Q.T @ K @ Q
    springs = np.zeros(model.N)
    for dof, kv in model.spr.items():
        springs[dof] = kv
    Ks = (Ks + sparse.diags(springs)).tocsr()
    Ft = Q.T @ Fg
    cfix = sorted(set(model.fixed) | set(model.auto))
    free = [i for i in range(model.N) if i not in cfix]
    ut = np.zeros(model.N)
    for dof, v in model.pres.items():
        ut[dof] = v
    rhs = Ft[free] - Ks[np.ix_(free, cfix)] @ ut[cfix]
    rc, res = 1.0, 0.0
    if free:                                  # fully constrained systems have no unknowns
        ut[free], rc = solve_scaled(Ks[np.ix_(free, free)], rhs)
        res = np.linalg.norm(Ks[np.ix_(free, free)] @ ut[free] - rhs) / max(np.linalg.norm(rhs), 1e-300)
        if res > 1e-8:
            raise MechanismError(f"residual {res:.1e} > 1e-8")
    Rt = np.zeros(model.N)
    Rt[cfix] = (Ks @ ut - Ft)[cfix]
    for dof, kv in model.spr.items():
        Rt[dof] -= kv * ut[dof]          # spring force on structure reported as reaction (S2)
    u = Q @ ut
    return dict(u=u, R=Q @ Rt, F=Fg, rcond=rc, residual=res, mloads=mloads)


def equilibrium(model: Model, r: dict[str, Any]) -> dict[str, float]:
    """Global check sum(F + R) = 0 for forces and moment about origin, normalised separately."""
    tot = r["F"] + r["R"]
    fx, fy, m = tot[0::3], tot[1::3], tot[2::3]
    mz = float(np.sum(m) + np.sum(model.X[:, 0] * fy - model.X[:, 1] * fx))
    fsum = float(np.sum(np.abs(r["F"][0::3])) + np.sum(np.abs(r["F"][1::3]))) or 1.0
    lchar = max(e["L"] for e in model.els)
    msum = fsum * lchar + float(np.sum(np.abs(r["F"][2::3])))
    return dict(rel_force=float(math.hypot(np.sum(fx), np.sum(fy)) / fsum), rel_moment=abs(mz) / msum)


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


def displacements(e: dict[str, Any], s: np.ndarray, dl: np.ndarray, loads: list[dict[str, Any]], x: float) -> tuple[float, float]:
    """T13 exact: u(x)=u_i+int(N/EA+a*dT_N), v(x)=v_i+phi_i*x+int((x-s)(M/EI-kappa0))."""
    k0 = sum(e["alpha"] * ld.get("dT_M", 0.0) / e["h"] for ld in loads if ld["type"] == "temp")
    eT = sum(e["alpha"] * ld.get("dT_N", 0.0) for ld in loads if ld["type"] == "temp")
    u, v = dl[0], dl[1] + dl[2] * x
    pts = _breaks(loads, x)
    for lo, hi in zip(pts[:-1], pts[1:]):
        for xs, w in gauss(lo, hi):
            N, _, M = section_forces(s, loads, xs)
            u += w * (N / (e["E"] * e["A"]) + eT)
            v += w * (x - xs) * (M / (e["E"] * e["I"]) - k0)
    return u, v


def postprocess(model: Model, r: dict[str, Any], n_st: int = 11) -> tuple[list[dict[str, Any]], float]:
    out, closure = [], 0.0
    for e, loads in zip(model.els, r["mloads"]):
        s, dl = end_forces(e, r["u"], loads)
        st = []
        for x in np.linspace(0.0, e["L"], n_st):
            N, V, M = section_forces(s, loads, float(x))
            ux, vx = displacements(e, s, dl, loads, float(x))
            st.append(dict(x=float(x), N=N, V=V, M=M, u=ux, v=vx))
        scale = max(1.0, float(np.max(np.abs(dl[[1, 4]]))))
        closure = max(closure, abs(st[-1]["v"] - dl[4]) / scale, abs(st[-1]["u"] - dl[3]) / max(1.0, abs(dl[3])))
        out.append(dict(id=e["id"], end_forces=s.tolist(), end_disp_local=dl.tolist(), stations=st))
    return out, closure


def run(data: dict[str, Any], n_st: int = 11) -> dict[str, Any]:
    model = Model(data)
    cases = {lc: {lc: 1.0} for lc in data["load_cases"]}
    cases.update(data.get("combinations", {}))
    res: dict[str, Any] = dict(units="N, mm", auto_locked_dofs=model.auto, cases={})
    for name, fac in cases.items():
        r = solve_case(model, fac)
        els, closure = postprocess(model, r, n_st)
        nodes = {nd["id"]: dict(u=r["u"][NDOF * k:NDOF * k + 3].tolist(), R=r["R"][NDOF * k:NDOF * k + 3].tolist())
                 for k, nd in enumerate(data["nodes"])}
        res["cases"][name] = dict(nodes=nodes, elements=els, checks=dict(
            rcond_scaled=r["rcond"], residual=r["residual"], field_closure=closure, **equilibrium(model, r)))
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("model")
    ap.add_argument("-o", "--out")
    ap.add_argument("--stations", type=int, default=11)
    args = ap.parse_args()
    with open(args.model, encoding="utf-8") as fh:
        result = run(json.load(fh), args.stations)
    txt = json.dumps(result, indent=1)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(txt)
    else:
        print(txt)


if __name__ == "__main__":
    main()

