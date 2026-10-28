"""Semantic Layer (objects / relations / evidence_join) + Golden-Fall Seilstatik (Parabelseil).

3 Nachweisebenen:
  L1 Quelle      - Chunk-Zitat über evidence_join
  L2 Berechnung  - deterministisch, zweite unabhängige Formel als Gegenprobe
  L3 Mensch      - Skill 'cable-statics' per Human-Gate freigegeben
"""
from __future__ import annotations

import json
import math

from . import skills
from .db import conn

GOLDEN_SKILL = "cable-statics"


def cable(q: float, span: float, sag: float) -> dict:
    """Parabelseil, Gleichlast q [kN/m], Spannweite L [m], Durchhang f [m]."""
    if min(q, span, sag) <= 0:
        raise ValueError("q, L, f müssen > 0 sein")
    h = q * span**2 / (8 * sag)                      # Horizontalzug
    v = q * span / 2                                 # Auflagerkraft vertikal
    t = math.hypot(h, v)                             # max. Seilkraft
    t_alt = h * math.sqrt(1 + (4 * sag / span) ** 2)  # Gegenprobe (V/H = 4f/L)
    return {"H_kN": h, "V_kN": v, "Tmax_kN": t, "Tmax_crosscheck_kN": t_alt,
            "consistent": math.isclose(t, t_alt, rel_tol=1e-9)}


def seed_golden() -> bool:
    """Legt Objekte/Relationen an und verknüpft sie mit dem Parabel-Chunk (falls indexiert)."""
    with conn() as c:
        row = c.execute(
            """SELECT ch.chunk_id FROM chunks ch JOIN sources s ON s.source_id=ch.source_id
               WHERE s.path LIKE '%seilstatik.md' AND ch.heading LIKE '%Parabel%' LIMIT 1"""
        ).fetchone()
        c.execute("INSERT OR IGNORE INTO objects VALUES('seil_1','Tragseil','Parabelseil Golden-Fall',?)",
                  (json.dumps({"q": 2.0, "L": 100.0, "f": 10.0}),))
        c.execute("INSERT OR IGNORE INTO objects VALUES('formel_parabel','Formel','H = q L^2 / (8 f)','{}')")
        c.execute("INSERT OR IGNORE INTO relations VALUES('seil_1','governed_by','formel_parabel')")
        if not row:
            return False
        c.execute("INSERT OR IGNORE INTO evidence_join VALUES('formel_parabel',?,1)", (row["chunk_id"],))
    return True


def golden(q: float = 2.0, span: float = 100.0, sag: float = 10.0) -> dict:
    seed_golden()
    calc = cable(q, span, sag)
    with conn() as c:
        ev = [dict(r) for r in c.execute(
            """SELECT e.chunk_id, ch.heading, s.path FROM evidence_join e
               JOIN chunks ch ON ch.chunk_id=e.chunk_id JOIN sources s ON s.source_id=ch.source_id
               WHERE e.object_id='formel_parabel'""")]
    levels = {"L1_quelle": bool(ev), "L2_berechnung": calc["consistent"],
              "L3_mensch": skills.is_usable(GOLDEN_SKILL)}
    return {"result": calc, "evidence": ev, "levels": levels, "verified": all(levels.values())}
