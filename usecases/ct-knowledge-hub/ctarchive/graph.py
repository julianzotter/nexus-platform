"""Deterministic, explicitly editorial topic navigation over archive metadata.

Only title, section and tags drive classification. A topic edge is an observed
keyword match under a versioned rule; it is not an assertion that the article
implements a capability, proves a design, or validates an engineering result.
No LLM, embedding service, external request or database mutation is used.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re
from typing import Any

from .core import ArchiveStore


RULE_VERSION = "nexus-topic-rules-1.0.0"
MAX_SCANNED_RECORDS = 20_000
MAX_VISIBLE_ARTICLES = 120
MAX_RELATED_ARTICLES = 12
ARTICLE_TYPES = frozenset({"article", "catalog_entry"})
CLASSIFICATION_BASIS = "EDITORIAL_RULE"

DESIGN_SOURCES = (
    {
        "title": "NEXUS-AI-AEC_ 3D Knowledge Orbit.html",
        "reuse_scope": "visual_design_only",
    },
    {
        "title": "NEXUS AI-OS-3D-KnowledgeOrbit.GovernanceConsole_Speech-to-SpeechStudio.html",
        "reuse_scope": "visual_design_only",
    },
)


@dataclass(frozen=True)
class TopicRule:
    id: str
    rule_id: str
    label: str
    color: str
    terms: tuple[str, ...]
    transfer_proposal: str


RULES = (
    TopicRule(
        "orchestration", "R01", "Multi-LLM · Orchestrierung", "#65d6a5",
        ("orchestr*", "multi-agent*", "multiagent*", "multi-llm", "agent", "agents", "agenten", "workflow*", "automatisier*"),
        "LLM-Planung, deterministischen Rechenkern und unabhängige Prüfung als getrennte Arbeitsschritte verbinden.",
    ),
    TopicRule(
        "mcp_api", "R02", "MCP · API · Schnittstellen", "#60a5fa",
        ("mcp", "model context protocol", "api", "apis", "grpc", "openapi", "rest", "schnittstelle*", "connector*", "webhook*", "plugin*"),
        "RFEM-, Datei- und Wissenszugriffe über begrenzte, schema-geprüfte Schnittstellen anbinden.",
    ),
    TopicRule(
        "knowledge_rag", "R03", "Wissen · Wiki · RAG", "#a78bfa",
        ("rag", "retrieval", "wiki*", "wissen*", "knowledge", "embedding*", "semantisch*", "volltext*", "ocr", "dokumentensuche"),
        "Normen-, Bauteil- und Projektdokumente mit Version, Abschnitt und Seitenbeleg erschließen.",
    ),
    TopicRule(
        "assistants", "R04", "Claude · ChatGPT · Codex · Copilot", "#f472b6",
        ("claude", "chatgpt", "codex", "copilot", "gemini", "deepseek", "kimi", "mistral", "anthropic"),
        "Rollen und Toolzugriffe pro KI-Client getrennt konfigurieren und die tatsächlich benötigten Fähigkeiten prüfen.",
    ),
    TopicRule(
        "models_architectures", "R05", "Modelle · KI-Architekturen", "#22d3ee",
        ("llm", "llms", "sprachmodell*", "language model*", "ki-modell*", "transformer*", "mixture of experts", "moe", "multimodal*", "diffusion", "neural*", "neuronale*", "machine learning", "deep learning"),
        "Die Modellwahl für Engineering-Aufgaben anhand reproduzierbarer Aufgabensätze und belegter Ergebnisse prüfen.",
    ),
    TopicRule(
        "algorithms", "R06", "Algorithmen · Python · Rechenkern", "#fbbf24",
        ("algorithm*", "python", "numpy", "scipy", "optimierung", "numerisch*", "rechenkern*", "finite element*", "fem", "solver*"),
        "Numerische Nachweise mit Einheiten, Eingabevertrag und Referenzfällen in einem deterministischen Rechenkern ausführen.",
    ),
    TopicRule(
        "data_models", "R07", "Datenmodelle · Graph · Datenbanken", "#f97316",
        ("datenmodell*", "datenbank*", "database*", "sql", "sqlite", "postgres*", "duckdb", "nosql", "json", "yaml", "xml", "csv", "ontolog*", "knowledge graph", "wissensgraph*", "vektordatenbank*"),
        "Bauteile, Materialien, Lasten und Quellen mit stabilen IDs, Datentypen und Schema-Versionen verknüpfen.",
    ),
    TopicRule(
        "engineering_aec", "R08", "AEC · BIM · Konstruktion", "#34d399",
        ("aec", "bim", "ifc", "cad", "rfem", "dlubal", "freecad", "eurocode*", "ec2", "ec3", "ec5", "holzbau", "betonbau", "hbv", "tragwerk*", "baustatik", "bauingenieur*", "bauphysik", "lca", "ökobilanz*"),
        "Bemessungsrelevante AEC-Aussagen am Originalregelwerk prüfen und die fachliche Freigabe gesondert dokumentieren.",
    ),
    TopicRule(
        "security_governance", "R09", "Prüfung · Sicherheit · Governance", "#fb7185",
        ("audit*", "governance", "provenance", "provenienz", "evaluation", "verifikation", "validierung", "softwaretest*", "unit test*", "pytest", "sicherheit", "security", "datenschutz", "verschlüssel*", "authentifizier*", "oauth", "prompt injection"),
        "Quellen- und Rechenprüfungen mit nachvollziehbaren Freigaben verbinden und Toolrechte auf den Auftrag begrenzen.",
    ),
    TopicRule(
        "runtime_hardware", "R10", "Lokale Runtime · Hardware", "#94a3b8",
        ("hardware", "gpu", "gpus", "cpu", "nvidia", "cuda", "ollama", "lm studio", "docker", "container*", "kubernetes", "server*", "inferenz", "inference", "lokale ki", "lokale modelle"),
        "Lokale Modelle und Dienste anhand messbarer Laufzeit-, Speicher- und Ressourcenanforderungen der Arbeitslast bewerten.",
    ),
)
RULE_BY_ID = {rule.id: rule for rule in RULES}


def _pattern(term: str) -> re.Pattern[str]:
    prefix = term.endswith("*")
    literal = re.escape(term[:-1] if prefix else term).replace(r"\ ", r"\s+")
    suffix = r"\w*" if prefix else r"(?!\w)"
    return re.compile(r"(?<!\w)" + literal + suffix, re.IGNORECASE | re.UNICODE)


PATTERNS = {rule.id: tuple((term, _pattern(term)) for term in rule.terms) for rule in RULES}


def classify_record(record: dict[str, Any]) -> list[dict[str, Any]]:
    """Return reproducible rule matches with exact matched metadata substrings."""
    if record.get("record_type", "article") not in ARTICLE_TYPES:
        return []
    fields = [("title", record.get("title", "")), ("section", record.get("section", ""))]
    fields += [(f"tags[{index}]", value) for index, value in enumerate(record.get("tags") or [])]
    matches = []
    for rule in RULES:
        evidence = []
        for field, value in fields:
            if not isinstance(value, str):
                continue
            for term, pattern in PATTERNS[rule.id]:
                found = pattern.search(value)
                if found is not None:
                    evidence.append({"field": field, "term": term, "matched_text": found.group(0)})
        if evidence:
            matches.append({
                "domain_id": rule.id, "rule_id": rule.rule_id, "label": rule.label,
                "relation": "classified_by_rule", "basis": CLASSIFICATION_BASIS,
                "evidence": evidence[:8], "evidence_total": len(evidence),
                "evidence_truncated": len(evidence) > 8,
            })
    return matches


def _scan(
    store: ArchiveStore, *, query: str = "", year: int | None = None,
    issue: int | None = None, nexus_only: bool = False, coverage: str = "all",
    section: str | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    scanned = excluded = offset = 0
    source_total: int | None = None
    changed = False
    while offset < MAX_SCANNED_RECORDS:
        response = store.search_articles(
            query=query, year=year, issue=issue, nexus_only=nexus_only,
            coverage=coverage, section=section, limit=min(100, MAX_SCANNED_RECORDS - offset), offset=offset,
        )
        if source_total is None:
            source_total = response["total"]
        changed = changed or response["total"] != source_total
        items = response["items"]
        for record in items:
            scanned += 1
            if record.get("record_type") not in ARTICLE_TYPES:
                excluded += 1
                continue
            identity = record["article_id"]
            if identity in seen:
                changed = True
                continue
            seen.add(identity)
            records.append(record)
        offset += len(items)
        if not items or offset >= response["total"]:
            break
    return records, {
        "source_records": source_total or 0,
        "scanned_records": scanned,
        "excluded_non_article_records": excluded,
        "eligible_records": len(records),
        "scan_limit": MAX_SCANNED_RECORDS,
        "scan_truncated": scanned < (source_total or 0),
        "dataset_changed_during_scan": changed,
    }


def _article_metadata(record: dict[str, Any]) -> dict[str, Any]:
    keys = (
        "article_id", "publisher_article_id", "record_type", "title", "year", "issue",
        "issue_title", "section", "tags", "authors", "pages_printed", "pdf_start", "pdf_end",
        "has_fulltext", "extraction_status", "read_url", "pdf_url", "provenance",
    )
    return {key: record.get(key) for key in keys}


def _article_node(record: dict[str, Any], classifications: list[dict[str, Any]]) -> dict[str, Any]:
    primary = classifications[0]["domain_id"] if classifications else None
    return {
        **_article_metadata(record),
        "id": "article:" + record["article_id"], "kind": "article", "type": "article",
        "record_id": record["article_id"], "label": record.get("title") or record["article_id"],
        "domain_id": primary, "domain_ids": [item["domain_id"] for item in classifications],
        "color": RULE_BY_ID[primary].color if primary else "#94a3b8",
        "basis": "IMPORTED_METADATA", "links_status": "observed_in_source_not_live_verified",
    }


def _topic_node(rule: TopicRule, count: int, visible: int) -> dict[str, Any]:
    return {
        "id": "topic:" + rule.id, "domain_id": rule.id, "kind": "topic", "type": "domain",
        "label": rule.label, "color": rule.color, "count": count, "visible_count": visible,
        "rule_id": rule.rule_id, "basis": CLASSIFICATION_BASIS,
        "query": rule.terms[0].removesuffix("*"),
        "query_note": "Beispielsuche; für den exakten Themenfilter domain_id verwenden.",
    }


def _root() -> dict[str, Any]:
    return {"id": "nexus", "kind": "root", "type": "root", "label": "NEXUS", "basis": "NAVIGATION"}


def _classification_edges(record: dict[str, Any], classifications: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{
        "source": "article:" + record["article_id"], "target": "topic:" + item["domain_id"],
        "kind": "classification", "relation": "classified_by_rule", "basis": CLASSIFICATION_BASIS,
        "rule_id": item["rule_id"], "evidence": item["evidence"],
        "evidence_total": item["evidence_total"], "evidence_truncated": item["evidence_truncated"],
        "source_record_id": record["article_id"],
        "metadata_source_sha256": (record.get("provenance") or {}).get("metadata_source_sha256"),
    } for item in classifications]


def _navigation_edges(domains: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"source": "nexus", "target": item["id"], "kind": "navigation",
             "relation": "navigation", "basis": "NAVIGATION"} for item in domains]


def _selection(
    records: list[dict[str, Any]], classified: dict[str, list[dict[str, Any]]], limit: int,
) -> list[dict[str, Any]]:
    ordered = sorted(records, key=lambda row: (
        not bool(row.get("has_fulltext")), -(row.get("year") or 0), -(row.get("issue") or 0),
        (row.get("title") or "").casefold(), row["article_id"],
    ))
    groups = {rule.id: [row for row in ordered if any(
        item["domain_id"] == rule.id for item in classified[row["article_id"]]
    )] for rule in RULES}
    selected: list[dict[str, Any]] = []
    used: set[str] = set()
    pointers = {rule.id: 0 for rule in RULES}
    while len(selected) < limit:
        added = False
        for rule in RULES:
            items = groups[rule.id]
            cursor = pointers[rule.id]
            while cursor < len(items) and items[cursor]["article_id"] in used:
                cursor += 1
            if cursor < len(items):
                row = items[cursor]
                selected.append(row)
                used.add(row["article_id"])
                cursor += 1
                added = True
            pointers[rule.id] = cursor
            if len(selected) >= limit:
                break
        if not added:
            break
    return selected


def graph_summary(
    store: ArchiveStore, query: str = "", year: int | None = None, issue: int | None = None,
    nexus_only: bool = False, *, max_articles: int = MAX_VISIBLE_ARTICLES,
) -> dict[str, Any]:
    """Create bounded orbit data while keeping scan/coverage limits explicit."""
    if isinstance(max_articles, bool) or not isinstance(max_articles, int) or not 1 <= max_articles <= MAX_VISIBLE_ARTICLES:
        raise ValueError(f"max_articles must be between 1 and {MAX_VISIBLE_ARTICLES}")
    records, scan = _scan(store, query=query, year=year, issue=issue, nexus_only=nexus_only)
    classified = {row["article_id"]: classify_record(row) for row in records}
    count = Counter(item["domain_id"] for matches in classified.values() for item in matches)
    selected = _selection(records, classified, max_articles)
    visible = Counter(item["domain_id"] for row in selected for item in classified[row["article_id"]])
    domains = [_topic_node(rule, count[rule.id], visible[rule.id]) for rule in RULES]
    nodes = [_root(), *domains, *[_article_node(row, classified[row["article_id"]]) for row in selected]]
    edges = _navigation_edges(domains)
    for row in selected:
        edges.extend(_classification_edges(row, classified[row["article_id"]]))
    classified_count = sum(bool(matches) for matches in classified.values())
    counts = {
        **scan, "total_records": len(records), "classified_records": classified_count,
        "unclassified_records": len(records) - classified_count,
        "visible_articles": len(selected), "omitted_classified_records": classified_count - len(selected),
    }
    return {
        "rule_version": RULE_VERSION, "rules_version": RULE_VERSION,
        "classification_basis": CLASSIFICATION_BASIS,
        "scope_note": (
            "Redaktionelle Zuordnung anhand Titel, Rubrik und Tags. Katalogeinträge sind keine "
            "bestätigten Artikel-Volltexte; PDF-Seitendatensätze sind ausgeschlossen. "
            "AEC-Übertragungen sind Vorschläge, keine technischen Nachweise."
        ),
        "filters": {"query": query, "year": year, "issue": issue, "nexus_only": nexus_only},
        "nodes": nodes, "edges": edges, "domains": domains,
        "total_articles": len(records), "entity_count_label": "Katalog- und Artikeldatensätze",
        "counts": counts, "truncated": scan["scan_truncated"] or classified_count > len(selected),
        "scan_truncated": scan["scan_truncated"], "max_visible_articles": max_articles,
        "selection_basis": "round_robin_domains_then_fulltext_year_issue_title_id",
        "source_design": list(DESIGN_SOURCES),
    }


def search_domain(
    store: ArchiveStore, domain_id: str, query: str = "", year: int | None = None,
    issue: int | None = None, nexus_only: bool = False, coverage: str = "all",
    limit: int = 20, offset: int = 0, section: str | None = None,
) -> dict[str, Any]:
    """Filter by the exact editorial rule, preserving ordinary search pagination."""
    if domain_id.startswith("topic:"):
        domain_id = domain_id[6:]
    if domain_id not in RULE_BY_ID:
        raise ValueError("Unknown editorial topic domain")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100")
    if isinstance(offset, bool) or not isinstance(offset, int) or not 0 <= offset <= 1_000_000:
        raise ValueError("offset must be between 0 and 1000000")
    records, scan = _scan(store, query=query, year=year, issue=issue, nexus_only=nexus_only,
                          coverage=coverage, section=section)
    matches = []
    for record in records:
        classification = next((item for item in classify_record(record) if item["domain_id"] == domain_id), None)
        if classification is not None:
            matches.append({**record, "topic_classification": classification})
    return {
        "query": query, "domain": domain_id, "total": len(matches), "limit": limit, "offset": offset,
        "items": matches[offset:offset + limit], "rule_version": RULE_VERSION,
        "classification_basis": CLASSIFICATION_BASIS, "scan": scan,
        "total_is_complete": not scan["scan_truncated"] and not scan["dataset_changed_during_scan"],
        "search_scope": "metadata_and_available_text_then_editorial_metadata_rule",
        "nexus_only": nexus_only, "coverage": coverage,
    }


def graph_context(store: ArchiveStore, article_id: str) -> dict[str, Any] | None:
    """Read a bounded neighborhood and keep transfer proposals separate from facts."""
    target = store.get_article(article_id, max_chars=0)
    if target is None:
        return None
    classifications = classify_record(target)
    target_domains = {item["domain_id"] for item in classifications}
    records, scan = _scan(store)
    related = []
    for record in records:
        if record["article_id"] == article_id:
            continue
        matches = classify_record(record)
        shared = sorted(target_domains.intersection(item["domain_id"] for item in matches))
        if shared:
            related.append((record, matches, shared))
    related.sort(key=lambda item: (-len(item[2]), not bool(item[0].get("has_fulltext")),
                                 -(item[0].get("year") or 0), -(item[0].get("issue") or 0), item[0]["article_id"]))
    related_total = len(related)
    related = related[:MAX_RELATED_ARTICLES]
    visible_count = Counter(item["domain_id"] for item in classifications)
    for _, matches, _ in related:
        visible_count.update(item["domain_id"] for item in matches)
    domains = [_topic_node(rule, visible_count[rule.id], visible_count[rule.id]) for rule in RULES if visible_count[rule.id]]
    nodes = [_root(), *domains, _article_node(target, classifications)]
    edges = [*_navigation_edges(domains), *_classification_edges(target, classifications)]
    related_articles = []
    for record, matches, shared in related:
        nodes.append(_article_node(record, matches))
        edges.extend(_classification_edges(record, matches))
        edges.append({
            "source": "article:" + article_id, "target": "article:" + record["article_id"],
            "kind": "editorial_similarity", "relation": "shares_editorial_domain",
            "basis": CLASSIFICATION_BASIS, "shared_domain_ids": shared,
        })
        related_articles.append({**_article_metadata(record), "shared_domain_ids": shared,
                                 "shared_domain_count": len(shared), "relation": "shares_editorial_domain"})
    proposals = [{
        "domain_id": item["domain_id"], "trigger_rule_id": item["rule_id"],
        "source_article_id": article_id, "kind": "aec_transfer_proposal",
        "basis": "EDITORIAL_PROPOSAL", "statement_verified_in_article": False,
        "text": RULE_BY_ID[item["domain_id"]].transfer_proposal,
    } for item in classifications]
    return {
        "article_id": article_id, "article": _article_metadata(target),
        "rule_version": RULE_VERSION, "rules_version": RULE_VERSION,
        "classification_basis": CLASSIFICATION_BASIS, "classifications": classifications,
        "nodes": nodes, "edges": edges, "domains": domains,
        "related_articles": related_articles, "related_total": related_total,
        "total_articles": 1 + len(related), "count_scope": "visible_neighborhood",
        "truncated": related_total > len(related) or scan["scan_truncated"],
        "scan_truncated": scan["scan_truncated"], "scan": scan,
        "aec_transfer_proposals": proposals, "source_reference": store.get_page_reference(article_id),
        "scope_note": (
            "Nachbarschaft bedeutet gemeinsame redaktionelle Metadaten-Regeln, keine belegte technische Abhängigkeit. "
            "AEC-Übertragungen sind separat markierte Vorschläge; Artikeltext mit get_article abrufen."
        ),
    }
