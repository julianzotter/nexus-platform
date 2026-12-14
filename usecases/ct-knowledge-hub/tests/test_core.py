"""Synthetic, deterministic checks. No magazine content is included in tests."""

import csv
import hashlib
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from ctarchive.core import ArchiveStore, safe_url


def write_test_pdf(path, texts, image_only_pages=()):
    """Produce a tiny real PDF without an extra PDF-generation dependency."""
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for index, text in enumerate(texts, 1):
        page_id = len(objects) + 1
        content_id, image_id = page_id + 1, page_id + 2
        kids.append(f"{page_id} 0 R")
        resources = f"/Font << /F1 3 0 R >>"
        if index in image_only_pages:
            resources += f" /XObject << /Im1 {image_id} 0 R >>"
            commands = b"q 10 0 0 10 72 720 cm /Im1 Do Q"
        else:
            escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            commands = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode("ascii") if text else b""
        objects.extend([
            (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
             f"/Resources << {resources} >> /Contents {content_id} 0 R >>").encode(),
            f"<< /Length {len(commands)} >>\nstream\n".encode() + commands + b"\nendstream",
            b"<< /Type /XObject /Subtype /Image /Width 1 /Height 1 /ColorSpace /DeviceGray "
            b"/BitsPerComponent 8 /Length 1 >>\nstream\n\x00\nendstream",
        ])
    objects[1] = f"<< /Type /Pages /Count {len(kids)} /Kids [{' '.join(kids)}] >>".encode()
    data = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
    offsets = [0]
    for index, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data += f"{index} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(data)
    data += f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode()
    data += b"".join(f"{offset:010d} 00000 n \n".encode() for offset in offsets[1:])
    data += f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    Path(path).write_bytes(data)


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.archive = self.root / "archive"
        self.archive.mkdir()
        self.db = self.root / "test.sqlite"
        self.store = ArchiveStore(self.db, self.archive, readonly=False)

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def record(self, **overrides):
        return {"article_id": "catalogue:one", "title": "Synthetic local search",
                "year": 2026, "issue": 1, "authors": ["Test Author"], **overrides}

    def manifest(self, articles, source_file="test.pdf"):
        target = self.root / "manifest.json"
        target.write_text(json.dumps({"schema_version": 1, "source_file": source_file, "articles": articles}), encoding="utf-8")
        return target

    def test_import_idempotence_and_fts_updates(self):
        first = self.store.import_records([self.record(text="deterministic quantum lattice")])
        digest = hashlib.sha256(self.db.read_bytes()).hexdigest()
        repeated = self.store.import_records([self.record(text="deterministic quantum lattice")])
        self.assertEqual((first["imported"], repeated["imported"], repeated["unchanged"]), (1, 0, 1))
        self.assertEqual(digest, hashlib.sha256(self.db.read_bytes()).hexdigest())
        self.assertEqual(self.store.search_articles("quantum")["total"], 1)
        self.store.import_records([self.record(text="deterministic timber modules")])
        self.assertEqual(self.store.search_articles("quantum")["total"], 0)
        self.assertEqual(self.store.search_articles("timber")["total"], 1)
        self.assertEqual(self.store.verify_integrity()["fts5_integrity"], "ok")

    def test_query_is_plain_terms_not_sql_or_fts_program(self):
        self.store.import_records([self.record(text="alpha beta")])
        self.assertEqual(self.store.search_articles('"alpha" beta')["total"], 1)
        self.assertEqual(self.store.search_articles('" OR 1=1 --')["total"], 0)
        self.assertEqual(self.store.search_articles('"***"')["total"], 0)
        self.assertEqual(self.store.get_statistics()["records"], 1)
        with self.assertRaises(ValueError):
            self.store.search_articles("alpha", limit=101)

    def test_internal_duplicate_rejected_without_partial_write(self):
        before = hashlib.sha256(self.db.read_bytes()).hexdigest()
        with self.assertRaises(ValueError):
            self.store.import_records([self.record(), self.record(title="Different title")])
        self.assertEqual(before, hashlib.sha256(self.db.read_bytes()).hexdigest())
        self.assertEqual(self.store.get_statistics()["records"], 0)

    def test_catalogue_ids_and_printed_pages_not_pdf_pages(self):
        path = self.root / "catalogue.csv"
        fields = ["record_id", "article_id", "title", "year", "issue", "pages", "authors", "nexus_selected"]
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, delimiter=";")
            writer.writeheader()
            for record_id, selected in (("row-a", "True"), ("row-b", "False")):
                writer.writerow(dict(zip(fields, [record_id, "2632411544535519139", "Shared publisher title", "2026", "4", "42--49", "A, B", selected])))
        outcome = self.store.import_csv(path)
        self.assertEqual(outcome["total"], 2)
        article = self.store.get_article("row-a")
        self.assertEqual(article["publisher_article_id"], "2632411544535519139")
        self.assertEqual(article["pages_printed"], "42--49")
        self.assertIsNone(article["pdf_start"])
        self.assertFalse(article["has_fulltext"])
        self.assertEqual(article["extraction_status"], "metadata_only")
        self.assertEqual(self.store.get_statistics()["publisher_id_collision_groups"], 1)
        self.assertEqual(self.store.search_articles(nexus_only=True)["total"], 1)
        self.assertEqual(self.store.list_issues(nexus_only=True)[0]["records"], 1)

    def test_readonly_search_cannot_import_or_mutate_sql(self):
        self.store.import_records([self.record(text="read only")])
        with ArchiveStore(self.db, self.archive) as reader:
            before = hashlib.sha256(self.db.read_bytes()).hexdigest()
            self.assertEqual(reader.search_articles("read")["total"], 1)
            with self.assertRaises(PermissionError):
                reader.import_records([self.record(title="mutation")])
            with reader._connect() as con:
                with self.assertRaises(sqlite3.OperationalError):
                    con.execute("DELETE FROM articles")
            self.assertEqual(before, hashlib.sha256(self.db.read_bytes()).hexdigest())

    def test_pdf_mapping_text_pages_and_idempotence(self):
        write_test_pdf(self.archive / "test.pdf", ["COVER", "Verified page delta", "Verified page epsilon"])
        self.store.import_records([self.record(pages_printed="42-43", nexus_selected=True)])
        manifest = self.manifest([{"article_id": "catalogue:one", "pdf_start": 2, "pdf_end": 3,
                                   "printed_pages": {"2": "42", "3": "43"}}])
        outcome = self.store.import_pdf_manifest(manifest)
        self.assertEqual(outcome["fulltext_records"], 1)
        article = self.store.get_article("catalogue:one")
        self.assertNotIn("COVER", article["text"])
        self.assertIn("Verified page delta", article["text"])
        self.assertEqual([page["pdf_page"] for page in article["pages"]], [2, 3])
        self.assertEqual([page["printed_page"] for page in article["pages"]], ["42", "43"])
        self.assertTrue(article["nexus_selected"])
        reference = self.store.get_page_reference("catalogue:one")
        self.assertTrue(reference["local_url"].endswith("#page=2"))
        self.assertEqual(reference["sha256"], hashlib.sha256((self.archive / "test.pdf").read_bytes()).hexdigest())
        repeated = self.store.import_pdf_manifest(manifest)
        self.assertEqual((repeated["imported"], repeated["unchanged"]), (0, 1))
        self.assertEqual(self.store.search_articles("epsilon")["total"], 1)

    def test_bad_pdf_mapping_is_atomic(self):
        write_test_pdf(self.archive / "test.pdf", ["One page"])
        manifest = self.manifest([
            {"article_id": "first", "title": "First", "pdf_start": 1, "pdf_end": 1},
            {"article_id": "second", "title": "Second", "pdf_start": 1, "pdf_end": 2},
        ])
        with self.assertRaises(ValueError):
            self.store.import_pdf_manifest(manifest)
        self.assertEqual(self.store.get_statistics()["records"], 0)
        self.assertEqual(self.store.get_statistics()["source_files"], 0)

    def test_changed_pdf_is_not_served_as_original_source(self):
        pdf = self.archive / "test.pdf"
        write_test_pdf(pdf, ["Original evidence"])
        manifest = self.manifest([{"article_id": "a", "title": "Evidence", "pdf_start": 1, "pdf_end": 1}])
        self.store.import_pdf_manifest(manifest)
        self.assertIsNotNone(self.store.safe_file_for_article("a"))
        write_test_pdf(pdf, ["Changed evidence"])
        with self.assertRaises(ValueError):
            self.store.safe_file_for_article("a")

    def test_image_pdf_flagged_for_ocr_blank_page_kept_distinct(self):
        write_test_pdf(self.archive / "test.pdf", ["", ""], image_only_pages={1})
        manifest = self.manifest([
            {"article_id": "scan", "title": "Image only", "pdf_start": 1, "pdf_end": 1},
            {"article_id": "blank", "title": "Blank", "pdf_start": 2, "pdf_end": 2},
        ])
        self.store.import_pdf_manifest(manifest)
        self.assertEqual(self.store.get_article("scan")["extraction_status"], "needs_ocr")
        self.assertEqual(self.store.get_article("blank")["extraction_status"], "no_text")
        self.assertEqual(self.store.get_statistics()["fulltext_records"], 0)

    def test_paths_reject_traversal_absolute_and_symlink_escape(self):
        outside = self.root / "outside.pdf"
        write_test_pdf(outside, ["outside"])
        for path in ("../outside.pdf", str(outside), "C:\\outside.pdf"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.store._archive_file(path)
        symlink = self.archive / "escape.pdf"
        try:
            symlink.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation unavailable on this host")
        with self.assertRaises(ValueError):
            self.store._archive_file("escape.pdf")

    def test_sensitive_links_are_excluded_but_stable_references_remain(self):
        stable = "https://example.test/article/42"
        self.assertEqual(safe_url(stable), stable)
        for url in ("javascript:alert(1)", "https://u:pw@example.test/a", "https://example.test/a?token=secret",
                    "https://example.test/gAAAA" + "a" * 50):
            self.assertIsNone(safe_url(url))
        self.store.import_records([self.record(read_url="https://u:pw@example.test/a",
                                               pdf_url="https://example.test/a?token=secret")])
        article = self.store.get_article("catalogue:one")
        self.assertIsNone(article["read_url"])
        self.assertIsNone(article["pdf_url"])
        with self.store._connect() as con:
            raw = con.execute("SELECT raw_metadata_json FROM articles").fetchone()[0]
        self.assertNotIn("pw@", raw)
        self.assertNotIn("token=secret", raw)

    def test_bounded_text_and_null_issue_topic_group(self):
        self.store.import_records([
            self.record(article_id="a", year=None, issue=None, text="alpha " * 5000),
            self.record(article_id="b", text="alpha beta"),
        ])
        article = self.store.get_article("a", max_chars=50)
        self.assertEqual(len(article["text"]), 50)
        self.assertTrue(article["text_truncated"])
        result = self.store.get_topic_statistics("alpha")
        self.assertEqual(result["matching_records"], 2)
        self.assertEqual(sum(row["records"] for row in result["by_issue"]), 2)
        self.assertNotIn("text", self.store.search_articles("alpha")["items"][0])

    def test_empty_catalogue_title_preserved_and_flagged(self):
        self.store.import_records([self.record(title="", record_type="catalog_entry")])
        article = self.store.get_article("catalogue:one")
        self.assertEqual(article["title"], "")
        self.assertTrue(article["provenance"]["empty_title"])
        with self.assertRaises(ValueError):
            self.store.import_records([self.record(title="", record_type="article")])

    def test_coverage_filter_applies_before_count_and_pagination(self):
        self.store.import_records([
            self.record(article_id="m1", text=""),
            self.record(article_id="m2", text=""),
            self.record(article_id="f1", text="Full text alpha"),
            self.record(article_id="f2", text="Full text beta"),
        ])
        matches = self.store.search_articles(coverage="fulltext", limit=1, offset=1)
        self.assertEqual(matches["total"], 2)
        self.assertEqual(len(matches["items"]), 1)
        self.assertTrue(matches["items"][0]["has_fulltext"])
        self.assertEqual(self.store.search_articles(coverage="metadata")["total"], 2)
        with self.assertRaises(ValueError):
            self.store.search_articles(coverage="unknown")

    def test_refreshed_csv_retains_verified_pdf_content_and_mapping(self):
        catalogue = self.root / "catalogue.csv"
        def write_catalogue(title, labels):
            with catalogue.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=["record_id", "article_id", "title", "year", "issue", "pages"], delimiter=";")
                writer.writeheader()
                writer.writerow({"record_id": "catalogue:one", "article_id": "1234567890123456789",
                                 "title": title, "year": "2026", "issue": "1", "pages": labels})
        write_catalogue("Original catalogue title", "42-43")
        self.store.import_csv(catalogue)
        write_test_pdf(self.archive / "test.pdf", ["Retained fulltext gamma", "Retained fulltext delta"])
        self.store.import_pdf_manifest(self.manifest([
            {"article_id": "catalogue:one", "pdf_start": 1, "pdf_end": 2,
             "pages_printed": "42-43", "printed_pages": {"1": "42", "2": "43"}}]))
        old = self.store.get_article("catalogue:one")
        write_catalogue("Updated catalogue title", "44-45")
        result = self.store.import_csv(catalogue)
        refreshed = self.store.get_article("catalogue:one")
        self.assertEqual(refreshed["title"], "Updated catalogue title")
        for field in ("text", "source_file", "pdf_start", "pdf_end", "pages", "pages_printed", "extraction_status"):
            self.assertEqual(old[field], refreshed[field], field)
        self.assertEqual(result["fulltext_records"], 1)
        self.assertEqual(self.store.search_articles("gamma")["total"], 1)
        self.assertEqual(refreshed["provenance"]["metadata_update_conflicts"]["pages_printed"]["catalogue"], "44-45")
        repeated = self.store.import_csv(catalogue)
        self.assertEqual((repeated["imported"], repeated["unchanged"]), (0, 1))


if __name__ == "__main__":
    unittest.main()
