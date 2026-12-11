"""RFEM <-> fem2d mapping layer (ID01 decisions QA, QB; 2026-12-11).

fem2d kernel: X right, Y up, phi CCW+, N tension +, M tension at local -y fibre, V = dM/dx, N-mm.
RFEM (2D model in the XZ plane, member rotation beta = 0), rules from Dlubal documentation:
- R1 global Z downward or upward (model setting, KB 000653 / FAQ 005046); local z follows global Z
  when Z is downward (FAQ 004650).
- R2 non-vertical member: local z is set so that its Z-part points to positive global Z;
  y by right-hand rule (KB 001449). Vertical member: local y parallel to global Y (manual 004142).
- R3 My positive for tension at the positive (+z) member face; N and shear positive on the positive
  cut face in positive direction (local z down); with local z up, shear positive in negative
  direction on the positive face (FAQ 004650).
Status: derived from documentation; not yet verified against an RFEM run.
Units (QB): kernel N-mm; RFEM-side kN, m (kNm, kN/m).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

E_X = np.array([1.0, 0.0, 0.0])
E_UP = np.array([0.0, 1.0, 0.0])
N_F = np.cross(E_X, E_UP)  # fem2d out-of-plane axis (rotation axis of phi)
TOL = 1e-6  # N-9: members within ~1e-6 rad of vertical use the vertical-member rule

# unit factors RFEM-side (kN, m) -> kernel (N, mm)
U = {
    "length": 1e3,
    "force": 1e3,
    "moment": 1e6,
    "line_load": 1.0,
    "stress": 1e-3,
    "area": 1e6,
    "inertia": 1e12,
    "rotation": 1.0,
    "temperature": 1.0,
}


@dataclass(frozen=True)
class Axes:
    """RFEM axis settings: global Z downward (default in engineering) and local z orientation."""

    global_z_down: bool = True
    local_z_down: bool | None = None  # None: follows global Z

    @property
    def e_z(self) -> np.ndarray:
        return -E_UP if self.global_z_down else E_UP

    @property
    def e_y(self) -> np.ndarray:
        return np.cross(self.e_z, E_X)  # right-handed: Y = Z x X

    @property
    def z_down(self) -> bool:
        return self.global_z_down if self.local_z_down is None else self.local_z_down


def member_frames(xi: tuple[float, float], xj: tuple[float, float], ax: Axes) -> dict[str, np.ndarray]:
    """Unit vectors of member i->j: fem2d x, y and RFEM y, z (physical 3D coords, X right, up, out)."""
    d = np.array([xj[0] - xi[0], xj[1] - xi[1], 0.0])
    x = d / np.linalg.norm(d)
    y_f = np.cross(N_F, x)
    if abs(x @ E_X) < TOL:  # vertical member: local y parallel to global Y
        y_r = ax.e_y
    else:
        y_r = ax.e_y
        z_try = np.cross(x, y_r)
        want_down = ax.z_down
        if ((z_try @ E_UP) < 0) != want_down:
            y_r = -y_r
    return {"x": x, "y_f": y_f, "y_r": y_r, "z_r": np.cross(x, y_r)}


def tau(xi: tuple[float, float], xj: tuple[float, float], ax: Axes) -> float:
    """tau = z_RFEM . y_fem2d (+1 or -1) for a member in the plane."""
    f = member_frames(xi, xj, ax)
    return float(np.sign(f["z_r"] @ f["y_f"]))


def forces_to_rfem(N: float, V: float, M: float, t: float, ax: Axes) -> dict[str, float]:
    """Kernel section forces (N, N-mm) -> RFEM N, Vz, My (kN, kNm)."""
    vz = -t * V if ax.z_down else t * V
    return {"N": N / U["force"], "Vz": vz / U["force"], "My": -t * M / U["moment"]}


def forces_from_rfem(N: float, Vz: float, My: float, t: float, ax: Axes) -> dict[str, float]:
    """Inverse of forces_to_rfem."""
    V = -t * Vz if ax.z_down else t * Vz
    return {"N": N * U["force"], "V": V * U["force"], "M": -t * My * U["moment"]}


def nodal_to_rfem(u: list[float], ax: Axes, kind: str = "disp") -> dict[str, float]:
    """Kernel nodal vector [u, v, phi] (mm, rad) or [Fx, Fy, M] (N, Nmm) -> RFEM X, Z, Y components."""
    sz, sy = float(E_UP @ ax.e_z), float(N_F @ ax.e_y)
    if kind == "disp":
        return {"uX": u[0], "uZ": sz * u[1], "phiY": sy * u[2]}  # displacements stay in mm, rad
    return {"PX": u[0] / U["force"], "PZ": sz * u[1] / U["force"], "MY": sy * u[2] / U["moment"]}


def station_disp_to_rfem(
    u_loc: float, v_loc: float, xi: tuple[float, float], xj: tuple[float, float], ax: Axes
) -> dict[str, float]:
    """Kernel station displacements (local u along x, v along y_f; mm) -> RFEM global uX, uZ (mm)."""
    f = member_frames(xi, xj, ax)
    d = u_loc * f["x"] + v_loc * f["y_f"]
    return {"uX": float(d @ E_X), "uZ": float(d @ ax.e_z)}


def nodal_from_rfem(r: dict[str, float], ax: Axes, kind: str = "disp") -> list[float]:
    """Inverse of nodal_to_rfem."""
    sz, sy = float(E_UP @ ax.e_z), float(N_F @ ax.e_y)
    if kind == "disp":
        return [r["uX"], sz * r["uZ"], sy * r["phiY"]]
    return [r["PX"] * U["force"], sz * r["PZ"] * U["force"], sy * r["MY"] * U["moment"]]


RFEM_KEYS = {
    "model": {"nodes", "materials", "sections", "elements", "supports", "load_cases", "combinations"},
    "node": {"id", "X", "Z"},
    "material": {"E", "alpha"},
    "section": {"A", "I", "h"},
    "element": {"id", "i", "j", "mat", "sec", "release"},
    "support": {"node", "dofs", "springs", "prescribed"},
    "load case": {"member", "nodal"},
    "member load": {"el", "type", "dir", "q1", "q2", "a", "b", "basis"},
    "nodal load": {"node", "PX", "PZ", "MY"},
}
REQUIRED = {
    "node": {"id", "X", "Z"},
    "material": {"E"},
    "section": {"A", "I"},
    "element": {"id", "i", "j", "mat", "sec"},
    "support": {"node"},
    "member load": {"el", "dir", "q1"},
    "nodal load": {"node"},
}
RFEM_DOFS = {"uX", "uZ", "phiY"}


def _chk(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def _entries(rm: dict[str, Any]) -> list[tuple[str, Any]]:
    """All (level, entry) pairs of an RFEM-style model."""
    out: list[tuple[str, Any]] = [("node", n) for n in rm.get("nodes", [])]
    out += [("material", m) for m in rm.get("materials", {}).values()]
    out += [("section", s) for s in rm.get("sections", {}).values()]
    out += [("element", e) for e in rm.get("elements", [])] + [("support", s) for s in rm.get("supports", [])]
    for lc in rm.get("load_cases", {}).values():
        out.append(("load case", lc))
        if isinstance(lc, dict):
            out += [("member load", x) for x in lc.get("member", [])] + [("nodal load", x) for x in lc.get("nodal", [])]
    return out


def check_rfem_model(rm: Any) -> None:
    """N7-3/N7-8: key whitelists, required keys, numbers and references (ValueError with IDs)."""
    _chk(isinstance(rm, dict), "RFEM model must be a dict")
    _chk(not set(rm) - RFEM_KEYS["model"], f"model: unknown keys {sorted(set(rm) - RFEM_KEYS['model'])}")
    for key in ("nodes", "materials", "sections", "elements", "supports", "load_cases"):
        _chk(key in rm, f"model: missing {key!r}")
    for level, ent in _entries(rm):
        _chk(isinstance(ent, dict), f"{level} entries must be dicts, got {ent!r}")
        extra, miss = set(ent) - RFEM_KEYS[level], REQUIRED.get(level, set()) - set(ent)
        _chk(
            not extra and not miss,
            f"{level} {ent.get('id', ent.get('node', ent.get('el', '')))!r}: "
            f"unknown keys {sorted(extra)}, missing {sorted(miss)}",
        )
    ids = {n["id"] for n in rm["nodes"]}
    eids = {e["id"] for e in rm["elements"]}
    for level, ent in _entries(rm):
        if level in ("support", "nodal load"):
            _chk(ent["node"] in ids, f"{level}: unknown node {ent['node']!r}")
        if level == "support":
            dofs = set(ent.get("dofs", [])) | set(ent.get("springs", {})) | set(ent.get("prescribed", {}))
            _chk(dofs <= RFEM_DOFS, f"support {ent['node']!r}: unknown dofs {sorted(dofs - RFEM_DOFS)}")
        if level == "member load":
            _chk(ent["el"] in eids, f"member load: unknown element {ent['el']!r}")
        nums = [
            ent[k] for k in ("X", "Z", "E", "alpha", "A", "I", "h", "q1", "q2", "a", "b", "PX", "PZ", "MY") if k in ent
        ]
        nums += (
            list(ent.get("springs", {}).values()) + list(ent.get("prescribed", {}).values())
            if level == "support"
            else []
        )
        for v in nums:
            _chk(
                isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v),
                f"{level}: bad number {v!r}",
            )


def model_from_rfem(rm: dict[str, Any], ax: Axes) -> dict[str, Any]:
    """Convert an RFEM-style 2D model (kN, m; X, Z; loads q_Z global or q_z local) into a fem2d model."""
    check_rfem_model(rm)
    sz = float(E_UP @ ax.e_z)
    nodes = [{"id": n["id"], "x": n["X"] * U["length"], "y": sz * n["Z"] * U["length"]} for n in rm["nodes"]]
    xy = {n["id"]: (n["x"], n["y"]) for n in nodes}
    els = {e["id"]: e for e in rm["elements"]}
    lcs: dict[str, Any] = {}
    for lc, d in rm["load_cases"].items():
        mem = [_load_from_rfem(ld, els[ld["el"]], xy, ax) for ld in d.get("member", [])]
        nod = [
            {"node": p["node"], **dict(zip(("Fx", "Fy", "M"), nodal_from_rfem(p, ax, "force")))}
            for p in d.get("nodal", [])
        ]
        lcs[lc] = {"member": mem, "nodal": nod}
    return {
        "nodes": nodes,
        "materials": {
            k: {"E": v["E"] * U["stress"], **({"alpha": v["alpha"]} if "alpha" in v else {})}
            for k, v in rm["materials"].items()
        },
        "sections": {
            k: {
                "A": v["A"] * U["area"],
                "I": v["I"] * U["inertia"],
                **({"h": v["h"] * U["length"]} if "h" in v else {}),
            }
            for k, v in rm["sections"].items()
        },
        "elements": [
            {**{k: e[k] for k in ("id", "i", "j", "mat", "sec")}, "release": e.get("release", [])}
            for e in rm["elements"]
        ],
        "supports": [_support_from_rfem(s, ax) for s in rm["supports"]],
        "load_cases": lcs,
        "combinations": rm.get("combinations", {}),
    }


def _load_from_rfem(
    ld: dict[str, Any], e: dict[str, Any], xy: dict[str, tuple[float, float]], ax: Axes
) -> dict[str, Any]:
    """Distributed load q_Z (global, dir "Z") or q_z (local, dir "z"), kN/m, positions a/b in m (N-7, N-10)."""
    if ld.get("type", "dist") != "dist" or ld.get("dir") not in ("Z", "z"):
        raise ValueError(f"member load {ld}: only type 'dist' with dir 'Z' (global) or 'z' (local) is supported")
    out = {"el": ld["el"], "type": "dist", "basis": ld.get("basis", "length")}
    if "a" in ld or "b" in ld:
        Lmm = float(np.hypot(xy[e["j"]][0] - xy[e["i"]][0], xy[e["j"]][1] - xy[e["i"]][1]))
        out["a"], out["b"] = ld.get("a", 0.0) * U["length"], ld["b"] * U["length"] if "b" in ld else Lmm
    if ld["dir"] == "Z":
        s = float(E_UP @ ax.e_z)
        out.update(dir="global_Y", q1=s * ld["q1"] * U["line_load"], q2=s * ld.get("q2", ld["q1"]) * U["line_load"])
    else:
        t = tau(xy[e["i"]], xy[e["j"]], ax)
        out.update(dir="local_y", q1=t * ld["q1"] * U["line_load"], q2=t * ld.get("q2", ld["q1"]) * U["line_load"])
    return out


def _support_from_rfem(s: dict[str, Any], ax: Axes) -> dict[str, Any]:
    """Support dofs uX, uZ, phiY -> u, v, phi; prescribed uZ in m -> v in mm."""
    m = {"uX": "u", "uZ": "v", "phiY": "phi"}
    out: dict[str, Any] = {"node": s["node"], "dofs": [m[d] for d in s.get("dofs", [])]}
    sz, sy = float(E_UP @ ax.e_z), float(N_F @ ax.e_y)
    if "springs" in s:  # kN/m -> N/mm (x1), kNm/rad -> Nmm/rad (x1e6)
        out["springs"] = {m[d]: k * (1e6 if d == "phiY" else 1.0) for d, k in s["springs"].items()}
    if "prescribed" in s:
        out["prescribed"] = {
            m[d]: {"uX": 1.0, "uZ": sz, "phiY": sy}[d] * v * (1.0 if d == "phiY" else U["length"])  # N-8
            for d, v in s["prescribed"].items()
        }
    return out
