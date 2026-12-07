"""NEXUS RUN3a - Tragsystem-Ermittlung (E1) aus DXF (SEMA2D-Bauteilliste) und RF5-Stabmodell.

Aufruf: python e1_system.py <sema2d_members.json> <Kracmer_Stabmodell_Daten.txt> <Kracmer_Lasten.txt> <OUT_DIR>
Ausgabe: e1_system.json, e1_match.csv (DXF<->RF5-Zuordnung je RF5-Stab), Konsolen-Protokoll
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ANBAU_GROUPS = {"03", "04"}  # E3: Dachflaechen Anbau Ost (x = 12,5 ... 19,7 m) nicht im Berechnungsumfang
ANBAU_BLOCKS = {"DA_00_HO_SÄULE_14", "DA_00_HO_KEHLBOHLE", "DA_00_HO_KEHLBOHLE_1"}  # Stuetze Anbau, Kehlen Anbau/Walm Ost


def in_scope(m: dict) -> bool:
    """E3 (ID01, 02.12.2026): nur Hauptdach mit den fuer die Stahlbauteile massgebenden Bereichen."""
    return not (m["ebene"] == "DA" and m["gruppe"] in ANBAU_GROUPS) and m["block"] not in ANBAU_BLOCKS


def load_rf5(path: Path) -> dict[str, object]:
    K, L, S, QS, LAG = {}, {}, [], {}, []
    for ln in path.read_text(encoding="cp1252").splitlines():
        t = ln.split(";")
        if t[0] == "K":
            K[int(t[1])] = np.array([float(v) for v in t[2:5]])
        elif t[0] == "L":
            L[int(t[1])] = [int(v) for v in t[2].split(",")]
        elif t[0] == "QS":
            QS[int(t[1])] = t[2]
        elif t[0] == "S":
            grp, _, txt = t[7].partition(" | ")
            S.append({"nr": int(t[1]), "linie": int(t[2]), "qs": QS.get(int(t[3]), t[3]),
                      "gel_a": int(t[5]), "gel_e": int(t[6]), "gruppe": grp.strip(), "text": txt.strip()})
        elif t[0] == "LAG":
            LAG.append({"nr": int(t[1]), "knoten": t[2], "ux_uy_uz_phix_phiy_phiz": t[3:9], "text": t[9]})
    for s in S:
        nodes = L[s["linie"]]
        s["p1"], s["p2"] = K[nodes[0]], K[nodes[-1]]
    return {"K": K, "S": S, "LAG": LAG}


def seg_dist(a1: np.ndarray, a2: np.ndarray, b1: np.ndarray, b2: np.ndarray) -> float:
    """Mittlerer Abstand der Strecke a zur Geraden b (3 Stuetzpunkte) - robust fuer Achsvergleich."""
    d = b2 - b1
    n = float(d @ d)
    out = []
    for p in (a1, (a1 + a2) / 2, a2):
        t = 0.0 if n < 1e-12 else float(np.clip((p - b1) @ d / n, -0.1, 1.1))
        out.append(float(np.linalg.norm(p - (b1 + t * d))))
    return float(np.mean(out))


def match(rf5: list[dict], dxf: list[dict]) -> list[dict]:
    """Je RF5-Stab die naechste parallele DXF-Bauteilachse (|cos| > 0.97)."""
    rows = []
    for s in rf5:
        a = s["p2"] - s["p1"]
        la = float(np.linalg.norm(a))
        best = (9e9, None)
        for m in dxf:
            b = np.array(m["p2"]) - np.array(m["p1"])
            lb = float(np.linalg.norm(b))
            if la < 1e-6 or lb < 1e-6 or abs(a @ b) / (la * lb) < 0.97:
                continue
            d = seg_dist(s["p1"], s["p2"], np.array(m["p1"]), np.array(m["p2"]))
            if d < best[0]:
                best = (d, m)
        d, m = best
        rows.append({"rf5_nr": s["nr"], "rf5_gruppe": s["gruppe"], "rf5_qs": s["qs"], "rf5_L": round(la, 3),
                     "dxf_block": m["block"] if m else "", "dxf_rolle": m["rolle"] if m else "",
                     "dxf_qs": (m["profil"] or f"{m['b_mm']:.0f}/{m['h_mm']:.0f}") if m else "",
                     "abstand_m": round(d, 3) if m else None})
    return rows


def zlevels(dxf: list[dict], rolle_prefix: str) -> dict[str, int]:
    c: Counter = Counter()
    for m in dxf:
        if m["rolle"].startswith(rolle_prefix) and m["neigung_grad"] < 5:
            c[f"{(m['p1'][2] + m['p2'][2]) / 2:.1f}"] += 1
    return dict(sorted(c.items()))


def dxf_findings(dxf: list[dict]) -> dict[str, object]:
    inscope = [m for m in dxf if m["tragend"] and in_scope(m)]
    out = [m for m in dxf if m["tragend"] and not in_scope(m)]
    pf = [m for m in inscope if m["rolle"].startswith("Fusspfette") and (m["p1"][2] + m["p2"][2]) / 2 > 5.5]
    steel = [m for m in inscope if m["material"] == "S235"]
    st_v = [m for m in steel if m["neigung_grad"] > 60]
    st_h = [m for m in steel if m["neigung_grad"] < 10]
    return {
        "n_tragend_im_umfang": len(inscope), "n_tragend_anbau_ost_ausgeschlossen": len(out),
        "ausgeschlossen_rollen": dict(Counter(m["rolle"] for m in out)),
        "mittelpfetten_z_gt_5_5": [{"block": m["block"], "qs": f"{m['b_mm']:.0f}/{m['h_mm']:.0f}", "L": m["laenge_m"],
                                     "y": round((m["p1"][1] + m["p2"][1]) / 2, 2), "z": round((m["p1"][2] + m["p2"][2]) / 2, 2)} for m in pf],
        "zangen_bretter_z_level": zlevels(inscope, "Zange/Kehlbalken"),
        "stahl_stiele": len(st_v), "stahl_riegel": len(st_h),
        "stahl_riegel_z_oben_max": round(max((max(m["p1"][2], m["p2"][2]) for m in st_h), default=0), 2),
        "firstpfette_im_umfang": [m["block"] for m in inscope if m["rolle"] == "Firstpfette"],
        "firstpfette_ausserhalb": [m["block"] for m in out if m["rolle"] == "Firstpfette"],
    }


def rf5_findings(rf5: dict) -> dict[str, object]:
    S = rf5["S"]
    grp = Counter(s["gruppe"] for s in S)
    gel = defaultdict(Counter)
    for s in S:
        gel[s["gruppe"]][f"A{s['gel_a']}/E{s['gel_e']}"] += 1
    first = [s for s in S if "Firstgelenk" in s["text"]]
    return {"gruppen": dict(grp), "gelenke_je_gruppe": {k: dict(v) for k, v in gel.items()},
            "sparren_mit_firstgelenk": len(first),
            "kopplungen": [s["text"] for s in S if s["gruppe"] == "Kopplung"],
            "lager": [{"nr": l["nr"], "n_knoten": len(l["knoten"].split(",")), "freiheitsgrade": l["ux_uy_uz_phix_phiy_phiz"], "text": l["text"]} for l in rf5["LAG"]]}


def snow_check(lasten: Path, rf5: dict) -> dict[str, object]:
    """Rueckrechnung s (Grundriss) aus LF3/LF2 je Sparren: s = q3/(q2/g) / cos(a); g = 1,05 kN/m2 Dachflaeche."""
    q: dict[int, dict[int, float]] = defaultdict(dict)
    for ln in lasten.read_text(encoding="cp1252").splitlines():
        t = ln.split(";")
        if t[0] == "ML" and t[4] == "Z":
            q[int(t[3])][int(t[1])] = q[int(t[3])].get(int(t[1]), 0.0) + float(t[5])
    by = {s["nr"]: s for s in rf5["S"]}
    vals = []
    for nr, d in q.items():
        s = by.get(nr)
        if not s or s["gruppe"] != "Sparren" or 2 not in d or 3 not in d:
            continue
        a = s["p2"] - s["p1"]
        cosa = float(np.hypot(a[0], a[1]) / np.linalg.norm(a))
        e = -d[2] / 1050.0  # Einflussbreite aus g_k = 1,05 kN/m2 Dachflaeche
        vals.append(-d[3] / (e * cosa) / 1000.0)
    return {"n_sparren": len(vals), "s_grundriss_kN_m2_median": round(float(np.median(vals)), 3) if vals else None,
            "min": round(min(vals), 3) if vals else None, "max": round(max(vals), 3) if vals else None}


def main(dxf_json: str, daten: str, lasten: str, out_dir: str) -> None:
    out = Path(out_dir)
    dxf = json.loads(Path(dxf_json).read_text(encoding="utf-8"))
    rf5 = load_rf5(Path(daten))
    rows = match(rf5["S"], [m for m in dxf if m["tragend"] and in_scope(m)])
    with open(out / "e1_match.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    dist = np.array([r["abstand_m"] for r in rows if r["abstand_m"] is not None])
    res = {"dxf": dxf_findings(dxf), "rf5": rf5_findings(rf5), "schnee_rueckrechnung_LF3": snow_check(Path(lasten), rf5),
           "abgleich": {"n_rf5": len(rows), "n_zugeordnet": int(len(dist)), "abstand_median_m": round(float(np.median(dist)), 3),
                        "anteil_lt_0_15m": round(float((dist < 0.15).mean()), 3), "anteil_lt_0_30m": round(float((dist < 0.30).mean()), 3)}}
    (out / "e1_system.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main(*sys.argv[1:5])
