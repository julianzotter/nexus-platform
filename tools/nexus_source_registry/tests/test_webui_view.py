"""Offline rendering contracts: no active source content or implicit approval."""
from __future__ import annotations

import copy
import json
import re
import tempfile
import unittest
from pathlib import Path

from nexus_source.webui_view import render


class WebUIViewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.source = self.home / "projection.json"
        self.destination = self.home / "workbench.html"
        self.record = {
            "artifact_key": "gdrive:fixture_a", "source_id": "gdrive:fixture_a",
            "title": "Fixture workbench", "source_uri": "https://drive.google.com/open?id=fixture_a",
            "provider": "gdrive", "provider_file_id": "fixture_a", "sha256": "a" * 64,
            "size_bytes": 100, "reported_keyvalues": "DXF IFC Three.js",
            "identity_state": "UNRESOLVED", "p3_ids": [], "canonical_app_id": None,
            "bytes_verified": True, "engineering_released": False,
            "review_pending": True, "release": "NO_RELEASE_GO",
        }
        self.projection = {
            "schema_version": 1, "scope": "ISOLATED_WEBUI_SLICE",
            "release": "NO_RELEASE_GO", "records": [self.record],
        }
        self.save()

    def save(self) -> None:
        self.source.write_text(json.dumps(self.projection), encoding="utf-8")

    def payload(self, path: Path | None = None) -> dict:
        html = (path or self.destination).read_text(encoding="utf-8")
        match = re.search(r'<script type="application/json" id="payload">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        return json.loads(match[1])

    def test_core_projection_rendered_without_app_or_engineering_promotion(self) -> None:
        before = self.source.read_bytes()
        result = render(self.source, self.destination)
        data = self.payload()
        self.assertEqual(data["records"][0]["artifact_id"], self.record["source_id"])
        self.assertIsNone(data["records"][0]["app_id"])
        self.assertFalse(data["records"][0]["engineering_released"])
        self.assertEqual(result["record_count"], 1)
        self.assertEqual(result["release_status"], "NO_RELEASE_GO")
        self.assertEqual(self.source.read_bytes(), before)

    def test_script_end_and_markup_are_data_only(self) -> None:
        hostile = '</script><img src=x onerror="window.INJECTED=1">&<script>window.INJECTED=2</script>'
        self.record["title"] = hostile
        self.record["reported_keyvalues"] = hostile
        self.save()
        render(self.source, self.destination)
        html = self.destination.read_text(encoding="utf-8")
        self.assertNotIn(hostile, html)
        self.assertNotIn("<img", html)
        self.assertEqual(html.count("</script>"), 2)
        self.assertIn("\\u003c", html)
        self.assertIn("\\u003e", html)
        self.assertIn("\\u0026", html)
        self.assertEqual(self.payload()["records"][0]["title"], hostile)

    def test_unsafe_source_links_fail_closed_before_output(self) -> None:
        cases = (
            "javascript:alert(1)", "http://drive.google.com/open?id=fixture_a",
            "https://drive.google.com.evil.invalid/open?id=fixture_a",
            "https://user@drive.google.com/open?id=fixture_a",
            "https://drive.google.com:443/open?id=fixture_a",
            "https://evil.invalid/?next=https://drive.google.com/",
            "https://drive.google.com\\@evil.invalid/open?id=fixture_a",
            "https://drive.google.com/\nopen?id=fixture_a",
        )
        for uri in cases:
            self.record["source_uri"] = uri
            self.save()
            with self.subTest(uri=uri), self.assertRaises(ValueError):
                render(self.source, self.destination)
            self.assertFalse(self.destination.exists())

    def test_existing_destination_and_symlink_are_not_replaced(self) -> None:
        self.destination.write_bytes(b"preserved")
        with self.assertRaises(FileExistsError):
            render(self.source, self.destination)
        self.assertEqual(self.destination.read_bytes(), b"preserved")
        link = self.home / "broken.html"
        link.symlink_to(self.home / "absent.html")
        with self.assertRaises(FileExistsError):
            render(self.source, link)
        self.assertTrue(link.is_symlink())

    def test_scope_and_release_constraints_fail_closed(self) -> None:
        baseline = copy.deepcopy(self.projection)
        for key, value in (("scope", "PRODUCTION"), ("release", "RELEASE_GO"), ("schema_version", True)):
            self.projection = copy.deepcopy(baseline)
            self.projection[key] = value
            self.save()
            with self.subTest(key=key), self.assertRaises(ValueError):
                render(self.source, self.destination)
            self.assertFalse(self.destination.exists())
        self.projection = baseline
        self.projection["records"][0]["engineering_released"] = True
        self.save()
        with self.assertRaises(ValueError):
            render(self.source, self.destination)

    def test_malformed_record_types_are_rejected(self) -> None:
        baseline = copy.deepcopy(self.record)
        for key, value in (("bytes_verified", "true"), ("size_bytes", True), ("p3_ids", "P3-1"), ("sha256", "short")):
            self.projection["records"] = [baseline | {key: value}]
            self.save()
            with self.subTest(key=key), self.assertRaises(ValueError):
                render(self.source, self.destination)
            self.assertFalse(self.destination.exists())

    def test_render_is_deterministic(self) -> None:
        other = self.home / "second.html"
        first = render(self.source, self.destination)
        second = render(self.source, other)
        self.assertEqual(self.destination.read_bytes(), other.read_bytes())
        self.assertEqual(first["html_sha256"], second["html_sha256"])

    def test_unrelated_private_fields_are_not_projected(self) -> None:
        self.record["source_bytes"] = "PRIVATE-RAW-CONTENT"
        self.record["private_path"] = "PRIVATE-LOCAL-PATH"
        self.projection["account_details"] = "PRIVATE-ACCOUNT"
        self.save()
        render(self.source, self.destination)
        html = self.destination.read_text(encoding="utf-8")
        for marker in ("PRIVATE-RAW-CONTENT", "PRIVATE-LOCAL-PATH", "PRIVATE-ACCOUNT"):
            self.assertNotIn(marker, html)

    def test_offline_ui_controls_and_progressive_details_exist(self) -> None:
        render(self.source, self.destination)
        html = self.destination.read_text(encoding="utf-8")
        for control in ("q", "reset", "cards", "counter"):
            self.assertIn(f'id="{control}"', html)
        self.assertIn("Workbench Library", html)
        self.assertIn("default-src 'none'", html)
        self.assertIn("details", html)
        self.assertIn("textContent", html)
        self.assertNotIn("innerHTML", html)
        self.assertNotIn("fetch(", html)

    def test_duplicate_keys_and_nonfinite_json_are_rejected(self) -> None:
        for raw in ('{"schema_version":1,"schema_version":1}', '{"schema_version":NaN}'):
            self.source.write_text(raw, encoding="utf-8")
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                render(self.source, self.destination)
            self.assertFalse(self.destination.exists())


if __name__ == "__main__":
    unittest.main()
