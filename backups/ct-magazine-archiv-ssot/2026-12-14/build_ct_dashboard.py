#!/usr/bin/env python3
"""Build the offline c't knowledge navigator from reviewed, read-only indexes."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
DEFAULT_SOURCE = ROOT.parent / "ct_analysis" / "dossier_data.json"
DEFAULT_EXTRA = ROOT.parent / "ct_analysis" / "issue26_dashboard.json"


def public_text(value: Any) -> str:
    """Keep public bibliography text; omit internal provider/path locators."""
    if value is None:
        return ""
    text = str(value)
    text = re.sub(r"https?://(?:drive|docs)\.google\.com/\S+", "[interner Quellenverweis]", text)
    text = re.sub(r"gdrive:[A-Za-z0-9_-]+", "[interner Quellenverweis]", text)
    text = re.sub(r"(?<![A-Za-z])[A-Za-z]:[\\/][^\n;]*", "[lokaler Quellenpfad]", text)
    return text.strip()


def safe_url(value: Any) -> str:
    """Only permit the publisher's documented public web domains."""
    text = str(value or "").strip()
    if not text:
        return ""
    parsed = urlparse(text)
    allowed = {"heise.de", "www.heise.de", "ct.de", "www.ct.de", "ftp.heise.de"}
    if parsed.scheme != "https" or parsed.hostname not in allowed:
        raise ValueError(f"Unsupported public article URL: {text[:100]}")
    if parsed.username or parsed.password:
        raise ValueError("Credentials must not be embedded in URLs")
    return text


def string_urls(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, list):
        candidates = [v.get("url", "") if isinstance(v, dict) else v for v in value]
    else:
        candidates = re.findall(r"https://[^\s;]+", str(value))
    return list(dict.fromkeys(safe_url(url) for url in candidates if url))


def topic_for(cluster: str) -> str:
    """Editorial navigation layer; original cluster stays visible in details."""
    key = cluster.casefold()
    if any(token in key for token in ("dashboard", "observability")):
        return "Dashboards & Daten"
    if any(token in key for token in ("security", "governance", "secrets", "evaluation", "quality")):
        return "Sicherheit & Qualität"
    if any(token in key for token in ("rag", "knowledge", "search", "grounding")):
        return "Wissen & RAG"
    if any(token in key for token in ("local", "lokale", "models", "modelle", "frontier", "hardware")):
        return "Modelle & lokale KI"
    if any(token in key for token in ("algorithm", "human", "quanten", "quantum")):
        return "Methoden & Einordnung"
    if any(token in key for token in ("engineering", "coding", "workspace")):
        return "AI Engineering"
    if any(token in key for token in ("mcp", "agent", "prompt")):
        return "MCP & Agenten"
    if any(token in key for token in ("container", "workflow automation", "infrastructure", "runtime")):
        return "Betrieb & Infrastruktur"
    return "AI Engineering"


def normalize_record(raw: dict[str, Any], is_extra: bool) -> dict[str, Any]:
    issue = raw.get("issue_no")
    if not issue:
        match = re.search(r"(\d{1,2})/2026", str(raw.get("issue", "")))
        issue = int(match[1]) if match else (26 if is_extra else 0)
    issue = int(issue)
    if not 1 <= issue <= 26:
        raise ValueError(f"Invalid issue: {issue}")
    title = public_text(raw.get("title"))
    identity = raw.get("dossier_id") or raw.get("record_id") or raw.get("id")
    if not identity and is_extra:
        identity = "H26-" + hashlib.sha256(title.encode()).hexdigest()[:8]
    if not title or not identity:
        raise ValueError("Every record needs a title and stable local ID")
    priority = str(raw.get("dossier_priority") or raw.get("priority") or "P2")
    if priority not in {"P0", "P1", "P2", "P3"}:
        raise ValueError(f"Invalid editorial priority: {priority}")
    cluster = public_text(raw.get("cluster") or raw.get("topic") or "AI Engineering")
    fields = ["page", "subtitle", "author", "html_id", "article_id", "keywords", "coverage_note",
              "nexus_usecase", "technical_fundstelle", "source_refs", "evidence_basis",
              "priority_xlsx", "priority_md", "priority_catalog", "url_status", "evidence"]
    result: dict[str, Any] = {field: public_text(raw.get(field)) for field in fields}
    result.update({"id": str(identity), "title": title, "issue_no": issue,
                   "priority": priority, "cluster": cluster, "topic": topic_for(cluster),
                   "extra": is_extra, "rank": int(raw["rank"] if raw.get("rank") is not None else 200)})
    result["article_url"] = safe_url(raw.get("original_article_url") or raw.get("article_url"))
    result["issue_url"] = f"https://www.heise.de/select/ct/2026/{issue}"
    result["shortlinks"] = string_urls(raw.get("shortlinks") or raw.get("ct_de_shortlinks"))
    result["landing_urls"] = string_urls(raw.get("softlink_landing_urls") or raw.get("landing_urls"))
    result["shortlink_status"] = public_text(raw.get("shortlink_status")) or "In der Quelle dokumentiert; Redirect nicht geprüft"
    result["landing_status"] = public_text(raw.get("landing_status")) or "Schema-Kandidat aus dem Index; Redirect nicht geprüft"
    result["url_status_code"] = result["url_status"]
    if result["url_status"] == "EXISTING_SSOT_OBSERVATION":
        result["url_status"] = "Im SSOT-Katalog belegt; hier nicht live geprüft"
    result["url_status"] = result["url_status"] or "KANDIDAT; NICHT LIVE GEPRÜFT"
    result["evidence"] = result["evidence"] or "QUELLENINDEX"
    result["technical_fundstelle"] = result["technical_fundstelle"] or public_text(raw.get("summary"))
    result["source_refs"] = result["source_refs"] or public_text(raw.get("source_locator"))
    return result


def source_metadata(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"name": public_text(source.get("name") or source.get("file_name")),
             "label": public_text(source.get("label")),
             "sha256": public_text(source.get("sha256")),
             "bytes": source.get("bytes", source.get("size_bytes"))}
            for source in sources]


def build_payload(source_path: Path, extra_path: Path, snapshot: str) -> dict[str, Any]:
    source = json.loads(source_path.read_text(encoding="utf-8"))
    base = [normalize_record(raw, False) for raw in source["records"]]
    expected = {f"N{i:03}" for i in range(1, 80)}
    if {record["id"] for record in base} != expected:
        raise ValueError("The 79 reviewed dossier identities N001-N079 must remain intact")
    extra: list[dict[str, Any]] = []
    sources = source_metadata(source.get("sources", []))
    if extra_path.exists():
        document = json.loads(extra_path.read_text(encoding="utf-8"))
        raw_extra = document if isinstance(document, list) else document.get("records", [])
        extra = [normalize_record(raw, True) for raw in raw_extra]
        if isinstance(document, dict):
            sources += source_metadata(document.get("sources", []))
    records = base + extra
    if len(records) != len({record["id"] for record in records}):
        raise ValueError("Duplicate stable identity in additive source")
    return {"snapshot": snapshot, "base_count": len(base), "extra_count": len(extra),
            "sources": sources, "records": records,
            "year_url": "https://www.heise.de/select/ct/2026",
            "issue_urls": [f"https://www.heise.de/select/ct/2026/{n}" for n in range(1, 27)]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--extra", type=Path, default=DEFAULT_EXTRA)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "index.html")
    parser.add_argument("--snapshot", default="14.12.2026")
    args = parser.parse_args()
    payload = build_payload(args.source, args.extra, args.snapshot)
    embedded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    embedded = embedded.replace("<", "\\u003c").replace("&", "\\u0026")
    html = HTML_TEMPLATE.replace("__CATALOG_JSON__", embedded)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    print(json.dumps({"output": str(args.output.resolve()),
                      "base_count": payload["base_count"], "extra_count": payload["extra_count"],
                      "records": len(payload["records"]),
                      "bytes": args.output.stat().st_size,
                      "sha256": hashlib.sha256(args.output.read_bytes()).hexdigest()}))


HTML_TEMPLATE = r'''<!doctype html>
<html lang="de" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="Offline-Wissensnavigator für kuratierte c't-Artikel: NEXUS AI, Themen, Heftnummern, Fundstellen und Kurzlinks.">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>c't Wissensnavigator · NEXUS AI</title>
<style>
:root{font-family:Inter,ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:16px;color-scheme:light;--bg:#f4f6fa;--surface:#fff;--surface2:#eef2f7;--ink:#172a3d;--muted:#516579;--line:#d6e0e9;--brand:#08676c;--brand-dark:#064c50;--brand-soft:#e0f2f0;--accent:#ce5619;--amber:#795008;--amber-bg:#fff5da;--shadow:0 12px 40px #19344c12;--focus:#0a8e97;--radius:15px}
html[data-theme="dark"]{color-scheme:dark;--bg:#111a25;--surface:#182432;--surface2:#1f3041;--ink:#edf4fc;--muted:#b3c4d5;--line:#35485d;--brand:#83d9d3;--brand-dark:#b0eee9;--brand-soft:#173d42;--accent:#ffaf7c;--amber:#f4d184;--amber-bg:#342d1e;--shadow:0 16px 44px #0003;--focus:#8be3dc}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);line-height:1.55}button,input,select{font:inherit}button,a,input,select,summary{-webkit-tap-highlight-color:transparent}a{color:var(--brand);text-underline-offset:3px}a:hover{color:var(--brand-dark)}button{cursor:pointer}button:disabled{cursor:default;opacity:.5}button,input,select{border:1px solid var(--line);border-radius:8px}button{color:var(--ink);background:var(--surface)}button:hover:not(:disabled){background:var(--surface2)}:focus-visible{outline:3px solid var(--focus);outline-offset:3px}button:focus:not(:focus-visible){outline:none}[hidden]{display:none!important}.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap}.skip{position:fixed;left:1rem;top:-6rem;z-index:90;background:var(--surface);padding:.6rem 1rem}.skip:focus{top:1rem}.shell{display:grid;grid-template-columns:264px minmax(0,1fr);min-height:100vh}.side{position:sticky;top:0;height:100vh;padding:25px 18px 22px;background:var(--surface);border-right:1px solid var(--line);display:flex;flex-direction:column;gap:25px;overflow:auto}.brand{display:flex;align-items:center;gap:11px;padding:0 9px}.brandmark{display:grid;grid-template-columns:repeat(2,7px);gap:4px;padding:11px;border-radius:11px;background:var(--brand);flex:0 0 auto}.brandmark span{width:7px;height:7px;background:var(--surface);border-radius:1px}.brand strong{font-size:1.1rem;letter-spacing:-.02em;display:block}.brand small{display:block;color:var(--muted);font-size:.875rem;letter-spacing:.08em}.side-label{margin:0 10px 9px;color:var(--muted);font-size:.875rem;font-weight:650}.facet{display:flex;align-items:center;justify-content:space-between;gap:7px;width:100%;border:0;border-radius:8px;padding:9px 10px;font-size:.875rem;text-align:left;background:transparent}.facet .count{font-variant-numeric:tabular-nums;min-width:24px;text-align:right;color:var(--muted);font-size:.8125rem}.facet[aria-pressed="true"]{background:var(--brand-soft);color:var(--brand);font-weight:650}.facet[aria-pressed="true"] .count{color:var(--brand)}.priority-facets{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;padding:0 7px}.priority-facets .facet{justify-content:center;flex-direction:column;gap:0;border:1px solid var(--line)}.priority-facets .count{font-weight:400;text-align:center}.side-bottom{margin-top:auto;padding:16px 9px 0;border-top:1px solid var(--line);color:var(--muted);font-size:.875rem}.side-bottom p{margin:0 0 .45rem}.topbar{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:20px 36px;background:var(--surface);border-bottom:1px solid var(--line)}.crumb{font-size:.875rem;color:var(--muted)}.crumb strong{color:var(--ink)}.top-actions{display:flex;align-items:center;gap:10px}.offline{font-size:.875rem;background:var(--brand-soft);color:var(--brand);border-radius:30px;padding:4px 11px;font-weight:600}.icon-btn{padding:7px 12px;min-height:38px;font-size:.875rem}.menu-button{display:none}.main{max-width:1512px;margin:0 auto;padding:32px 36px 36px}.eyebrow{margin:0 0 7px;font-size:.875rem;text-transform:uppercase;letter-spacing:.12em;color:var(--brand);font-weight:700}h1{font-size:clamp(1.7rem,2.4vw,2.65rem);letter-spacing:-.04em;line-height:1.15;margin:0 0 12px;font-weight:720}h2{font-size:1.35rem;line-height:1.25;letter-spacing:-.02em}h3{font-size:1.1rem;line-height:1.35}.intro{color:var(--muted);max-width:780px;margin:0;font-size:1rem}.hero{display:flex;justify-content:space-between;align-items:flex-start;gap:22px;margin-bottom:23px}.snapshot{font-size:.875rem;white-space:nowrap;color:var(--muted);padding-top:7px}.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:13px;margin:24px 0 18px}.stat{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:17px 20px;text-align:left;display:flex;align-items:center;justify-content:space-between;gap:14px;min-height:89px}.stat strong{font-size:1.85rem;line-height:1;font-weight:730;font-variant-numeric:tabular-nums;letter-spacing:-.04em}.stat span{font-size:.875rem;color:var(--muted);display:block}.stat small{font-size:.8125rem;color:var(--muted);display:block}.stat.primary{border-left:4px solid var(--brand)}.scope{padding:13px 16px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--muted);font-size:.875rem;margin:0 0 24px}.scope strong{color:var(--ink)}.views{display:flex;align-items:center;justify-content:space-between;gap:14px;border-bottom:1px solid var(--line);margin:0 0 21px}.view-tabs{display:flex;gap:23px}.view-tabs button{border:0;border-radius:0;background:none;padding:0 1px 12px;color:var(--muted);font-size:1rem;font-weight:620;border-bottom:3px solid transparent}.view-tabs button[aria-pressed="true"]{color:var(--brand);border-bottom-color:var(--brand)}.view-tabs button:hover{background:none;color:var(--brand)}.year-link{font-size:.875rem;margin-bottom:10px}.search-wrap{position:relative;display:flex;align-items:center}.search-icon{position:absolute;left:17px;color:var(--muted);width:20px;height:20px;pointer-events:none}.search-wrap input{width:100%;min-height:54px;padding:12px 70px 12px 47px;background:var(--surface);color:var(--ink);border-radius:11px;border-color:var(--line);font-size:1rem}.search-key{position:absolute;right:16px;font-family:inherit;font-size:.875rem;border:1px solid var(--line);background:var(--surface2);color:var(--muted);padding:0 7px;border-radius:5px}.search-label{display:block;font-size:.875rem;font-weight:600;margin-bottom:6px}.control-row{display:flex;align-items:end;gap:12px;flex-wrap:wrap;margin:15px 0}.control{display:flex;flex-direction:column;gap:5px}.control label{font-size:.875rem;color:var(--muted)}select{appearance:none;min-height:42px;padding:8px 36px 8px 11px;background-color:var(--surface);color:var(--ink);background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath d='M3 4.5 6 7.5 9 4.5' fill='none' stroke='%23748b9c' stroke-width='1.5'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 12px center;font-size:.875rem;max-width:100%}.control-sort{margin-left:auto}.toggle{min-height:42px;padding:8px 13px;font-size:.875rem;display:flex;align-items:center;gap:6px}.toggle[aria-pressed="true"]{background:var(--brand-soft);color:var(--brand);border-color:var(--brand)}.star{width:17px;height:17px;flex:0 0 auto}.filter-status{display:flex;justify-content:space-between;align-items:center;gap:12px;font-size:.875rem;color:var(--muted);margin:18px 0 12px}.filter-status strong{color:var(--ink);font-weight:650}.filter-meta{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.text-btn{padding:0;border:0;background:none;color:var(--brand);font-size:.875rem;text-decoration:underline;text-underline-offset:3px}.text-btn:hover{background:none!important;color:var(--brand-dark)}.active-filters{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:12px}.filter-chip{border-radius:25px;font-size:.8125rem;padding:4px 10px;background:var(--brand-soft);border-color:var(--brand);color:var(--brand)}.result-list{padding:0;margin:0;list-style:none;display:flex;flex-direction:column;gap:10px}.record{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px 20px;display:grid;grid-template-columns:minmax(0,1fr) 126px;gap:16px;box-shadow:0 2px 3px #18354402}.record:hover{border-color:var(--brand);box-shadow:var(--shadow)}.record-meta{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px;color:var(--muted);font-size:.8125rem}.priority{font-size:.8125rem;line-height:1.5;border-radius:5px;padding:1px 6px;font-weight:700;letter-spacing:.02em;background:var(--surface2);color:var(--muted);border:1px solid var(--line)}.priority.p0{background:var(--brand-soft);color:var(--brand);border-color:transparent}.priority.p1{background:var(--amber-bg);color:var(--amber);border-color:transparent}.record h3{margin:0 0 8px;font-size:1.0625rem}.record-title{border:0;padding:0;background:none;text-align:left;font-size:inherit;color:var(--ink);font-weight:650;line-height:1.4;border-radius:3px}.record-title:hover{color:var(--brand);background:none!important;text-decoration:underline;text-underline-offset:3px}.record-summary{font-size:.875rem;color:var(--muted);margin:0 0 11px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.record-links{display:flex;align-items:center;gap:13px;flex-wrap:wrap;font-size:.875rem}.record-links .link-status{font-size:.8125rem;color:var(--muted);white-space:nowrap}.record-actions{display:flex;flex-direction:column;align-items:flex-end;justify-content:space-between;gap:10px;text-align:right}.record-location{font-size:.875rem;color:var(--muted);line-height:1.5;font-variant-numeric:tabular-nums}.record-location strong{color:var(--ink);font-weight:620}.bookmark-button{display:flex;align-items:center;gap:6px;padding:6px 9px;border-radius:7px;font-size:.875rem}.bookmark-button[aria-pressed="true"]{color:var(--brand);background:var(--brand-soft);border-color:var(--brand)}.bookmark-button .star{width:15px;height:15px}.empty{padding:38px 23px;text-align:center;background:var(--surface);border:1px dashed var(--line);border-radius:12px}.empty h3{margin:0 0 9px}.empty p{color:var(--muted);margin:0 auto 15px;max-width:580px}.primary-button{background:var(--brand);color:var(--surface);border:0;padding:10px 15px;font-weight:600;font-size:.875rem}.primary-button:hover:not(:disabled){background:var(--brand-dark);color:var(--surface)}.issues-intro{display:flex;align-items:start;gap:18px;justify-content:space-between;margin-bottom:20px}.issues-intro h2{margin:0 0 7px}.issues-intro p{color:var(--muted);margin:0;font-size:.875rem;max-width:780px}.issue-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.issue-card{padding:17px;background:var(--surface);border:1px solid var(--line);border-radius:12px;display:flex;flex-direction:column;gap:11px}.issue-card.selected{border-color:var(--brand);box-shadow:0 0 0 1px var(--brand)}.issue-heading{display:flex;align-items:baseline;gap:8px}.issue-heading strong{font-size:1.4rem;line-height:1.1;font-variant-numeric:tabular-nums}.issue-heading span{font-size:.875rem;color:var(--muted)}.issue-count{font-size:.875rem;color:var(--muted);min-height:2.7em;line-height:1.4}.issue-count.has-data{color:var(--brand)}.issue-select{padding:6px 9px;font-size:.875rem;text-align:left}.issue-open{font-size:.875rem}.issue-status{font-size:.8125rem;color:var(--muted)}.source-block{border-top:1px solid var(--line);padding-top:22px;margin-top:30px;color:var(--muted);font-size:.875rem}.source-block summary{cursor:pointer;font-weight:620;color:var(--ink);width:fit-content}.source-block p{margin:12px 0}.source-item{padding:12px 0;border-bottom:1px solid var(--line)}.source-item strong{display:block;color:var(--ink);font-size:.875rem;overflow-wrap:anywhere;font-weight:550}.source-item code{font-size:.8125rem;overflow-wrap:anywhere}.source-foot{display:flex;gap:18px;flex-wrap:wrap}.storage-notice{margin:14px 0 0;font-size:.8125rem;color:var(--muted)}dialog{width:min(780px,calc(100vw - 32px));max-height:calc(100vh - 48px);padding:0;border:1px solid var(--line);border-radius:18px;background:var(--surface);color:var(--ink);box-shadow:0 25px 80px #0004;overflow:auto}dialog::backdrop{background:#0b1d32aa;backdrop-filter:blur(3px)}.detail-top{position:sticky;top:0;z-index:2;background:var(--surface);padding:15px 22px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:14px}.detail-top .meta{display:flex;gap:9px;align-items:center;flex-wrap:wrap;color:var(--muted);font-size:.875rem}.close-button{min-width:39px;height:39px;font-size:1.25rem}.detail-body{padding:24px 27px 28px}.detail-body h2{font-size:1.6rem;line-height:1.25;margin:0 0 10px;letter-spacing:-.03em}.detail-location{color:var(--muted);font-size:.875rem;margin:0 0 22px}.detail-body h3{font-size:.875rem;text-transform:uppercase;letter-spacing:.06em;margin:22px 0 9px;color:var(--muted)}.detail-summary{font-size:1rem;line-height:1.65;margin:0}.detail-usecase{padding:13px 15px;background:var(--brand-soft);border-radius:9px;color:var(--brand);font-size:.875rem}.link-box{border:1px solid var(--line);border-radius:10px;padding:13px 14px;margin:10px 0;overflow-wrap:anywhere}.link-box .label{font-size:.875rem;font-weight:620;display:flex;justify-content:space-between;gap:10px}.link-box a{display:block;font-size:.875rem;margin:5px 0 3px}.link-box small{font-size:.8125rem;color:var(--muted);display:block}.tag-list{display:flex;flex-wrap:wrap;gap:6px}.tag{padding:4px 8px;font-size:.8125rem;background:var(--surface2);color:var(--muted);border-radius:6px}.detail-facts{display:grid;grid-template-columns:130px minmax(0,1fr);gap:8px 15px;margin:0;font-size:.875rem}.detail-facts dt{color:var(--muted)}.detail-facts dd{margin:0;overflow-wrap:anywhere}.detail-navigation{display:flex;gap:8px;margin-top:23px;justify-content:space-between;align-items:center;flex-wrap:wrap}.detail-navigation button{font-size:.875rem;padding:8px 12px}.detail-note{font-size:.8125rem;color:var(--muted);margin:20px 0 0}.toast{position:fixed;bottom:22px;left:50%;transform:translateX(-50%);z-index:100;max-width:calc(100vw - 30px);padding:12px 18px;color:var(--surface);background:var(--ink);border-radius:10px;box-shadow:var(--shadow);font-size:.875rem;pointer-events:none}.mobile-scrim{display:none}.no-script{margin:24px;padding:16px;border:1px solid #9a6d12;background:#fff3d4;color:#372700}
.record-summary,.scope,.issues-intro p,.empty p,.source-block p{font-size:1rem}.record-meta,.priority,.filter-chip,.record-links .link-status,.tag,.issue-status{font-size:.875rem}.coverage-warning{margin:0 0 18px;padding:12px 14px;border:1px solid var(--amber);border-radius:9px;background:var(--amber-bg);color:var(--amber);font-size:1rem;line-height:1.55}.coverage-warning strong{display:block;font-size:.875rem;margin-bottom:3px}.coverage-summary{display:inline-block;font-size:.875rem;color:var(--amber);background:var(--amber-bg);border-radius:4px;padding:1px 5px}
@media(min-width:1550px){.main{padding-top:39px}.record{padding:21px 23px}.result-list{gap:12px}}
@media(max-width:1190px){.shell{grid-template-columns:232px minmax(0,1fr)}.side{padding-left:12px;padding-right:12px}.main{padding:27px 24px}.topbar{padding:17px 24px}.issue-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.record{padding:16px;grid-template-columns:minmax(0,1fr) 100px}.hero{display:block}.snapshot{margin-top:12px}.stat{padding:15px}.stat strong{font-size:1.65rem}}
@media(max-width:900px){.shell{display:block}.side{position:fixed;left:0;top:0;width:280px;z-index:50;transform:translateX(-102%);transition:transform .18s ease;box-shadow:var(--shadow)}.side.open{transform:none}.mobile-scrim.open{display:block;position:fixed;inset:0;background:#0b1d3280;z-index:49;border:0;border-radius:0}.menu-button{display:inline-flex}.topbar{padding:14px 20px}.crumb{display:none}.main{padding:25px 20px}.top-actions{margin-left:auto}.stat{min-height:80px}.issue-grid{grid-template-columns:repeat(4,minmax(0,1fr))}.facet{padding-top:11px;padding-bottom:11px}.side-label{margin-top:2px}.view-tabs{gap:22px}.side .brand{margin-bottom:3px}}
@media(max-width:650px){.main{padding:23px 15px}.topbar{padding:12px 15px}.offline{display:none}.hero{margin-bottom:18px}.intro{font-size:1rem}.stats{gap:7px;margin:20px 0 15px}.stat{display:block;padding:12px;min-height:90px}.stat strong{font-size:1.7rem;margin-bottom:7px;display:block}.stat span{font-size:.8125rem;line-height:1.35}.stat small{display:none}.scope{padding:11px 12px;line-height:1.45}.views{gap:8px}.view-tabs{gap:18px}.year-link{font-size:.8125rem}.control-row{gap:10px}.control{flex:1;min-width:140px}.control-sort{margin-left:0}.toggle{flex:1;justify-content:center}.control-row .export{flex:1}.filter-status{align-items:flex-start}.record{grid-template-columns:minmax(0,1fr);gap:10px;padding:16px}.record-actions{display:flex;flex-direction:row;align-items:center;text-align:left;border-top:1px solid var(--line);padding-top:10px}.record-location br{display:none}.record-location strong{margin-right:7px}.record-links{gap:10px}.record-summary{-webkit-line-clamp:3}.issue-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.issue-card{padding:14px}.issues-intro{display:block}.detail-body{padding:20px}.detail-top{padding:12px 17px}.detail-body h2{font-size:1.4rem}.detail-facts{grid-template-columns:100px minmax(0,1fr);gap:8px 12px}dialog{width:calc(100vw - 20px);max-height:calc(100dvh - 20px);border-radius:14px}.source-block{padding-top:18px}.snapshot{font-size:.8125rem}.search-key{display:none}.search-wrap input{padding-right:14px}.tag{min-height:32px}.toast{bottom:14px}}
.facet .count,.stat small,.source-item code,.storage-notice,.link-box small,.detail-note,.stat span,.year-link,.snapshot{font-size:.875rem}.detail-usecase,.detail-facts dd{font-size:1rem}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
@media print{body{background:#fff;color:#111}.side,.topbar,.stats,.scope,.views,.control-row,.search-wrap,.search-label,.active-filters,.source-block,.bookmark-button,.record-title::after,.filter-meta,dialog,.toast{display:none!important}.shell{display:block}.main{padding:0;max-width:none}.record{box-shadow:none;border:0;border-bottom:1px solid #bbb;padding:12px 0;break-inside:avoid}.record-title{color:#111}.record-summary{display:block;overflow:visible}.record-links a::after{content:" (" attr(href) ")";font-size:9pt}.record-meta{color:#333}.record-actions{display:block}.record-location{color:#222}.hero{margin:0 0 18px}.snapshot{margin:8px 0}.result-list{gap:0}.filter-status{margin:15px 0}.record h3{font-size:12pt}.record p,.record-location{font-size:10pt}.issue-grid{grid-template-columns:repeat(3,1fr)}}
</style>
</head>
<body>
<a class="skip" href="#content">Zum Artikelindex</a>
<noscript><p class="no-script">Dieser Offline-Navigator benötigt JavaScript für Suche und Filter. Es werden keine externen Skripte oder Daten geladen. Alternativ die PDF-Lesefassung oder den CSV-Index verwenden.</p></noscript>
<div class="shell">
<aside class="side" id="sidebar" aria-label="Themen und Prioritäten">
 <div class="brand"><div class="brandmark" aria-hidden="true"><span></span><span></span><span></span><span></span></div><div><strong>NEXUS AI</strong><small>WISSENSNAVIGATOR</small></div></div>
 <div><p class="side-label">Themengebiete</p><div id="topic-facets"></div></div>
 <div><p class="side-label">Dossier-Priorität</p><div class="priority-facets" id="priority-facets"></div><p class="side-label" style="font-weight:400;margin-top:12px;font-size:.875rem">P0 ist eine redaktionelle Leseroute, kein Verlässlichkeitsnachweis.</p></div>
 <button class="facet" id="side-bookmarks" aria-pressed="false"><span>Meine Merkliste</span><span class="count" id="bookmark-count">0</span></button>
 <div class="side-bottom"><p><strong>c't · Jahrgang 2026</strong></p><p>Kuratierte Bibliografie.<br>Kein Magazin-Volltextarchiv.</p><p>Ohne externe Abhängigkeiten.<br>Nur Links öffnen das Web.</p></div>
</aside>
<button id="mobile-scrim" class="mobile-scrim" aria-label="Filtermenü schließen" hidden></button>
<div>
 <header class="topbar"><button class="icon-btn menu-button" id="menu-button" aria-expanded="false" aria-controls="sidebar">Themen &amp; Filter</button><div class="crumb"><strong>NEXUS-Wissenssammlung</strong> / c't Computertechnik</div><div class="top-actions"><span class="offline">Lokal nutzbar</span><button class="icon-btn" id="theme-button" aria-pressed="false">Dunkelmodus</button></div></header>
 <main class="main" id="content">
  <div class="hero"><div><p class="eyebrow">Computertechnik · KI-Systeme · Wissensprozesse</p><h1>c't Wissensnavigator</h1><p class="intro">Artikel gezielt finden, Quellen einordnen und für NEXUS AI weiterverwenden. Mit Prioritäten, technischen Fundstellen und ct.de-Kurzlinks.</p></div><div class="snapshot" id="snapshot"></div></div>
  <div class="stats"><div class="stat primary"><div><span>Kuratierte Einträge</span><small id="base-count"></small></div><strong id="total-count">79</strong></div><button class="stat" id="stat-priority" title="P0-Leseroute anzeigen"><div><span>P0-Leseroute</span><small>Grundbausteine zuerst</small></div><strong id="p0-count">11</strong></button><button class="stat" id="stat-issues" title="Alle 26 Heftlinks anzeigen"><div><span>Heftlinks 2026</span><small>Nutzerverweise, ungeprüft</small></div><strong>26</strong></button></div>
  <p class="scope"><strong>Auswahl, kein Gesamtarchiv.</strong> Artikel-URLs sind überwiegend Schema-Kandidaten; Kurzlinks sind aus den Quellen übernommen. Keine Live-Erreichbarkeit oder aktuelle Redirect-Prüfung wird behauptet.</p>
  <div class="views"><nav class="view-tabs" aria-label="Ansicht"><button id="view-articles" aria-pressed="true" aria-controls="article-view">Artikelindex</button><button id="view-issues" aria-pressed="false" aria-controls="issue-view">Heftnavigator</button></nav><a class="year-link" id="year-link" target="_blank" rel="noopener noreferrer">Jahrgang auf heise.de</a></div>
  <section id="article-view" aria-label="Artikel suchen und filtern">
   <label class="search-label" for="search">Im Index suchen</label><div class="search-wrap"><svg class="search-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="10.8" cy="10.8" r="6.8" stroke="currentColor" stroke-width="1.7"/><path d="m16 16 4.5 4.5" stroke="currentColor" stroke-width="1.7"/></svg><input id="search" type="search" placeholder="Titel, Werkzeug, Usecase oder ct.de-Kurzlink" autocomplete="off" spellcheck="false" aria-describedby="search-hint"><kbd class="search-key" aria-hidden="true">/</kbd></div><span id="search-hint" class="sr-only">Mehrere Suchwörter müssen gemeinsam im Datensatz vorkommen. Groß-/Kleinschreibung und Umlaute werden normalisiert.</span>
   <div class="control-row"><div class="control"><label for="issue-filter">Heft</label><select id="issue-filter"><option value="">Alle Hefte</option></select></div><button class="toggle" id="bookmark-filter" aria-pressed="false">Nur Merkliste</button><div class="control control-sort"><label for="sort">Sortieren nach</label><select id="sort"><option value="priority">Priorität &amp; Leseroute</option><option value="issue-desc">Heft · absteigend</option><option value="issue-asc">Heft · aufsteigend</option><option value="title">Titel · A bis Z</option></select></div><button class="toggle export" id="export-csv">Auswahl als CSV</button></div>
   <div class="filter-status"><div id="result-status" aria-live="polite" aria-atomic="true"></div><div class="filter-meta"><button class="text-btn" id="reset-filters">Filter zurücksetzen</button></div></div>
   <div class="active-filters" id="active-filters"></div><ol class="result-list" id="results" aria-label="Gefundene Artikel"></ol><div class="empty" id="empty-state" hidden><h3 id="empty-title">Keine passenden Einträge</h3><p id="empty-text"></p><button class="primary-button" id="empty-reset">Filter zurücksetzen</button></div>
  </section>
  <section id="issue-view" aria-label="Heftnavigator 2026" hidden><div class="issues-intro"><div><h2>26 Hefte. Ein eindeutiger Einstieg.</h2><p>Die Zahlen zeigen nur die Einträge dieser lokalen NEXUS-Auswahl. Ein Heft ohne Fokusdatensatz ist nicht „fehlend“: Sein Nutzerlink bleibt verfügbar; ein vollständiges Inhaltsverzeichnis wird hier nicht behauptet.</p></div></div><div id="issue-grid" class="issue-grid"></div></section>
  <footer class="source-block"><details id="source-details"><summary>Quellen, Abdeckung und Datenherkunft</summary><p id="source-scope"></p><p>H1-INDEX = laut Quelle aus Archivindex; FOTO/TOC = begrenzte Foto-/Inhaltsübersichtsbasis; PDF-INDEX = Eintrag zum separaten PDF. Diese Kennzeichnungen belegen die Herkunft im Index, keine erneute Verifikation aller Magazin-Volltexte.</p><p>N001–N079 sind Verweisnummern des Dossiers, keine kanonischen Heise- oder NEXUS-Registry-IDs. Quellenprioritäten und redaktionelle Dossier-Prioritäten bleiben getrennt.</p><div id="source-list"></div><p>Dieser eigenständige Navigator enthält bibliografische Angaben und kurze Einordnungen, keine Magazin-Volltexte. Er überträgt keine Heise-Archivlizenz.</p><div class="source-foot"><a href="https://www.heise.de/select/ct/archiv" target="_blank" rel="noopener noreferrer">Heise-Heftarchiv</a><a href="https://www.heise.de/select/jahresarchiv" target="_blank" rel="noopener noreferrer">Archivsoftware &amp; FAQ</a><a href="https://ct.de/wissen" target="_blank" rel="noopener noreferrer">ct.de/wissen</a></div></details><p class="storage-notice" id="storage-notice">Merkliste und Darstellung werden nur in diesem Browser gespeichert; keine Cloudübertragung.</p></footer>
 </main>
</div>
</div>
<dialog id="detail-dialog" aria-labelledby="detail-title"><div class="detail-top"><div class="meta" id="detail-meta"></div><button id="detail-close" class="close-button" aria-label="Artikeldetails schließen">×</button></div><div class="detail-body"><h2 id="detail-title"></h2><p class="detail-location" id="detail-location"></p><div class="coverage-warning" id="detail-coverage" hidden></div><p class="detail-summary" id="detail-summary"></p><h3>NEXUS-Bezug</h3><div class="detail-usecase" id="detail-usecase"></div><h3>Artikel &amp; Links</h3><div id="detail-links"></div><h3>Suchbegriffe</h3><div class="tag-list" id="detail-tags"></div><h3>Nachvollziehbarkeit</h3><dl class="detail-facts" id="detail-facts"></dl><p class="detail-note">Ein Indexfund ersetzt die Prüfung der Originalstelle nicht. Heise-Abo, Anmeldung oder eine lokale Archivlizenz können erforderlich sein. Themenzuordnung und Leseroute sind redaktionelle Ableitungen.</p><div class="detail-navigation"><button id="detail-prev">Voriger Treffer</button><button id="detail-bookmark" aria-pressed="false">Merken</button><button id="detail-next">Nächster Treffer</button></div></div></dialog>
<div class="toast" id="toast" role="status" aria-live="polite" hidden></div>
<script id="catalog-data" type="application/json">__CATALOG_JSON__</script>
<script>
'use strict';
(() => {
const DATA=JSON.parse(document.getElementById('catalog-data').textContent);
const $=id=>document.getElementById(id);
const TOPICS=['Wissen & RAG','MCP & Agenten','AI Engineering','Modelle & lokale KI','Dashboards & Daten','Sicherheit & Qualität','Betrieb & Infrastruktur','Methoden & Einordnung'];
const KEYS={bookmarks:'nexus-ct-navigator.bookmarks.v1',theme:'nexus-ct-navigator.theme.v1'};
let storageOK=true, toastTimer=null, opener=null, activeDetail=null;
const getStored=(key,fallback)=>{try{return localStorage.getItem(key)??fallback}catch(_){storageOK=false;return fallback}};
const putStored=(key,value)=>{try{localStorage.setItem(key,value);return true}catch(_){storageOK=false;updateStorageNote();return false}};
let saved=[];try{const value=JSON.parse(getStored(KEYS.bookmarks,'[]'));if(Array.isArray(value))saved=value.filter(v=>typeof v==='string')}catch(_){saved=[]}
const state={query:'',topic:'',priority:'',issue:'',savedOnly:false,sort:'priority',view:'articles',bookmarks:new Set(saved)};
const normalize=value=>String(value??'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss').toLocaleLowerCase('de');
const priorityValue={P0:0,P1:1,P2:2,P3:3};
const collator=new Intl.Collator('de',{numeric:true,sensitivity:'base'});
const RECORDS=DATA.records.map(r=>({...r,searchText:normalize([r.id,r.title,r.subtitle,r.author,r.cluster,r.topic,r.keywords,r.nexus_usecase,r.technical_fundstelle,r.coverage_note,r.html_id,r.article_id,r.source_refs,...r.shortlinks].join(' '))}));
const recordById=new Map(RECORDS.map(r=>[r.id,r]));
let visible=[];
const element=(tag,className,text)=>{const node=document.createElement(tag);if(className)node.className=className;if(text!==undefined)node.textContent=text;return node};
const externalLink=(url,label,className)=>{const a=element('a',className,label);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a};
const starIcon=filled=>{const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('class','star');svg.setAttribute('aria-hidden','true');const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d','m12 3 2.8 5.7 6.3.9-4.55 4.45 1.08 6.28L12 17.36l-5.63 2.97 1.08-6.28L2.9 9.6l6.3-.9Z');path.setAttribute('fill',filled?'currentColor':'none');path.setAttribute('stroke','currentColor');path.setAttribute('stroke-width','1.6');svg.append(path);return svg};
const badge=r=>element('span','priority '+r.priority.toLowerCase(),r.priority);
const issueLabel=n=>String(n).padStart(2,'0')+'/2026';
const pageNumber=page=>Number.parseInt(String(page).match(/\d+/)?.[0]??'0',10);
const isCandidate=r=>/KANDIDAT|SCHEMA/i.test(r.url_status);
const linkKind=r=>isCandidate(r)?'URL-Kandidat':r.url_status_code==='EXISTING_SSOT_OBSERVATION'?'Im Katalog belegt':'Quellenverweis';
const mobileLayout=matchMedia('(max-width: 900px)');

function toast(message){$('toast').textContent=message;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>{$('toast').hidden=true},3200)}
function updateStorageNote(){$('storage-notice').textContent=storageOK?'Merkliste und Darstellung werden nur in diesem Browser gespeichert; keine Cloudübertragung.':'Browserspeicher nicht verfügbar: Neue Merker gelten nur in dieser Sitzung. Keine Cloudübertragung.'}
function setTheme(theme){document.documentElement.dataset.theme=theme;const dark=theme==='dark';$('theme-button').textContent=dark?'Hellmodus':'Dunkelmodus';$('theme-button').setAttribute('aria-pressed',String(dark))}
function toggleMenu(open){$('sidebar').classList.toggle('open',open);$('mobile-scrim').hidden=!open;$('mobile-scrim').classList.toggle('open',open);$('menu-button').setAttribute('aria-expanded',String(open));$('sidebar').inert=mobileLayout.matches&&!open;if(mobileLayout.matches&&!open)$('sidebar').setAttribute('aria-hidden','true');else $('sidebar').removeAttribute('aria-hidden')}
function setView(view){state.view=view;$('article-view').hidden=view!=='articles';$('issue-view').hidden=view!=='issues';$('view-articles').setAttribute('aria-pressed',String(view==='articles'));$('view-issues').setAttribute('aria-pressed',String(view==='issues'));if(view==='issues')renderIssues()}
function matches(r){const tokens=normalize(state.query).trim().split(/\s+/).filter(Boolean);return(!state.topic||r.topic===state.topic)&&(!state.priority||r.priority===state.priority)&&(!state.issue||String(r.issue_no)===state.issue)&&(!state.savedOnly||state.bookmarks.has(r.id))&&tokens.every(token=>r.searchText.includes(token))}
function compare(a,b){if(state.sort==='title')return collator.compare(a.title,b.title);if(state.sort==='issue-asc'||state.sort==='issue-desc'){const direction=state.sort==='issue-desc'?-1:1;return direction*(a.issue_no-b.issue_no)||pageNumber(a.page)-pageNumber(b.page)||collator.compare(a.id,b.id)}return priorityValue[a.priority]-priorityValue[b.priority]||a.rank-b.rank||collator.compare(a.id,b.id)}

function facet(label,count,selected,action){const b=element('button','facet');b.type='button';b.setAttribute('aria-pressed',String(selected));b.append(element('span','',label),element('span','count',String(count)));b.addEventListener('click',action);return b}
function renderFacets(){
 const topics=$('topic-facets');topics.replaceChildren(facet('Alle Themen',RECORDS.length,!state.topic,()=>{state.topic='';setView('articles');render();toggleMenu(false)}));
 for(const topic of TOPICS){const count=RECORDS.filter(r=>r.topic===topic).length;if(count)topics.append(facet(topic,count,state.topic===topic,()=>{state.topic=state.topic===topic?'':topic;setView('articles');render();toggleMenu(false)}))}
 const priorities=$('priority-facets');priorities.replaceChildren();for(const priority of ['P0','P1','P2','P3']){const count=RECORDS.filter(r=>r.priority===priority).length;if(count)priorities.append(facet(priority,count,state.priority===priority,()=>{state.priority=state.priority===priority?'':priority;setView('articles');render();toggleMenu(false)}))}
 const count=RECORDS.filter(r=>state.bookmarks.has(r.id)).length;$('bookmark-count').textContent=count;$('side-bookmarks').setAttribute('aria-pressed',String(state.savedOnly));$('bookmark-filter').setAttribute('aria-pressed',String(state.savedOnly));$('bookmark-filter').textContent='Nur Merkliste'+(count?' ('+count+')':'');
}
function toggleBookmark(id){const added=!state.bookmarks.has(id);if(added)state.bookmarks.add(id);else state.bookmarks.delete(id);const persisted=putStored(KEYS.bookmarks,JSON.stringify([...state.bookmarks]));render();if(activeDetail===id)refreshDetailBookmark();toast(added?(persisted?'In der lokalen Merkliste gespeichert.':'Für diese Sitzung gemerkt.'):'Aus der Merkliste entfernt.')}
function bookmarkButton(r){const b=element('button','bookmark-button');const isSaved=state.bookmarks.has(r.id);b.type='button';b.setAttribute('aria-pressed',String(isSaved));b.setAttribute('aria-label',(isSaved?'Merker entfernen: ':'Artikel merken: ')+r.title);b.append(starIcon(isSaved),element('span','',isSaved?'Gemerkt':'Merken'));b.addEventListener('click',()=>toggleBookmark(r.id));return b}
function recordCard(r){
 const li=element('li','record');li.dataset.id=r.id;const body=element('div');const meta=element('div','record-meta');meta.append(badge(r),element('span','',r.id),element('span','',r.topic));if(r.extra)meta.append(element('span','','Ergänzung'));if(r.coverage_note)meta.append(element('span','coverage-summary','Teilauszug'));body.append(meta);
 const heading=element('h3');const title=element('button','record-title',r.title);title.type='button';title.setAttribute('aria-label','Details: '+r.title);title.addEventListener('click',()=>openDetail(r.id,title));heading.append(title);body.append(heading,element('p','record-summary',r.technical_fundstelle||r.nexus_usecase||'Bibliografischer Eintrag mit Quellenfundstelle.'));
 const links=element('div','record-links');if(r.article_url)links.append(externalLink(r.article_url,'Artikel öffnen'));for(const url of r.shortlinks.slice(0,2))links.append(externalLink(url,url.replace(/^https:\/\//,'')));links.append(element('span','link-status',r.article_url?linkKind(r)+' · '+r.evidence:r.evidence));body.append(links);
 const actions=element('div','record-actions');const location=element('div','record-location');location.append(element('strong','','c’t '+issueLabel(r.issue_no)),document.createElement('br'),document.createTextNode(r.page?'S. '+r.page:'Seite offen'));actions.append(location,bookmarkButton(r));li.append(body,actions);return li;
}
function renderFilterChips(){const box=$('active-filters');box.replaceChildren();const filters=[['topic',state.topic],['priority',state.priority],['issue',state.issue?'Heft '+issueLabel(state.issue):''],['savedOnly',state.savedOnly?'Merkliste':'']];for(const[key,label]of filters){if(!label)continue;const b=element('button','filter-chip',label+' · entfernen');b.addEventListener('click',()=>{state[key]=key==='savedOnly'?false:'';render()});box.append(b)}}
function render(){
 visible=RECORDS.filter(matches).sort(compare);$('results').replaceChildren(...visible.map(recordCard));$('issue-filter').value=state.issue;$('sort').value=state.sort;
 const status=$('result-status');status.replaceChildren(element('strong','',String(visible.length)),document.createTextNode(' von '+RECORDS.length+' Einträgen'));$('export-csv').disabled=!visible.length;renderFilterChips();renderFacets();
 $('empty-state').hidden=visible.length>0;if(!visible.length){const issueEntries=state.issue?RECORDS.filter(r=>String(r.issue_no)===state.issue).length:null;if(state.issue&&issueEntries===0){$('empty-title').textContent='Heft '+issueLabel(state.issue)+': kein Fokusdatensatz';$('empty-text').textContent='Dieses Heft ist über den Heftnavigator verlinkt, aber in der kuratierten lokalen Auswahl noch nicht erschlossen. Das ist keine Aussage darüber, ob das Heft oder seine Online-Inhalte fehlen.'}else{$('empty-title').textContent=state.savedOnly?'Keine passenden Merker':'Keine passenden Einträge';$('empty-text').textContent=state.savedOnly?'Artikel mit „Merken“ zur lokalen Leseliste hinzufügen oder weitere Filter aufheben.':'Suchbegriffe vereinfachen oder einen Filter aufheben. Mehrere Wörter müssen gemeinsam im Datensatz vorkommen.'}}
 if(state.view==='issues')renderIssues();if(activeDetail)refreshDetailNav();
}
function resetFilters(){state.query='';state.topic='';state.priority='';state.issue='';state.savedOnly=false;$('search').value='';setView('articles');render()}
function renderIssues(){
 const grid=$('issue-grid');grid.replaceChildren();for(let issue=1;issue<=26;issue++){const count=RECORDS.filter(r=>r.issue_no===issue).length;const card=element('article','issue-card'+(state.issue===String(issue)?' selected':''));const heading=element('div','issue-heading');heading.append(element('strong','',String(issue).padStart(2,'0')),element('span','',"c’t / 2026"));card.append(heading,element('div','issue-count'+(count?' has-data':''),count?count+' Fokus'+(count===1?'eintrag':'einträge'):'Noch kein Fokusdatensatz in dieser Auswahl'));const select=element('button','issue-select','Auswahl anzeigen');select.setAttribute('aria-label','Fokusauswahl für Heft '+issueLabel(issue)+' anzeigen');select.addEventListener('click',()=>{state.issue=String(issue);state.query='';state.topic='';state.priority='';state.savedOnly=false;$('search').value='';setView('articles');render();$('issue-filter').focus()});card.append(select,externalLink(DATA.issue_urls[issue-1],'Heft bei Heise öffnen','issue-open'),element('div','issue-status','Nutzerlink · nicht live geprüft'));grid.append(card)}
}
function linkBox(label,url,status){const box=element('div','link-box');box.append(element('div','label',label),externalLink(url,url),element('small','',status));return box}
function fact(list,key,value){if(!value)return;list.append(element('dt','',key),element('dd','',value))}
function refreshDetailBookmark(){const saved=state.bookmarks.has(activeDetail);$('detail-bookmark').textContent=saved?'Merker entfernen':'Artikel merken';$('detail-bookmark').setAttribute('aria-pressed',String(saved))}
function refreshDetailNav(){const index=visible.findIndex(r=>r.id===activeDetail);$('detail-prev').disabled=index<=0;$('detail-next').disabled=index<0||index>=visible.length-1}
function openDetail(id,trigger){
 const r=recordById.get(id);if(!r)return;activeDetail=id;if(trigger)opener=trigger;const meta=$('detail-meta');meta.replaceChildren(badge(r),element('span','',r.id+' · '+r.topic));$('detail-title').textContent=r.title;$('detail-location').textContent='c’t '+issueLabel(r.issue_no)+(r.page?' · S. '+r.page:' · Seite offen')+(r.author?' · '+r.author:'');$('detail-summary').textContent=r.technical_fundstelle||'Keine technische Kurzbeschreibung in diesem Indexeintrag.';$('detail-usecase').textContent=r.nexus_usecase||'Kein gesonderter NEXUS-Usecase im Ausgangseintrag.';
 const links=$('detail-links');links.replaceChildren();if(r.article_url)links.append(linkBox('Artikel-URL · '+linkKind(r),r.article_url,r.url_status));else links.append(element('p','','Keine Artikel-URL dokumentiert. Heft- und Seitenangabe zur Originalsuche verwenden.'));for(const url of r.shortlinks)links.append(linkBox('ct.de-Kurzlink',url,r.shortlink_status));if(!r.shortlinks.length)links.append(element('p','detail-note','Kein Kurzlink in diesem Eintrag angegeben; es wurde keiner ergänzt oder erraten.'));for(const url of r.landing_urls)links.append(linkBox('Landing-URL · Herkunft beachten',url,r.landing_status));links.append(linkBox('Heftübersicht',r.issue_url,'Vom Nutzer gelieferter Heftlink; nicht live geprüft.'));
 const coverage=$('detail-coverage');coverage.hidden=!r.coverage_note;coverage.replaceChildren();if(r.coverage_note)coverage.append(element('strong','','Abdeckung des geprüften Materials'),document.createTextNode(r.coverage_note));
 const tags=$('detail-tags');tags.replaceChildren();const words=[...new Set(String(r.keywords||r.cluster).split(';').map(v=>v.trim()).filter(Boolean))];for(const word of words){const b=element('button','tag',word);b.title='Im Index nach „'+word+'“ suchen';b.addEventListener('click',()=>{$('detail-dialog').close();state.query=word;state.topic='';state.priority='';state.issue='';state.savedOnly=false;$('search').value=word;setView('articles');render();$('search').focus()});tags.append(b)}
 const facts=$('detail-facts');facts.replaceChildren();fact(facts,'Indexherkunft',r.evidence);fact(facts,'Quellenbasis',r.evidence_basis);fact(facts,'Fundstelle',r.source_refs);fact(facts,'Originalcluster',r.cluster);fact(facts,'HTML-ID',r.html_id);fact(facts,'Artikel-ID',r.article_id);fact(facts,'Priorität XLSX',r.priority_xlsx);fact(facts,'Priorität MD',r.priority_md);fact(facts,'Priorität im SSOT-Katalog',r.priority_catalog);fact(facts,'Dossierpriorität',r.priority+' · redaktionell');refreshDetailBookmark();refreshDetailNav();if(!$('detail-dialog').open)$('detail-dialog').showModal();$('detail-dialog').scrollTop=0;
}
function exportCsv(){
 if(!visible.length)return;const fields=[['dossier_id','id'],['dossier_priority','priority'],['title','title'],['year',null],['issue_no','issue_no'],['page','page'],['topic','topic'],['original_cluster','cluster'],['keywords','keywords'],['nexus_usecase','nexus_usecase'],['summary','technical_fundstelle'],['coverage_note','coverage_note'],['article_url','article_url'],['article_url_status','url_status'],['article_url_status_code','url_status_code'],['shortlinks','shortlinks'],['shortlink_status','shortlink_status'],['evidence','evidence'],['source_locator','source_refs'],['html_id','html_id'],['article_id','article_id'],['priority_xlsx','priority_xlsx'],['priority_md','priority_md'],['priority_catalog','priority_catalog']];
 const quote=value=>{let text=Array.isArray(value)?value.join('; '):String(value??'');if(/^[=+@\-\t\r]/.test(text))text="'"+text;return '"'+text.replace(/"/g,'""')+'"'};const lines=[fields.map(f=>quote(f[0])).join(',')];for(const r of visible)lines.push(fields.map(([,key])=>quote(key===null?'2026':r[key])).join(','));const blob=new Blob(['\ufeff'+lines.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='ct2026_NEXUS_Auswahl_'+visible.length+'.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);toast(visible.length+' Einträge als CSV exportiert. IDs beim Import als Text behandeln.');
}
function renderSources(){const list=$('source-list');list.replaceChildren();for(const source of DATA.sources){const item=element('div','source-item');item.append(element('strong','',source.name));if(source.sha256)item.append(element('code','','SHA-256: '+source.sha256));if(source.bytes)item.append(element('div','',Number(source.bytes).toLocaleString('de-DE')+' Bytes'));list.append(item)}$('source-scope').textContent=DATA.base_count+' Basisdatensätze aus CROSSYEAR v1.1 und dem Markdown-Index H1+20'+(DATA.extra_count?' sowie '+DATA.extra_count+' gesondert gekennzeichnete Ergänzungen.':'.')+' Die Heftlinks 01–26 und der Jahrgangslink stammen aus der Nutzerliste; das Vorhandensein eines Links belegt kein vollständig erschlossenes Heft.'}

$('snapshot').textContent='Bestandsstand '+DATA.snapshot;$('base-count').textContent=DATA.extra_count?DATA.base_count+' Basis + '+DATA.extra_count+' Ergänzungen':'Basis: Dossier v1.0';$('total-count').textContent=RECORDS.length;$('p0-count').textContent=RECORDS.filter(r=>r.priority==='P0').length;$('year-link').href=DATA.year_url;
for(let issue=1;issue<=26;issue++){const option=element('option','','Heft '+issueLabel(issue));option.value=String(issue);$('issue-filter').append(option)}
const rememberedTheme=getStored(KEYS.theme,'');setTheme(rememberedTheme==='dark'||rememberedTheme==='light'?rememberedTheme:(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));updateStorageNote();renderSources();render();toggleMenu(false);mobileLayout.addEventListener('change',()=>toggleMenu(false));
$('search').addEventListener('input',event=>{state.query=event.target.value;render()});$('issue-filter').addEventListener('change',event=>{state.issue=event.target.value;render()});$('sort').addEventListener('change',event=>{state.sort=event.target.value;render()});
for(const id of ['bookmark-filter','side-bookmarks'])$(id).addEventListener('click',()=>{state.savedOnly=!state.savedOnly;setView('articles');render();toggleMenu(false)});
for(const id of ['reset-filters','empty-reset'])$(id).addEventListener('click',resetFilters);
$('stat-priority').addEventListener('click',()=>{resetFilters();state.priority='P0';render()});$('stat-issues').addEventListener('click',()=>setView('issues'));$('view-articles').addEventListener('click',()=>setView('articles'));$('view-issues').addEventListener('click',()=>setView('issues'));$('export-csv').addEventListener('click',exportCsv);
$('theme-button').addEventListener('click',()=>{const theme=document.documentElement.dataset.theme==='dark'?'light':'dark';setTheme(theme);putStored(KEYS.theme,theme)});$('menu-button').addEventListener('click',()=>toggleMenu(!$('sidebar').classList.contains('open')));$('mobile-scrim').addEventListener('click',()=>toggleMenu(false));
$('detail-close').addEventListener('click',()=>$('detail-dialog').close());$('detail-dialog').addEventListener('close',()=>{activeDetail=null;if(opener&&document.contains(opener))opener.focus({preventScroll:true});else $('search').focus({preventScroll:true})});$('detail-dialog').addEventListener('click',event=>{if(event.target===$('detail-dialog')){const rect=$('detail-dialog').getBoundingClientRect();if(event.clientX<rect.left||event.clientX>rect.right||event.clientY<rect.top||event.clientY>rect.bottom)$('detail-dialog').close()}});$('detail-bookmark').addEventListener('click',()=>{if(activeDetail)toggleBookmark(activeDetail)});
$('detail-prev').addEventListener('click',()=>{const index=visible.findIndex(r=>r.id===activeDetail);if(index>0)openDetail(visible[index-1].id)});$('detail-next').addEventListener('click',()=>{const index=visible.findIndex(r=>r.id===activeDetail);if(index>=0&&index<visible.length-1)openDetail(visible[index+1].id)});
document.addEventListener('keydown',event=>{const editing=/^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName)||event.target.isContentEditable;if(event.key==='/'&&!editing&&!$('detail-dialog').open){event.preventDefault();setView('articles');$('search').focus()}if(event.key==='Escape'&&$('sidebar').classList.contains('open')){toggleMenu(false);$('menu-button').focus()}});
})();
</script>
</body>
</html>
'''


if __name__ == "__main__":
    main()
