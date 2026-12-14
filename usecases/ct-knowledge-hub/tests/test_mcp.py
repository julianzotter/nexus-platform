"""Real MCP protocol checks over stdio plus the local HTTP boundary.

Fixtures contain synthetic text only. No network registration or external
connection is made. The SDK starts a local Python subprocess for stdio tests.
"""

from __future__ import annotations

from datetime import timedelta
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl
from starlette.testclient import TestClient

from ctarchive.core import ArchiveStore
from ctarchive.mcp_server import MAX_ARTICLE_CHARS, create_server


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_TOOLS = {
    "list_issues", "search_articles", "get_article", "get_page_reference",
    "get_topic_statistics", "get_statistics",
    "get_graph_context",
}


class SyntheticArchive:
    """Shared fixture; every file lives under this project's disposable folder."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="mcp_test_", dir=PROJECT_ROOT)
        self.directory = Path(self.temporary.name)
        self.database = self.directory / "Prüfarchiv.sqlite"
        self.first_id = "synthetic-search-1"
        self.second_id = "synthetic-other-2"
        self.first_text = "quartzfinder: synthetic evidence for a local MCP test. " * 400
        writer = ArchiveStore(self.database, readonly=False)
        writer.import_records(
            [
                {
                    "article_id": self.first_id,
                    "title": "Synthetischer Prüfartikel für MCP",
                    "year": 2026,
                    "issue": 4,
                    "authors": ["Synthetic Test Fixture"],
                    "section": "Synthetic",
                    "pages_printed": "42–43",
                    "text": self.first_text,
                    "tags": ["quartzfinder"],
                },
                {
                    "article_id": self.second_id,
                    "title": "A second synthetic record",
                    "year": 2026,
                    "issue": 5,
                    "authors": [],
                    "section": "Synthetic",
                    "pages_printed": "10",
                    "text": "An unrelated synthetic sample for a filter test.",
                    "tags": [],
                },
            ],
            source_name="synthetic-mcp-fixture.json",
        )
        self.before_hash = hashlib.sha256(self.database.read_bytes()).hexdigest()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def parameters(self) -> StdioServerParameters:
        return StdioServerParameters(
            command=sys.executable,
            args=["-m", "ctarchive.mcp_server"],
            cwd=str(PROJECT_ROOT),
            env={
                "CT_ARCHIVE_DB": str(self.database),
                "PYTHONPATH": str(PROJECT_ROOT),
                "PYTHONIOENCODING": "utf-8",
            },
        )


class MCPProtocolTests(SyntheticArchive, unittest.IsolatedAsyncioTestCase):
    async def test_real_stdio_initialize_tools_and_resource(self) -> None:
        log_path = self.directory / "mcp-stderr.log"
        with log_path.open("w", encoding="utf-8") as error_log:
            async with stdio_client(self.parameters(), errlog=error_log) as streams:
                async with ClientSession(
                    *streams, read_timeout_seconds=timedelta(seconds=15)
                ) as client:
                    initialized = await client.initialize()
                    self.assertEqual(initialized.serverInfo.name, "ct-archive")
                    self.assertIsNotNone(initialized.capabilities.tools)
                    self.assertIsNotNone(initialized.capabilities.resources)

                    discovered = await client.list_tools()
                    self.assertEqual({tool.name for tool in discovered.tools}, EXPECTED_TOOLS)
                    for tool in discovered.tools:
                        self.assertTrue(tool.annotations.readOnlyHint)
                        self.assertFalse(tool.annotations.destructiveHint)
                        self.assertTrue(tool.annotations.idempotentHint)
                        self.assertFalse(tool.annotations.openWorldHint)
                        self.assertIsNotNone(tool.outputSchema)

                    search = await client.call_tool(
                        "search_articles", {"query": "quartzfinder", "year": 2026, "issue": 4}
                    )
                    self.assertFalse(search.isError)
                    self.assertEqual(search.structuredContent["total"], 1)
                    self.assertEqual(search.structuredContent["items"][0]["article_id"], self.first_id)
                    self.assertNotIn("text", search.structuredContent["items"][0])

                    article = await client.call_tool(
                        "get_article", {"article_id": self.first_id, "max_chars": 80}
                    )
                    self.assertFalse(article.isError)
                    self.assertEqual(article.structuredContent["text"], self.first_text[:80])
                    self.assertTrue(article.structuredContent["text_truncated"])

                    issues = await client.call_tool("list_issues", {"year": 2026})
                    self.assertFalse(issues.isError)
                    self.assertEqual({item["issue"] for item in issues.structuredContent["issues"]}, {4, 5})

                    pages = await client.call_tool("get_page_reference", {"article_id": self.first_id})
                    self.assertFalse(pages.isError)
                    self.assertIsInstance(pages.structuredContent, dict)
                    statistics = await client.call_tool("get_statistics", {})
                    self.assertFalse(statistics.isError)
                    self.assertIsInstance(statistics.structuredContent, dict)
                    topic = await client.call_tool("get_topic_statistics", {"topic": "quartzfinder"})
                    self.assertFalse(topic.isError)
                    self.assertIsInstance(topic.structuredContent, dict)
                    graph = await client.call_tool("get_graph_context", {"article_id": self.first_id})
                    self.assertFalse(graph.isError)
                    self.assertEqual(graph.structuredContent["article_id"], self.first_id)
                    self.assertEqual(graph.structuredContent["classification_basis"], "EDITORIAL_RULE")

                    templates = await client.list_resource_templates()
                    self.assertIn(
                        "ctarchive://article/{article_id}",
                        {item.uriTemplate for item in templates.resourceTemplates},
                    )
                    resource = await client.read_resource(AnyUrl(f"ctarchive://article/{self.first_id}"))
                    self.assertEqual(resource.contents[0].mimeType, "application/json")
                    resource_data = json.loads(resource.contents[0].text)
                    self.assertEqual(resource_data["article_id"], self.first_id)
                    self.assertEqual(len(resource_data["text"]), MAX_ARTICLE_CHARS)
                    self.assertTrue(resource_data["text_truncated"])

                    missing = await client.call_tool("get_article", {"article_id": "missing-synthetic-id"})
                    self.assertTrue(missing.isError)
                    invalid = await client.call_tool("search_articles", {"query": "test", "limit": 101})
                    self.assertTrue(invalid.isError)
                    unbounded = await client.call_tool(
                        "get_article", {"article_id": self.first_id, "max_chars": MAX_ARTICLE_CHARS + 1}
                    )
                    self.assertTrue(unbounded.isError)

        self.assertEqual(hashlib.sha256(self.database.read_bytes()).hexdigest(), self.before_hash)


class MCPBoundaryTests(SyntheticArchive, unittest.TestCase):
    def test_http_rejects_foreign_host_and_origin(self) -> None:
        server = create_server(self.database, port=8766)
        self.assertEqual(server.settings.host, "127.0.0.1")
        with TestClient(server.streamable_http_app(), base_url="http://127.0.0.1:8766") as client:
            wrong_host = client.post("/mcp", headers={"host": "untrusted.example"}, json={})
            self.assertEqual(wrong_host.status_code, 421)
            wrong_origin = client.post("/mcp", headers={"origin": "https://untrusted.example"}, json={})
            self.assertEqual(wrong_origin.status_code, 403)
            wrong_local_port = client.post("/mcp", headers={"origin": "http://127.0.0.1:9999"}, json={})
            self.assertEqual(wrong_local_port.status_code, 403)

    def test_missing_database_does_not_create_one(self) -> None:
        missing = self.directory / "does-not-exist.sqlite"
        environment = os.environ.copy()
        environment.pop("CT_ARCHIVE_ROOT", None)
        environment["PYTHONPATH"] = str(PROJECT_ROOT)
        completed = subprocess.run(
            [sys.executable, "-m", "ctarchive.mcp_server", "--db", str(missing)],
            cwd=PROJECT_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
            check=False,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(completed.stdout, "")
        self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()
