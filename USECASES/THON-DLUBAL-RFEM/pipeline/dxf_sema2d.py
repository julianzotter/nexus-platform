"""NEXUS RUN1 - DXF-Parser fuer Layer SEMA2D (ezdxf).

Liest Dachkonstruktion_SEMA.DXF (AC1009, Einheit m), zerlegt die Blocknamen nach dem
Schema  EBENE_GRUPPE_KATEGORIE_BAUTEIL[_PROFIL][_INDEX]  und leitet je Bauteilkoerper
(Block aus 3DFACE) per Hauptachsenanalyse (PCA) Stabachse, Laenge und Querschnitt ab.

Aufruf:  python dxf_sema2d.py <DXF> <OUT_DIR>
Ausgabe: sema2d_members.csv, sema2d_members.json, sema2d_axes.dxf, sema2d_summary.json
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

import ezdxf
import numpy as np

LAYER = "SEMA2D"
STEEL_PROFILES = ("HEB", "HEA", "IPE", "UPE", "UPN")
# Tragende Bauteile (Bauteilname ohne Index) -> (Rolle, Material)
STRUCTURAL: dict[str, tuple[str, str]] = {
    "SPARREN": ("Sparren", "C24"), "GRATSPARREN": ("Gratsparren", "C24"),
    "ZANGE": ("Zange/Kehlbalken", "C24"), "SÄULE": ("Saeule/Pfosten", "C24"),
    "MAUERBANK": ("Fusspfette/Mauerbank", "C24"), "FIRSTPFETTE": ("Firstpfette", "C24"),
    "KEHLBOHLE": ("Kehlbohle", "C24"), "STAB": ("Stab", "C24"),
    "STATIKELEEMENT": ("Statikelement", "C24"), "HEB": ("Stahltraeger", "S235"),
    "HEA": ("Stahltraeger", "S235"), "FORMROHR": ("Formrohr", "S235"),
}
NAME_RE = re.compile(r"^(?P<ebene>[^_]*)_(?P<gruppe>[^_]+)_(?P<kat>[^_]+)_(?P<rest>.+)$")


@dataclass
class Member:
    block: str
    ebene: str
    gruppe: str
    kategorie: str
    bauteil: str
    profil: str
    index: int
    rolle: str
    material: str
    tragend: bool
    n_faces: int
    p1: list[float] = field(default_factory=list)
    p2: list[float] = field(default_factory=list)
    laenge_m: float = 0.0
    b_mm: float = 0.0
    h_mm: float = 0.0
    neigung_grad: float = 0.0
    profil_check: str = ""
    section_method: str = ""


def parse_name(name: str) -> dict[str, str | int]:
    """Blockname -> Ebene, Gruppe, Kategorie, Bauteil, Profil, Index."""
    m = NAME_RE.match(name)
    if not m:
        return {"ebene": "", "gruppe": "", "kat": "", "bauteil": name, "profil": "", "index": 0}
    parts = m.group("rest").split("_")
    bauteil, profil, index = parts[0], "", 0
    tail = parts[1:]
    if bauteil in STEEL_PROFILES and tail and tail[0].isdigit():
        profil, tail = f"{bauteil} {tail[0]}", tail[1:]
    if tail and tail[-1].isdigit():
        index, tail = int(tail[-1]), tail[:-1]
    if tail:
        bauteil = "_".join([bauteil, *tail])
    return {"ebene": m.group("ebene"), "gruppe": m.group("gruppe"), "kat": m.group("kat"),
            "bauteil": bauteil, "profil": profil, "index": index}


def block_vertices(doc: ezdxf.document.Drawing, name: str) -> tuple[np.ndarray, int]:
    """Alle eindeutigen Eckpunkte der 3DFACE/POLYLINE-Entitaeten eines Blocks (WCS, Insert = Ursprung)."""
    pts: list[tuple[float, float, float]] = []
    n_faces = 0
    for e in doc.blocks[name]:
        if e.dxftype() == "3DFACE":
            n_faces += 1
            pts.extend(tuple(e.dxf.get(f"vtx{i}")) for i in range(4))
        elif e.dxftype() == "POLYLINE":
            pts.extend(tuple(p) for p in e.points())
    arr = np.unique(np.round(np.array(pts, dtype=float), 5), axis=0) if pts else np.zeros((0, 3))
    return arr, n_faces


def principal_axis(pts: np.ndarray) -> dict[str, object]:
    """PCA: Stabachse durch den Schwerpunkt, Endpunkte = Projektionsextrema, Querschnitt = OBB."""
    c = pts.mean(axis=0)
    _, _, vt = np.linalg.svd(pts - c, full_matrices=False)
    ax, u, v = vt[0], vt[1], vt[2]
    if ax[2] < -1e-9 or (abs(ax[2]) < 1e-9 and (ax[0] < 0 or (abs(ax[0]) < 1e-9 and ax[1] < 0))):
        ax = -ax
    t = (pts - c) @ ax
    du, dv = np.ptp((pts - c) @ u), np.ptp((pts - c) @ v)
    # h = Querschnittsseite mit groesserem Vertikalanteil (Sparren: senkrecht zur Dachflaeche)
    if abs(ax[2]) > 0.95:
        b, h = sorted((du, dv))
    else:
        b, h = (du, dv) if abs(v[2]) > abs(u[2]) else (dv, du)
    p1, p2 = c + t.min() * ax, c + t.max() * ax
    incl = float(np.degrees(np.arcsin(min(1.0, abs(ax[2])))))
    return {"p1": p1, "p2": p2, "L": float(np.ptp(t)), "b": float(b), "h": float(h), "incl": incl}


def block_faces(doc: ezdxf.document.Drawing, name: str) -> list[np.ndarray]:
    """3DFACE-Eckpunkte je Flaeche (3 oder 4 eindeutige Punkte)."""
    faces = []
    for e in doc.blocks[name]:
        if e.dxftype() == "3DFACE":
            v = np.array([tuple(e.dxf.get(f"vtx{i}")) for i in range(4)], dtype=float)
            faces.append(np.unique(np.round(v, 6), axis=0))
    return faces


def _face_normal_area(v: np.ndarray) -> tuple[np.ndarray, float]:
    if len(v) < 3:
        return np.zeros(3), 0.0
    n = np.cross(v[1] - v[0], v[2] - v[0])
    if len(v) == 4:
        n = n + np.cross(v[2] - v[0], v[3] - v[0])
    a = float(np.linalg.norm(n))
    return (n / a if a > 1e-12 else np.zeros(3)), a / 2


def side_plane_section(faces: list[np.ndarray], ax: np.ndarray) -> tuple[float, float, np.ndarray, np.ndarray] | None:
    """Exakter Rechteckquerschnitt aus parallelen Seitenflaechen (unabhaengig von schraegen Endschnitten)."""
    side = [(n, a, v) for n, a, v in ((*_face_normal_area(v), v) for v in faces) if a > 1e-6 and abs(n @ ax) < 0.05]
    if len(side) < 4:
        return None
    n1 = max(side, key=lambda s: s[1])[0]
    g1 = [s for s in side if abs(s[0] @ n1) > 0.98]
    rest = [s for s in side if abs(s[0] @ n1) < 0.1]
    if len(g1) < 2 or not rest:
        return None
    n2 = max(rest, key=lambda s: s[1])[0]
    g2 = [s for s in rest if abs(s[0] @ n2) > 0.98]
    d1 = [float(p @ n1) for s in g1 for p in s[2]]
    d2 = [float(p @ n2) for s in g2 for p in s[2]]
    return max(d1) - min(d1), max(d2) - min(d2), n1, n2


def refine_section(faces: list[np.ndarray], g: dict[str, object]) -> dict[str, object]:
    """Ersetzt OBB-Querschnitt durch Seitenflaechen-Abstand, falls bestimmbar."""
    ax = np.asarray(g["p2"]) - np.asarray(g["p1"])
    ax = ax / np.linalg.norm(ax)
    sec = side_plane_section(faces, ax)
    if sec is None:
        g["section_method"] = "OBB"
        return g
    w1, w2, n1, n2 = sec
    if min(w1, w2) < 0.01:
        g["section_method"] = "OBB"
        return g
    if abs(ax[2]) > 0.95:
        b, h = sorted((w1, w2))
    else:
        b, h = (w1, w2) if abs(n2[2]) > abs(n1[2]) else (w2, w1)
    g.update(b=b, h=h, section_method="SIDEPLANES")
    return g


def check_profile(profil: str, b_mm: float, h_mm: float) -> str:
    """Plausibilitaet Profilname gegen Geometrie (HEB: h = Nennhoehe bis 300 mm)."""
    if not profil:
        return ""
    nenn = float(profil.split()[1])
    hmax = max(b_mm, h_mm)
    return "OK" if abs(hmax - nenn) <= 10 else f"ABWEICHUNG Geometrie {hmax:.0f} mm"


def build_member(doc: ezdxf.document.Drawing, name: str) -> Member | None:
    meta = parse_name(name)
    pts, n_faces = block_vertices(doc, name)
    if len(pts) < 4:
        return None
    key = meta["bauteil"] if meta["bauteil"] in STRUCTURAL else str(meta["bauteil"]).split("_")[0]
    rolle, mat = STRUCTURAL.get(key, ("", ""))
    tragend = bool(rolle) and meta["kat"] == "HO" and (meta["ebene"] in ("DA", "STAT"))
    g = principal_axis(pts)
    if not meta["profil"] and meta["bauteil"] != "FORMROHR":
        g = refine_section(block_faces(doc, name), g)
    else:
        g["section_method"] = "OBB"
    b_mm, h_mm = round(g["b"] * 1000, 0), round(g["h"] * 1000, 0)
    return Member(block=name, ebene=str(meta["ebene"]), gruppe=str(meta["gruppe"]), kategorie=str(meta["kat"]),
                  bauteil=str(meta["bauteil"]), profil=str(meta["profil"]), index=int(meta["index"]),
                  rolle=rolle, material=mat, tragend=tragend, n_faces=n_faces,
                  p1=[round(float(x), 4) for x in g["p1"]], p2=[round(float(x), 4) for x in g["p2"]],
                  laenge_m=round(g["L"], 3), b_mm=b_mm, h_mm=h_mm, neigung_grad=round(g["incl"], 2),
                  profil_check=check_profile(str(meta["profil"]), b_mm, h_mm),
                  section_method=str(g["section_method"]))


def refine_role(m: Member) -> Member:
    """Geometrische Nachklassifizierung: 5-cm-Bretter entlang der Dachneigung sind Laschen
    (Sparrenverstaerkung), waagrechte Bretter sind Zangen/Kehlbalken (Pruefunterlage KS#2616 Abschn. 4)."""
    if not m.tragend or m.material != "C24":
        return m
    if m.bauteil in ("ZANGE", "SPARREN") and m.b_mm <= 65:
        m.rolle = "Lasche (Sparrenverstaerkung)" if m.neigung_grad > 15 else "Zange/Kehlbalken (Brett)"
    return m


def parse(dxf_path: Path) -> tuple[list[Member], dict[str, object]]:
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    inserts = [e for e in msp if e.dxftype() == "INSERT" and e.dxf.layer == LAYER]
    non_identity = [e.dxf.name for e in inserts
                    if tuple(e.dxf.insert) != (0, 0, 0) or e.dxf.rotation or e.dxf.xscale != 1]
    members = [refine_role(m) for m in (build_member(doc, e.dxf.name) for e in inserts) if m]
    loose = [e for e in msp if e.dxf.layer == LAYER and e.dxftype() == "POLYLINE"]
    meta = {"dxf": dxf_path.name, "sha256": hashlib.sha256(dxf_path.read_bytes()).hexdigest(),
            "dxfversion": doc.dxfversion, "layers": [l.dxf.name for l in doc.layers],
            "inserts_sema2d": len(inserts), "non_identity_inserts": non_identity,
            "loose_3dpolylines": [[list(map(lambda v: round(v, 4), p)) for p in pl.points()] for pl in loose],
            "attribs": any(e.attribs for e in inserts)}
    return members, meta


def summarize(members: list[Member]) -> dict[str, object]:
    """Gruppierung je Rolle und Querschnitt (gerundet auf 10 mm) bzw. Stahlprofil."""
    out: dict[str, dict[str, object]] = {}
    for m in (x for x in members if x.tragend):
        sec = m.profil or f"{round(m.b_mm, -1):.0f}/{round(m.h_mm, -1):.0f}"
        k = f"{m.rolle} | {sec}"
        d = out.setdefault(k, {"n": 0, "sum_L_m": 0.0})
        d["n"] = int(d["n"]) + 1
        d["sum_L_m"] = round(float(d["sum_L_m"]) + m.laenge_m, 2)
    roles: dict[str, int] = {}
    for m in (x for x in members if x.tragend):
        roles[m.rolle] = roles.get(m.rolle, 0) + 1
    return {"n_total": len(members), "n_tragend": sum(m.tragend for m in members),
            "by_role": dict(sorted(roles.items())), "by_role_section": dict(sorted(out.items()))}


def write_axes_dxf(members: list[Member], path: Path) -> None:
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for m in (x for x in members if x.tragend):
        lay = f"AX_{m.rolle.split('/')[0].upper()}"
        if lay not in doc.layers:
            doc.layers.add(lay)
        msp.add_line(m.p1, m.p2, dxfattribs={"layer": lay})
    doc.saveas(path)


def main(dxf: str, out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    members, meta = parse(Path(dxf))
    rows = [asdict(m) for m in members]
    with open(out / "sema2d_members.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    (out / "sema2d_members.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    summary = {"meta": meta, **summarize(members)}
    (out / "sema2d_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    write_axes_dxf(members, out / "sema2d_axes.dxf")
    print(json.dumps({"n_total": summary["n_total"], "n_tragend": summary["n_tragend"], "by_role": summary["by_role"]},
                     ensure_ascii=False))
    for k, v in summary["by_role_section"].items():
        print(f"{v['n']:4d}  {v['sum_L_m']:8.2f} m  {k}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
