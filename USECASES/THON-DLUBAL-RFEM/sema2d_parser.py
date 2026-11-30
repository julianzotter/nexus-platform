"""SEMA2D-Parser: DXF (SEMA-Export, AC1009) -> Stabachsen-Kandidaten (JSON/CSV).

Blocknamen-Schema (aus Dachkonstruktion_SEMA.DXF erhoben, 29.11.2026):
    <Ebene>_<Gruppe>_<Kategorie>_<Bauteil>[_<lfdNr>]
    Ebene:     DA=Dach, STAT=Statikelement/Verstaerkung, EG/DG2/DG3/KA/DU/E-D=Bestand
    Gruppe:    00..12 = Bauteilgruppe/Position; T-, BL, PF = Statikelement-Kuerzel
    Kategorie: HO=Hauptobjekt (Holz UND Stahl), KO=Kleinteil, O1-O3/ZI/R1=Dachaufbau
Geometrie: jedes INSERT = Volumenkoerper aus 3DFACEs -> Hauptachse per SVD.
Einheiten: m (EXTMAX ~24 m). Z nach oben (RFEM: Z nach unten -> (x,y,z)->(x,-y,-z)).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from dataclasses import asdict, dataclass

import ezdxf
import numpy as np

NAME_RE = re.compile(r"^(?P<ebene>[A-Z0-9-]*)_(?P<gruppe>[^_]*)_(?P<kat>[A-Z0-9]{2})_(?P<bauteil>.+?)(?:_(?P<nr>\d+))?$", re.IGNORECASE)
TRAGEND = re.compile(r"SPARREN|GRATSPARREN|KEHLBOHLE|ZANGE|STAB|SÄULE|FIRSTPFETTE|MAUERBANK|HEB|FORMROHR|STATIKELE", re.IGNORECASE)


@dataclass
class Member:
    name: str
    ebene: str
    gruppe: str
    kat: str
    bauteil: str
    material: str          # HOLZ | STAHL | ? (Kandidat, G2-Entscheid)
    L: float               # Laenge Hauptachse [m]
    b: float               # kleinere Querschnittsabmessung [m] (Bounding, nicht Nennmass)
    h: float               # groessere Querschnittsabmessung [m]
    neigung_deg: float
    p0: list[float]
    p1: list[float]


def block_points(ins) -> np.ndarray:
    """Alle Eckpunkte der virtuellen 3DFACE/POLYLINE-Entitaeten eines INSERT (WCS)."""
    pts: list[tuple[float, float, float]] = []
    for e in ins.virtual_entities():
        if e.dxftype() == "3DFACE":
            pts += [tuple(v) for v in e.wcs_vertices()]
        elif e.dxftype() == "POLYLINE":
            pts += [tuple(v.dxf.location) for v in e.vertices]
    return np.asarray(pts, dtype=float).reshape(-1, 3)


def classify_material(bauteil: str) -> str:
    """Material-Kandidat aus Bauteilname (HEB/Formrohr = Stahl)."""
    if re.search(r"HEB|IPE|FORMROHR|STAHL|M20", bauteil, re.I):
        return "STAHL"
    if re.search(r"SPARREN|ZANGE|STAB|SÄULE|PFETTE|MAUERBANK|KEHLBOHLE|HOLZ", bauteil, re.I):
        return "HOLZ"
    return "?"


def principal_axis(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """SVD -> Endpunkte der Hauptachse + Ausdehnung in den 3 Hauptrichtungen."""
    c = pts.mean(axis=0)
    _, _, vt = np.linalg.svd(pts - c, full_matrices=False)
    proj = (pts - c) @ vt.T
    ext = proj.max(axis=0) - proj.min(axis=0)
    a = vt[0]
    return c + a * proj[:, 0].min(), c + a * proj[:, 0].max(), ext


def parse(path: str, only_structural: bool = True) -> list[Member]:
    doc = ezdxf.readfile(path)
    out: list[Member] = []
    for ins in doc.modelspace().query('INSERT[layer=="SEMA2D"]'):
        m = NAME_RE.match(ins.dxf.name)
        if not m or (only_structural and not TRAGEND.search(m["bauteil"])):
            continue
        pts = block_points(ins)
        if len(pts) < 4:
            continue
        p0, p1, ext = principal_axis(pts)
        d = p1 - p0
        incl = float(np.degrees(np.arctan2(abs(d[2]), np.hypot(d[0], d[1]))))
        out.append(Member(ins.dxf.name, m["ebene"], m["gruppe"], m["kat"], m["bauteil"],
                          classify_material(m["bauteil"]), round(float(ext[0]), 3),
                          round(float(min(ext[1], ext[2])), 3), round(float(max(ext[1], ext[2])), 3),
                          round(incl, 1), [round(float(x), 4) for x in p0], [round(float(x), 4) for x in p1]))
    return out


def write(members: list[Member], stem: str) -> None:
    rows = [asdict(m) for m in members]
    with open(f"{stem}.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    with open(f"{stem}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    mem = parse(sys.argv[1])
    write(mem, sys.argv[2] if len(sys.argv) > 2 else "sema2d_members")
    print(f"{len(mem)} tragende Bauteil-Kandidaten")
