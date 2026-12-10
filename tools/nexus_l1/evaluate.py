"""Gold-set evaluator for NEXUS L1 packages: Recall@k and MRR on section level.

Gold rows (JSONL): {"id", "doc_id", "query", "expected_section"}.
A hit is a retrieved clause whose section equals the expected section or lies
below it (prefix + "." or "("). Only question + clause IDs are stored, never norm text.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .common import emit_json, utf8_stdio
from .gate import Package


def section_of(clause_id: str) -> str:
    """'DOC#6.2.2(1):eq(6.2)' -> '6.2.2'."""
    tail = clause_id.split("#", 1)[-1]
    return tail.split(":", 1)[0].split("(", 1)[0]


def is_hit(section: str, expected: str) -> bool:
    return section == expected or section.startswith(expected + ".")


def evaluate(pkg: Package, gold: list[dict[str, Any]], k: int = 5) -> dict[str, Any]:
    rows, rr = [], 0.0
    for g in gold:
        hits = pkg.retrieve(g["query"], k=k)
        ranks = [i for i, h in enumerate(hits, 1) if is_hit(section_of(h["clause_id"]), g["expected_section"])]
        rank = ranks[0] if ranks else None
        rr += 1.0 / rank if rank else 0.0
        rows.append({"id": g["id"], "expected": g["expected_section"], "rank": rank,
                     "top": [h["clause_id"] for h in hits]})
    n = len(gold) or 1
    found = sum(1 for r in rows if r["rank"])
    return {"doc_id": pkg.manifest.get("doc_id") or (gold[0]["doc_id"] if gold else None),
            "root_hash": pkg.manifest.get("root_hash"), "k": k, "n": len(gold),
            "recall_at_k": round(found / n, 4), "mrr": round(rr / n, 4), "rows": rows}


def load_gold(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="nexus-l1-eval")
    ap.add_argument("pkg", type=Path)
    ap.add_argument("gold", type=Path)
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--min-recall", type=float, default=0.0, help="exit 2 if recall@k is below")
    ap.add_argument("--json-out", type=Path)
    utf8_stdio()
    a = ap.parse_args(argv)
    res = evaluate(Package(a.pkg), load_gold(a.gold), a.k)
    emit_json(res, a.json_out)
    return 2 if res["recall_at_k"] < a.min_recall else 0


if __name__ == "__main__":
    raise SystemExit(main())
