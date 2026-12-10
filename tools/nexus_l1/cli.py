"""CLI: python -m tools.nexus_l1.cli {ingest|query|check} ...  Exit codes: 0 ok, 2 BLOCK, 11 governance, 12 format, 13 quality/OCR."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .gate import Package, check_claim
from .pipeline import GovernanceError, ingest
from .preparse import QualityError, UnsupportedFormat


def _args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="nexus-l1")
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ingest")
    i.add_argument("src", type=Path); i.add_argument("--doc-id", required=True)
    i.add_argument("--out", type=Path, default=Path("data/packages"))
    i.add_argument("--classification", default="unknown"); i.add_argument("--decision", type=Path)
    i.add_argument("--informative-annex", action="append", default=[])
    q = sub.add_parser("query"); q.add_argument("pkg", type=Path); q.add_argument("text"); q.add_argument("-k", type=int, default=5)
    c = sub.add_parser("check"); c.add_argument("pkg", type=Path); c.add_argument("claim")
    c.add_argument("--cite", action="append", default=[]); c.add_argument("--informative", action="store_true")
    c.add_argument("--target", default="local_processing")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    a = _args(argv)
    try:
        if a.cmd == "ingest":
            print(ingest(a.src, a.doc_id, a.out, a.classification, a.decision, tuple(a.informative_annex)))
            return 0
        pkg = Package(a.pkg)
        if a.cmd == "query":
            print(json.dumps(pkg.retrieve(a.text, a.k), ensure_ascii=False, indent=2))
            return 0
        d = check_claim(pkg, a.claim, a.cite, not a.informative, a.target)
        print(json.dumps(d.__dict__, ensure_ascii=False, indent=2))
        return 0 if d.status == "PASS" else 2
    except GovernanceError as e:
        print(f"GOVERNANCE: {e}", file=sys.stderr); return 11
    except UnsupportedFormat as e:
        print(f"FORMAT: {e}", file=sys.stderr); return 12
    except QualityError as e:
        print(f"QUALITY: {e}", file=sys.stderr); return 13


if __name__ == "__main__":
    # Windows pipes may default to a legacy code page. Keep library callers' streams intact.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
