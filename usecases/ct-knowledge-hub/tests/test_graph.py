"""Determinism, provenance and semantic-boundary tests for editorial navigation."""

from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ctarchive.core import ArchiveStore
from ctarchive.graph import classify_record, graph_context, graph_summary, search_domain


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class GraphTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="graph_test_", dir=PROJECT_ROOT)
        self.database = Path(self.temporary.name) / "fixture.sqlite"
        writer = ArchiveStore(self.database, readonly=False)
        writer.import_records([
            {"article_id": "a-mcp", "publisher_article_id": "shared-original-id", "title": "MCP mit Claude und RAG", "year": 2026, "issue": 4, "tags": []},
            {"article_id": "b-api", "publisher_article_id": "shared-original-id", "title": "API für SQLite", "year": 2026, "issue": 4, "tags": []},
            {"article_id": "c-bim", "title": "Tragwerk und BIM", "year": 2026, "issue": 4, "tags": []},
            {"article_id": "d-free", "title": "Gedanken über Berge", "year": 2026, "issue": 4, "tags": [], "text": "MCP appears in this synthetic body, not in the metadata."},
            {"article_id": "page-1", "record_type": "pdf_page", "title": "ChatGPT API", "year": 2026, "issue": 4, "tags": []},
        ], source_name="synthetic-graph-fixture.json")
        self.store = ArchiveStore(self.database, readonly=True)
        self.before_hash = hashlib.sha256(self.database.read_bytes()).hexdigest()

    def tearDown(self) -> None:
        self.assertEqual(hashlib.sha256(self.database.read_bytes()).hexdigest(), self.before_hash)
        self.temporary.cleanup()

    def test_graph_is_deterministic_bounded_and_excludes_pdf_pages(self) -> None:
        first = graph_summary(self.store, max_articles=2)
        self.assertEqual(first, graph_summary(self.store, max_articles=2))
        self.assertEqual(first["total_articles"], 4)
        self.assertEqual(first["counts"]["excluded_non_article_records"], 1)
        self.assertEqual(first["counts"]["classified_records"], 3)
        self.assertEqual(first["counts"]["unclassified_records"], 1)
        self.assertEqual(first["counts"]["visible_articles"], 2)
        self.assertEqual(len(first["nodes"]), 13)
        self.assertTrue(first["truncated"])
        self.assertFalse(first["scan_truncated"])
        self.assertNotIn("article:page-1", {node["id"] for node in first["nodes"]})
        for edge in first["edges"]:
            if edge["kind"] == "classification":
                self.assertEqual(edge["relation"], "classified_by_rule")
                self.assertEqual(edge["basis"], "EDITORIAL_RULE")
                self.assertEqual(len(edge["metadata_source_sha256"]), 64)
                self.assertTrue(edge["evidence"])

    def test_token_boundaries_and_metadata_only_rule_basis(self) -> None:
        rules = classify_record({"title": "Tragwerk im Kapitel", "tags": []})
        self.assertEqual({item["domain_id"] for item in rules}, {"engineering_aec"})
        context = graph_context(self.store, "d-free")
        self.assertEqual(context["classifications"], [])
        self.assertEqual(context["aec_transfer_proposals"], [])

    def test_exact_domain_filter_preserves_identity_and_combines_query(self) -> None:
        response = search_domain(self.store, "mcp_api")
        self.assertEqual(response["total"], 2)
        self.assertEqual({row["article_id"] for row in response["items"]}, {"a-mcp", "b-api"})
        self.assertEqual({row["publisher_article_id"] for row in response["items"]}, {"shared-original-id"})
        filtered = search_domain(self.store, "topic:mcp_api", query="SQLite")
        self.assertEqual(filtered["total"], 1)
        self.assertEqual(filtered["items"][0]["article_id"], "b-api")
        self.assertEqual(search_domain(self.store, "knowledge_rag")["total"], 1)
        with self.assertRaises(ValueError):
            search_domain(self.store, "invented-domain")

    def test_context_distinguishes_shared_rule_and_transfer_proposal(self) -> None:
        context = graph_context(self.store, "a-mcp")
        self.assertEqual(context["related_total"], 1)
        self.assertEqual(context["related_articles"][0]["article_id"], "b-api")
        self.assertEqual(context["related_articles"][0]["shared_domain_ids"], ["mcp_api"])
        self.assertEqual(context["classifications"][0]["evidence"][0]["matched_text"], "MCP")
        self.assertTrue(context["aec_transfer_proposals"])
        for proposal in context["aec_transfer_proposals"]:
            self.assertEqual(proposal["basis"], "EDITORIAL_PROPOSAL")
            self.assertFalse(proposal["statement_verified_in_article"])
        self.assertIsNone(graph_context(self.store, "missing-record"))

    def test_partial_scan_is_never_labelled_complete(self) -> None:
        with patch("ctarchive.graph.MAX_SCANNED_RECORDS", 2):
            graph = graph_summary(self.store)
            self.assertTrue(graph["scan_truncated"])
            self.assertTrue(graph["truncated"])
            response = search_domain(self.store, "mcp_api")
            self.assertFalse(response["total_is_complete"])


if __name__ == "__main__":
    unittest.main()
