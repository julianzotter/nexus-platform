"""Stage 4 - INDEX: clause-ID index + BM25 inverted index, written as hash-stable package."""
from __future__ import annotations

import json
import math
import os
import shutil
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

from .common import Clause, canonical_json, sha256_text, tokenize
from .integrity import load_verified

BM25_K1, BM25_B = 1.5, 0.75


def build_bm25(clauses: list[Clause]) -> dict[str, Any]:
    """Postings: token -> [[clause_id, tf], ...]; deterministic order."""
    docs = {c.clause_id: tokenize(c.text + " " + " ".join(c.heading_path[-1:])) for c in clauses}
    # A page of one table is one statistical document. Keep term frequencies
    # and evidence local to each fragment so an adjacent row cannot supply a value.
    groups = {}
    for c in clauses:
        sheet = c.kind == "table" and c.section == "TABLES"
        group = c.clause_id.partition(":part")[0] if sheet else c.clause_id
        groups[c.clause_id] = (group, c.anchor["page"])
    pages: dict[tuple[str, int], list[str]] = {}
    for cid, tokens in docs.items():
        pages.setdefault(groups[cid], []).extend(tokens)
    df: Counter[str] = Counter()
    for toks in pages.values():
        df.update(set(toks))
    postings: dict[str, list[list[Any]]] = {}
    for cid in sorted(docs):
        for tok, tf in sorted(Counter(docs[cid]).items()):
            postings.setdefault(tok, []).append([cid, tf])
    n = len(pages)
    return {
        "n": n,
        "avgdl": (sum(len(t) for t in pages.values()) / n) if n else 0.0,
        "dl": {cid: len(pages[groups[cid]]) for cid in sorted(docs)},
        "idf": {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in sorted(df.items())},
        "postings": dict(sorted(postings.items())),
    }


def _jsonl(rows: list[dict[str, Any]]) -> str:
    return "".join(canonical_json(r) + "\n" for r in rows)


def package_files(clauses: list[Clause], meta: dict[str, Any]) -> dict[str, str]:
    """Return filename -> content; manifest carries per-file hashes and root_hash."""
    files = {
        "clauses.jsonl": _jsonl([c.to_dict() for c in clauses]),
        "clause_index.json": canonical_json({c.clause_id: {"kind": c.kind, "anchor": c.anchor,
                                             "heading_path": c.heading_path} for c in clauses}),
        "bm25.json": canonical_json(build_bm25(clauses)),
    }
    hashes = {k: sha256_text(v) for k, v in sorted(files.items())}
    root = sha256_text(canonical_json({"files": hashes, "meta": meta}))
    files["manifest.json"] = canonical_json({**meta, "files": hashes, "root_hash": root,
                                             "counts": dict(Counter(c.kind for c in clauses))})
    return files


def write_package(files: dict[str, str], out_dir: Path) -> Path:
    """Atomic write: temp dir then rename to pkg-<root[:16]>; no partial packages."""
    root = json.loads(files["manifest.json"])["root_hash"]
    target = out_dir / f"pkg-{root[:16]}"
    out_dir.mkdir(parents=True, exist_ok=True)
    if target.exists():
        load_verified(target, root)                    # reuse only if the stored content is intact
        return target
    tmp = Path(tempfile.mkdtemp(prefix=".tmp-", dir=out_dir))
    try:
        for name, content in files.items():
            (tmp / name).write_bytes(content.encode("utf-8"))     # LF on every platform, as hashed
        os.replace(tmp, target)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return target
