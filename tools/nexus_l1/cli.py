"""CLI: python -m tools.nexus_l1.cli {ingest|query|check} ...  Exit codes: 0 ok/PASS, 2 BLOCK, REVIEW_REQUIRED or package integrity, 11 governance, 12 format, 13 quality/OCR.

Output is always UTF-8 (console, redirect, pipe); --json-out writes a UTF-8 file without relying on the shell."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from .common import emit_json, utf8_stdio
from .gate import Decision, Package, PackageIntegrityError, check_claim
from .pipeline import GovernanceError, ingest
from .ocr import OcrUnavailable
from .preparse import QualityError, UnsupportedFormat


def _args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="nexus-l1")
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ingest")
    i.add_argument("src", type=Path); i.add_argument("--doc-id", required=True)
    i.add_argument("--out", type=Path, default=Path("data/packages"))
    i.add_argument("--classification", default="unknown"); i.add_argument("--decision", type=Path)
    i.add_argument("--informative-annex", action="append", default=[])
    i.add_argument("--ocr", action="store_true", help="PDF via pdftoppm + Tesseract (font-encoded sources)")
    q = sub.add_parser("query"); q.add_argument("pkg", type=Path); q.add_argument("text"); q.add_argument("-k", type=int, default=5)
    q.add_argument("--json-out", type=Path)
    c = sub.add_parser("check"); c.add_argument("pkg", type=Path); c.add_argument("claim")
    c.add_argument("--json-out", type=Path)
    c.add_argument("--cite", action="append", default=[]); c.add_argument("--informative", action="store_true")
    c.add_argument("--target", default="local_processing")
    c.add_argument("--notice-log", type=Path, help="JSONL file for notices (default: gate-notices.jsonl next to the package)")
    for s in (q, c):
        s.add_argument("--root", help="expected root_hash from a trusted register")
    return p.parse_args(argv)


def _notify(a: argparse.Namespace, d: Decision) -> None:
    """Report and log every decision with a reason or warning. A failing log never stops the run."""
    if not (d.warnings or d.reasons):
        return
    for text in d.warnings:
        print(f"HINWEIS: {text} | {', '.join(a.cite)}", file=sys.stderr)
    record = {"ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "package": a.pkg.name, "claim": a.claim,
              "cited": a.cite, "status": d.status, "reasons": d.reasons, "warnings": d.warnings}
    path = a.notice_log or a.pkg.parent / "gate-notices.jsonl"
    try:
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError as e:
        print(f"HINWEIS: Protokoll nicht geschrieben ({type(e).__name__})", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    utf8_stdio()
    a = _args(argv)
    try:
        if a.cmd == "ingest":
            print(ingest(a.src, a.doc_id, a.out, a.classification, a.decision, tuple(a.informative_annex), a.ocr))
            return 0
        pkg = Package(a.pkg, a.root)
        if a.cmd == "query":
            emit_json(pkg.retrieve(a.text, a.k), a.json_out)
            return 0
        d = check_claim(pkg, a.claim, a.cite, not a.informative, a.target)
        emit_json(d.__dict__, a.json_out)
        _notify(a, d)
        return 0 if d.status == "PASS" else 2
    except PackageIntegrityError as e:
        print(f"BLOCK: {e}", file=sys.stderr); return 2
    except GovernanceError as e:
        print(f"GOVERNANCE: {e}", file=sys.stderr); return 11
    except UnsupportedFormat as e:
        print(f"FORMAT: {e}", file=sys.stderr); return 12
    except (QualityError, OcrUnavailable) as e:
        print(f"QUALITY: {e}", file=sys.stderr); return 13


if __name__ == "__main__":
    # Windows pipes may default to a legacy code page. Keep library callers' streams intact.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
