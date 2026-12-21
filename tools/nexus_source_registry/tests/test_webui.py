"""Behavioural acceptance tests for the existing-core WebUI adapter."""
from __future__ import annotations

import copy
import hashlib
import json
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from nexus_source import ssot
from nexus_source.webui import build, resolve_identity


class IdentityTests(unittest.TestCase):
    def test_explicit_identity_and_no_app_promotion(self) -> None:
        result = resolve_identity([{"id": "P3-1", "provider_file_id": "fixture_a"}], "fixture_a")
        self.assertEqual(result["state"], "P3_EXACT_REFERENCE")
        self.assertEqual(result["p3_ids"], ["P3-1"])
        self.assertIsNone(result["canonical_app_id"])

    def test_gdrive_artifact_key(self) -> None:
        result = resolve_identity([{"id": "P3-1", "canonical_uri": "gdrive:fixture_a"}], "fixture_a")
        self.assertEqual(result["state"], "P3_EXACT_REFERENCE")

    def test_drive_url_forms(self) -> None:
        for uri in ("https://drive.google.com/open?id=fixture_a", "https://drive.google.com/file/d/fixture_a/view?usp=sharing"):
            with self.subTest(uri=uri):
                result = resolve_identity([{"id": "P3-1", "url": uri}], "fixture_a")
                self.assertEqual(result["state"], "P3_EXACT_REFERENCE")

    def test_untrusted_domain_never_verifies(self) -> None:
        for uri in ("https://untrusted.invalid/d/fixture_a/view", "https://drive.google.com.evil.invalid/file/d/fixture_a/view"):
            with self.subTest(uri=uri):
                result = resolve_identity([{"id": "P3-1", "canonical_uri": uri}], "fixture_a")
                self.assertNotEqual(result["state"], "P3_EXACT_REFERENCE")

    def test_mentions_are_not_identity(self) -> None:
        row = {"id": "P3-1", "title": "fixture_a", "description": "fixture_a", "related": "gdrive:fixture_a"}
        self.assertEqual(resolve_identity([row], "fixture_a")["state"], "UNRESOLVED")

    def test_conflicting_structured_ids(self) -> None:
        row = {"id": "P3-1", "provider_file_id": "different", "url": "https://drive.google.com/open?id=fixture_a"}
        self.assertEqual(resolve_identity([row], "fixture_a")["state"], "CONFLICT")

    def test_missing_p3_id_is_conflict(self) -> None:
        for value in (None, "", "  ", 3):
            with self.subTest(value=value):
                row = {"id": value, "provider_file_id": "fixture_a"}
                self.assertEqual(resolve_identity([row], "fixture_a")["state"], "CONFLICT")

    def test_duplicate_reference_is_conflict(self) -> None:
        row = {"id": "P3-1", "provider_file_id": "fixture_a"}
        self.assertEqual(resolve_identity([row, row], "fixture_a")["state"], "CONFLICT")


class CoreIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.source = self.home / "workbench.html"
        self.source.write_bytes(b"<!doctype html><title>Fixture BMWL</title>")
        self.p3 = self.home / "p3.html"
        self.p3.write_text('const D=[{"id":"UNRELATED","provider_file_id":"other"}];', encoding="utf-8")
        self.ledger = self.home / "ledger.jsonl"
        self.ledger.write_text('{"artifact_id":"gdrive:other","provider_file_id":"other"}\n', encoding="utf-8")
        self.spec = self.descriptor(self.source) | {
            "provider": "gdrive", "provider_file_id": "fixture_a", "title": "BMWL fixture",
            "source_url": "https://drive.google.com/file/d/fixture_a/view",
            "reported_keyvalues": "BMWL DXF GLB Three.js",
        }
        self.manifest = {
            "schema_version": 1, "scope": "ISOLATED_WEBUI_SLICE", "release": "NO_RELEASE_GO",
            "sources": [self.spec], "p3": self.descriptor(self.p3), "ledger": self.descriptor(self.ledger),
        }
        self.manifest_path = self.home / "manifest.json"
        self.save_manifest()

    def descriptor(self, path: Path) -> dict:
        data = path.read_bytes()
        return {"path": path.name, "sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data)}

    def save_manifest(self) -> None:
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def run_build(self, name: str = "run") -> tuple[Path, dict]:
        target = self.home / name
        return target, build(self.manifest_path, target)

    def test_real_core_import_search_verify_and_repeat(self) -> None:
        target, evidence = self.run_build()
        self.assertEqual(evidence["core_import"], "IMPORTED")
        self.assertEqual(evidence["repeat_import"], "UNCHANGED")
        with closing(ssot.connect(target / "core.sqlite")) as db:
            self.assertEqual(ssot.verify(db)["counts"], {"source": 1})
            self.assertEqual(len(ssot.search(db, "BMWL")), 1)
            self.assertEqual(len(ssot.search(db, "DXF")), 1)
            self.assertEqual(ssot.search(db, "no_such_source"), [])
            self.assertEqual(ssot.comparison(db)[0]["match"], "UNLINKED")
        result = json.loads((target / "projection.json").read_text())
        self.assertEqual(result["release"], "NO_RELEASE_GO")
        self.assertEqual(len(result["records"]), 1)
        self.assertIsNone(result["records"][0]["canonical_app_id"])

    def test_deterministic_logical_projection(self) -> None:
        first, _ = self.run_build("first")
        second, _ = self.run_build("second")
        self.assertEqual((first / "projection.json").read_bytes(), (second / "projection.json").read_bytes())

    def test_existing_destination_rejected_unchanged(self) -> None:
        target, _ = self.run_build()
        before = {p.name: p.read_bytes() for p in target.iterdir() if p.is_file()}
        with self.assertRaises((FileExistsError, ValueError)):
            build(self.manifest_path, target)
        self.assertEqual(before, {p.name: p.read_bytes() for p in target.iterdir() if p.is_file()})

    def test_source_tamper_fails_before_output(self) -> None:
        self.source.write_bytes(self.source.read_bytes() + b"tampered")
        with self.assertRaises(ValueError):
            self.run_build()
        self.assertFalse((self.home / "run").exists())

    def test_p3_and_ledger_tamper_fail_before_output(self) -> None:
        for path in (self.p3, self.ledger):
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.subTest(path=path.name), self.assertRaises(ValueError):
                self.run_build()
            self.assertFalse((self.home / "run").exists())
            path.write_bytes(original)

    def test_size_mismatch_fails_closed(self) -> None:
        self.manifest["sources"][0]["size_bytes"] += 1
        self.save_manifest()
        with self.assertRaises(ValueError):
            self.run_build()

    def test_duplicate_source_key_rejected(self) -> None:
        self.manifest["sources"].append(copy.deepcopy(self.spec))
        self.save_manifest()
        with self.assertRaises(ValueError):
            self.run_build()

    def test_conflicting_source_url_rejected(self) -> None:
        self.manifest["sources"][0]["source_url"] = "https://drive.google.com/open?id=different"
        self.save_manifest()
        with self.assertRaises(ValueError):
            self.run_build()

    def test_scope_and_release_must_remain_isolated(self) -> None:
        for field, value in (("scope", "PRODUCTION"), ("release", "RELEASE_GO")):
            original = self.manifest[field]
            self.manifest[field] = value
            self.save_manifest()
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.run_build()
            self.manifest[field] = original

    def test_original_inputs_unchanged(self) -> None:
        inputs = [self.source, self.p3, self.ledger, self.manifest_path]
        before = {p.name: p.read_bytes() for p in inputs}
        self.run_build()
        self.assertEqual(before, {p.name: p.read_bytes() for p in inputs})

    def test_conflicting_p3_identity_refuses_build(self) -> None:
        rows = [{"id": "P3-1", "provider_file_id": "fixture_a"}] * 2
        self.p3.write_text("const D=" + json.dumps(rows), encoding="utf-8")
        self.manifest["p3"] = self.descriptor(self.p3)
        self.save_manifest()
        with self.assertRaises(ValueError):
            self.run_build()

    def test_860_synthetic_records_use_same_core(self) -> None:
        self.manifest["sources"] = [self.spec | {
            "provider_file_id": f"fixture_{index:04}",
            "source_url": f"https://drive.google.com/open?id=fixture_{index:04}",
            "title": f"Synthetic workbench {index:04}",
        } for index in range(860)]
        self.save_manifest()
        target, evidence = self.run_build()
        self.assertEqual(evidence["source_count"], 860)
        with closing(ssot.connect(target / "core.sqlite")) as db:
            self.assertEqual(ssot.verify(db)["counts"], {"source": 860})
            self.assertEqual(len(ssot.search(db, "0859")), 1)


if __name__ == "__main__":
    unittest.main()
