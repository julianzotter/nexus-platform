"""Build a standalone HTML metadata navigator from an existing local database."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from ctarchive.core import ArchiveStore
from ctarchive.graph import classify_record, graph_summary


def safe_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build(db: Path, output: Path, *, preview_records: int | None = None):
    static = Path(__file__).parent / "ctarchive" / "static"
    with ArchiveStore(db, readonly=True) as store:
        stats = store.get_statistics()
        records = []
        for offset in range(0, stats["records"], 100):
            for record in store.search_articles(limit=100, offset=offset)["items"]:
                # Snippets may contain extracted magazine text. Do not embed them.
                fields = ("article_id", "publisher_article_id", "record_type", "title", "subtitle",
                          "year", "issue", "issue_title", "authors", "section", "tags", "pages_printed",
                          "pdf_start", "pdf_end", "read_url", "pdf_url", "nexus_selected")
                row = {key: record.get(key) for key in fields}
                row["local_has_text"] = record.get("has_fulltext", False)
                row["has_fulltext"] = False
                row["extraction_status"] = "metadata_only"
                row["snippet"] = ""
                row["source_file"] = record.get("source_file")
                row["domain_ids"] = [match["domain_id"] for match in classify_record(record)]
                row["provenance"] = {key: record.get("provenance", {}).get(key) for key in
                                     ("pdf_source_sha256", "source_row_index", "empty_title")
                                     if record.get("provenance", {}).get(key) is not None}
                records.append(row)
        if preview_records:
            records = [r for r in records if r.get("nexus_selected")][:preview_records]
        graph = graph_summary(store, max_articles=min(preview_records, 20) if preview_records else 120)
        snapshot = {"snapshot_version": "1", "as_of": datetime.now(timezone.utc).isoformat(),
                    "records": records, "stats": stats, "issues": store.list_issues(), "graph": graph,
                    "scope": "Metadata snapshot. Full text and MCP require the separately started local runtime."}
    styles = (static / "dashboard.css").read_text(encoding="utf-8")
    orbit = (static / "orbit-graph.js").read_text(encoding="utf-8")
    dashboard = (static / "dashboard.js").read_text(encoding="utf-8")
    orbit = re.sub(r"^export\s+", "", orbit, flags=re.MULTILINE)
    dashboard = re.sub(r'^import\s+\{OrbitGraph\}\s+from\s+["\']\./orbit-graph\.js["\'];?\s*', "", dashboard, count=1)
    dashboard = re.sub(r"^export\s+", "", dashboard, flags=re.MULTILINE)
    code = "window.NEXUS_DASHBOARD_CSS=" + safe_json(styles) + ";\n" + orbit + "\n" + dashboard
    code = re.sub(r"</script", r"<\\/script", code, flags=re.IGNORECASE)
    html = ("<!doctype html>\n<html lang=\"de\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta name=\"referrer\" content=\"no-referrer\">"
            "<title>NEXUS Knowledge Hub · c’t</title>"
            "<style>html,body{margin:0;min-height:100%;background:#0b111c}*{box-sizing:border-box}</style>"
            "</head><body><ct-dashboard></ct-dashboard>"
            '<script id="nexus-snapshot" type="application/json">' + safe_json(snapshot) + "</script>"
            '<script type="module">' + code + "</script></body></html>\n")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    return {"file": output.name, "bytes": output.stat().st_size, "metadata_records": len(records),
            "embedded_fulltexts": 0, "graph_nodes": len(graph["nodes"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("data/ct.sqlite"))
    parser.add_argument("--out", type=Path, default=Path("artifacts/NEXUS_CT_Knowledge_Hub.html"))
    parser.add_argument("--preview-records", type=int, help="Limit a separate UI test fixture; do not use for the full delivery")
    args = parser.parse_args()
    print(json.dumps(build(args.db, args.out, preview_records=args.preview_records), ensure_ascii=False))
