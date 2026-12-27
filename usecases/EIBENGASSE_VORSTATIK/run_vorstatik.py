"""CLI: rechnet Bpl I + L1 und schreibt results.json (dashboard-importierbar, deterministisch).

Aufruf aus dem Repo-Root:  python -m usecases.EIBENGASSE_VORSTATIK.run_vorstatik [out.json]
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from .vorstatik import bpl_i, bpl_l1
from .vorstatik.inputs import BPL_I, BPL_L1, SITE


def _clean(obj: object) -> object:
    """numpy -> Python, Floats auf 4 Stellen (stabile Hashes)."""
    if isinstance(obj, dict):
        return {str(k): _clean(x) for k, x in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(x) for x in obj]
    if isinstance(obj, (np.floating, float)):
        return round(float(obj), 4)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    return obj


def build() -> dict:
    return _clean({
        "schema": "nexus.vorstatik.results/v0.1",
        "status": "PROTOTYP - Vorbemessung, nicht pruefstatisch freigegeben",
        "inputs": {"site": SITE, "bpl_i": BPL_I, "bpl_l1": BPL_L1},
        "bpl_i": bpl_i.run(),
        "bpl_l1": bpl_l1.run(),
    })


def main(argv: list[str]) -> int:
    out = Path(argv[1]) if len(argv) > 1 else Path(__file__).with_name("results.json")
    text = json.dumps(build(), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    out.write_text(text, encoding="utf-8")
    print(out, hashlib.sha256(text.encode()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
