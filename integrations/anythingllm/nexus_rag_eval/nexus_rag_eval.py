"""NEXUS RAG-Eval fuer AnythingLLM: hit@k und MRR ueber /workspace/{slug}/vector-search (ohne LLM).

Report 0282 §7.7, Test T-A8. Nur lesend gegen die Instanz. Stdlib only.
Gold-Datei (JSONL): {"q": "...", "expected_source_id": "..."}; Negativfaelle: "expected_source_id": null.
Quellenmarke: Dokument-title = "source_id|revision" (T-A9).

Aufruf:
  set ANYTHINGLLM_API_KEY=...   (nie in Drive/WORK)
  python nexus_rag_eval.py --gold gold.jsonl --slug nexus-aec-cad --k 5 --out eval.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Callable

DEFAULT_BASE = "http://127.0.0.1:3001/api/v1"
SearchFn = Callable[[str, int], list[dict]]


def make_search(base: str, slug: str, key: str, timeout: float = 30.0) -> SearchFn:
    """Liefert search(query, k) -> results[] der AnythingLLM-Developer-API."""
    def search(query: str, k: int) -> list[dict]:
        body = json.dumps({"query": query, "topN": k}).encode("utf-8")
        req = urllib.request.Request(
            f"{base.rstrip('/')}/workspace/{slug}/vector-search", data=body, method="POST",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return list(json.load(resp).get("results", []))
    return search


def source_id(hit: dict) -> str:
    """'source_id|revision' aus metadata.title (Fallback: title am Treffer)."""
    meta = hit.get("metadata") or {}
    title = str(meta.get("title") or hit.get("title") or "")
    return title.split("|", 1)[0].strip()


def load_gold(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for i, row in enumerate(rows, 1):
        if "q" not in row or "expected_source_id" not in row:
            raise ValueError(f"gold line {i}: needs 'q' and 'expected_source_id'")
    return rows


def evaluate(rows: list[dict], search: SearchFn, k: int = 5, min_score: float | None = None) -> dict:
    """Positiv: hit@k, MRR. Negativ (expected None): Enthaltung = kein Treffer >= min_score."""
    pos = [r for r in rows if r["expected_source_id"] is not None]
    neg = [r for r in rows if r["expected_source_id"] is None]
    hits, rr, detail = 0, 0.0, []
    for row in pos:
        ids = [source_id(h) for h in search(row["q"], k)][:k]
        rank = ids.index(row["expected_source_id"]) + 1 if row["expected_source_id"] in ids else None
        hits += rank is not None
        rr += 1.0 / rank if rank else 0.0
        detail.append({"q": row["q"], "expected": row["expected_source_id"], "got": ids, "rank": rank})
    abstain = 0
    for row in neg:
        scores = [float(h.get("score", 0.0)) for h in search(row["q"], k)]
        ok = not scores or (min_score is not None and max(scores) < min_score)
        abstain += ok
        detail.append({"q": row["q"], "expected": None, "max_score": max(scores) if scores else None, "abstain": ok})
    return {"k": k, "n_pos": len(pos), "n_neg": len(neg),
            "hit_at_k": hits / len(pos) if pos else None, "mrr": rr / len(pos) if pos else None,
            "abstain_rate": abstain / len(neg) if neg else None, "min_score": min_score, "detail": detail}


def verdict(res: dict, hit_min: float = 0.8, abstain_min: float = 0.9) -> str:
    """T-A8/T-B5: PASS nur wenn alle gemessenen Kennzahlen Schwellen erreichen."""
    checks = [res["hit_at_k"] is None or res["hit_at_k"] >= hit_min,
              res["abstain_rate"] is None or res["abstain_rate"] >= abstain_min]
    if res["hit_at_k"] is None and res["abstain_rate"] is None:
        return "NOT_RUN"
    return "PASS" if all(checks) else "FAIL"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gold", type=Path, required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--min-score", type=float, default=None)
    ap.add_argument("--base", default=os.environ.get("ANYTHINGLLM_BASE", DEFAULT_BASE))
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args(argv)
    key = os.environ.get("ANYTHINGLLM_API_KEY")
    if not key:
        print("ANYTHINGLLM_API_KEY fehlt (Umgebungsvariable, nie in Drive/WORK)", file=sys.stderr)
        return 2
    res = evaluate(load_gold(a.gold), make_search(a.base, a.slug, key), a.k, a.min_score)
    res["verdict"] = verdict(res)
    res["gold_sha256"] = hashlib.sha256(a.gold.read_bytes()).hexdigest()
    text = json.dumps(res, ensure_ascii=False, indent=2)
    if a.out:
        a.out.write_text(text, encoding="utf-8")
        print(f"{res['verdict']} hit@{a.k}={res['hit_at_k']} abstain={res['abstain_rate']} -> {a.out} "
              f"sha256={hashlib.sha256(text.encode('utf-8')).hexdigest()}")
    else:
        print(text)
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
