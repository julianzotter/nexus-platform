"""HTTP boundary and read-only integration tests on synthetic archive data."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from urllib.parse import quote

from fastapi.testclient import TestClient

from ctarchive.api import create_app
from ctarchive.core import ArchiveStore
from test_core import write_test_pdf


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.archive = self.root / "input"
        self.archive.mkdir()
        self.db = self.root / "archive.sqlite"
        self.store = ArchiveStore(self.db, self.archive, readonly=False)
        self.store.import_records([
            {"article_id": "synthetic:one", "title": "Needle in metadata", "year": 2026,
             "issue": 1, "authors": ["Synthetic Author"], "text": "A deterministic needle archive", "nexus_selected": True},
            {"article_id": "synthetic:two", "title": "Second entry", "year": 2026,
             "issue": 2, "text": "A second needle result", "nexus_selected": False},
            {"article_id": "synthetic:metadata", "title": "Metadata only", "year": 2026,
             "issue": 2, "text": "", "nexus_selected": True},
        ])
        self.client = TestClient(create_app(self.db, self.archive), base_url="http://127.0.0.1:8787")

    def tearDown(self):
        self.client.close()
        self.store.close()
        self.tmp.cleanup()

    def digest(self):
        return hashlib.sha256(self.db.read_bytes()).hexdigest()

    def test_host_origin_and_cross_site_boundaries(self):
        bad_headers = [
            ({"host": "attacker.example:8787"}, 421),
            ({"host": "127.0.0.1:9999"}, 421),
            ({"origin": "https://attacker.example"}, 403),
            ({"origin": "null"}, 403),
            ({"sec-fetch-site": "cross-site"}, 403),
        ]
        for headers, status in bad_headers:
            with self.subTest(headers=headers):
                self.assertEqual(self.client.get("/api/stats", headers=headers).status_code, status)
        self.assertEqual(self.client.get("/api/stats", headers={"origin": "http://127.0.0.1:8787"}).status_code, 200)
        self.assertEqual(self.client.get("/api/stats", headers={"host": "localhost:8787", "origin": "http://localhost:8787"}).status_code, 200)

    def test_mutation_methods_rejected_and_database_unchanged(self):
        before = self.digest()
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            with self.subTest(method=method):
                response = self.client.request(method, "/api/article/synthetic:one", json={"title": "mutation"})
                self.assertEqual(response.status_code, 405)
        self.assertEqual(before, self.digest())
        self.assertEqual(self.store.get_article("synthetic:one")["title"], "Needle in metadata")

    def test_missing_database_is_not_auto_created(self):
        path = self.root / "missing-parent" / "new.sqlite"
        with TestClient(create_app(path, self.archive), base_url="http://127.0.0.1:8787") as client:
            response = client.get("/api/search", params={"q": "needle"})
            self.assertEqual(response.status_code, 503)
        self.assertFalse(path.exists())
        self.assertFalse(path.parent.exists())

    def test_search_response_matches_shared_core(self):
        before = self.digest()
        expected = self.store.search_articles("needle", year=2026, issue=2, limit=1, offset=0)
        response = self.client.get("/api/search", params={"q": "needle", "year": 2026, "issue": 2, "limit": 1})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.json()["total"], 1)
        self.assertNotIn("text", response.json()["items"][0])
        self.assertEqual(before, self.digest())

    def test_http_parameter_bounds(self):
        invalid = [{"limit": 101}, {"limit": 0}, {"limit": "abc"}, {"offset": -1},
                   {"q": "a" * 1001}, {"year": 1800}, {"issue": 0}]
        for params in invalid:
            with self.subTest(params=params):
                self.assertEqual(self.client.get("/api/search", params=params).status_code, 422)
        self.assertEqual(self.client.get("/api/article/synthetic:one", params={"max_chars": 12001}).status_code, 422)

    def test_missing_article_and_unmapped_file_return_404(self):
        for path in ("/api/article/unknown", "/api/article/unknown/references", "/api/article/unknown/file",
                     "/api/article/synthetic:metadata/file"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_reads_keep_database_bytes_and_security_headers(self):
        before = self.digest()
        for path in ("/api/stats", "/api/issues", "/api/topics?topic=needle",
                     "/api/article/synthetic:one", "/api/article/synthetic:one/references"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.headers["x-content-type-options"], "nosniff")
                self.assertEqual(response.headers["cache-control"], "no-store")
                self.assertIn("frame-ancestors 'none'", response.headers["content-security-policy"])
                self.assertEqual(response.headers["referrer-policy"], "no-referrer")
        self.assertEqual(before, self.digest())

    def test_verified_local_pdf_route_and_modified_file_rejection(self):
        pdf = self.archive / "verified.pdf"
        write_test_pdf(pdf, ["Synthetic PDF original page"])
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps({"schema_version": 1, "source_file": "verified.pdf", "articles": [
            {"article_id": "synthetic:one", "pdf_start": 1, "pdf_end": 1, "printed_pages": {"1": "42"}}
        ]}), encoding="utf-8")
        self.store.import_pdf_manifest(manifest)
        before = self.digest()
        article_id = quote("synthetic:one", safe="")
        response = self.client.get(f"/api/article/{article_id}/file")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, pdf.read_bytes())
        self.assertEqual(response.headers["content-type"], "application/pdf")
        # A PDF without a disposition header is inline by default; reject only
        # an accidental attachment disposition that would break the viewer.
        self.assertTrue(response.headers.get("content-disposition", "inline").startswith("inline"))
        reference = self.client.get(f"/api/article/{article_id}/references").json()
        self.assertTrue(reference["local_url"].endswith("#page=1"))
        self.assertEqual(before, self.digest())
        write_test_pdf(pdf, ["Changed source bytes"])
        self.assertEqual(self.client.get(f"/api/article/{article_id}/file").status_code, 400)
        self.assertEqual(before, self.digest())


if __name__ == "__main__":
    unittest.main()
