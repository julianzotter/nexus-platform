"""Synthetic in-memory tests. No web requests or real article URLs are used."""

from __future__ import annotations

import copy
import io
import json
import unittest
from unittest.mock import patch

from validate_index import main, parse_records, valid_url, validate_records


SOURCE = {"source_id": "src:synthetic:v1", "source_kind": "md",
          "source_sha256": "a" * 64, "source_locator": "synthetic in-memory fixture"}
ARTICLE = {"schema_version": "1.0", "record_id": "test:article:1", "record_type": "article",
           **SOURCE, "title": "Synthetic article", "evidence_status": "EXTRACTED",
           "priority": "UNRANKED", "url_status": "NONE", "html_id": "1234567890123456789"}


def changed(**updates: object) -> dict:
    row = copy.deepcopy(ARTICLE)
    row.update(updates)
    return row


class IndexTests(unittest.TestCase):
    def errors(self, record: dict, sources: list | None = None) -> str:
        return "\n".join(validate_records([record], sources if sources is not None else [SOURCE]))

    def test_valid_article(self) -> None:
        self.assertEqual(self.errors(changed()), "")

    def test_existing_csv_and_jsonl_source_kinds(self) -> None:
        for kind in ("csv", "jsonl"):
            source = dict(SOURCE, source_kind=kind)
            self.assertEqual(self.errors(changed(source_kind=kind), [source]), "")

    def test_article_url_requires_observed_evidence(self) -> None:
        row = changed(url="https://example.invalid/article", url_status="OBSERVED")
        for evidence in ("EXTRACTED", "OCR_REVIEWED"):
            with self.subTest(evidence=evidence):
                self.assertEqual(self.errors(dict(row, evidence_status=evidence)), "")
        for evidence in ("DERIVED", "UNVERIFIED", "LIVE_CHECKED"):
            with self.subTest(evidence=evidence):
                self.assertIn("observed article URL requires",
                              self.errors(dict(row, evidence_status=evidence)))

    def test_article_without_url_can_be_derived(self) -> None:
        for evidence in ("DERIVED", "UNVERIFIED"):
            with self.subTest(evidence=evidence):
                self.assertEqual(self.errors(changed(evidence_status=evidence)), "")

    def test_validation_preserves_inputs(self) -> None:
        rows, sources = [changed()], [copy.deepcopy(SOURCE)]
        originals = copy.deepcopy((rows, sources))
        self.assertEqual(validate_records(rows, sources), [])
        self.assertEqual((rows, sources), originals)

    def test_duplicate_record_id(self) -> None:
        errors = validate_records([changed(), changed()], [SOURCE])
        self.assertTrue(any("duplicate record_id" in error for error in errors))

    def test_known_source_and_hash(self) -> None:
        self.assertIn("unknown source_id", self.errors(changed(source_id="unknown")))
        self.assertIn("source_sha256 disagrees", self.errors(changed(source_sha256="b" * 64)))
        self.assertEqual(self.errors(changed(source_sha256="A" * 64)), "")
        self.assertIn("duplicate source_id", self.errors(changed(), [SOURCE, SOURCE]))

    def test_numeric_html_id_is_rejected(self) -> None:
        self.assertIn("html_id must remain", self.errors(changed(html_id=1234567890123456789)))

    def test_priority_is_editorial_not_evidence(self) -> None:
        self.assertIn("EDITORIAL", self.errors(changed(priority="P0")))
        self.assertEqual(self.errors(changed(priority="P0", priority_basis="EDITORIAL",
                                            priority_reason="Synthetic immediate need",
                                            evidence_status="UNVERIFIED")), "")

    def test_candidate_cannot_be_verified(self) -> None:
        row = changed(record_id="test:candidate:1", record_type="article_url_candidate",
                      article_record_id=ARTICLE["record_id"], url="https://example.invalid/article",
                      url_status="CANDIDATE", evidence_status="DERIVED")
        self.assertEqual(validate_records([changed(), row], [SOURCE]), [])
        row.update(url_status="VERIFIED", evidence_status="LIVE_CHECKED")
        errors = "\n".join(validate_records([changed(), row], [SOURCE]))
        self.assertIn("url_status must be CANDIDATE", errors)
        self.assertIn("candidate URL requires DERIVED", errors)

    def test_observed_softlink_domain_and_code(self) -> None:
        # 0000 is a syntax-only synthetic token; never resolve it.
        row = changed(record_type="softlink_observed", softlink_code="0000",
                      url="https://ct.de/0000", url_status="OBSERVED")
        self.assertEqual(self.errors(row), "")
        for url in ("https://cd.de/0000", "https://ct.de.example.invalid/0000",
                    "https://www.ct.de/0000", "https://ct.de/0000?x=1",
                    "https://ct.de/0001", "https://ct.de/abo"):
            with self.subTest(url=url):
                self.assertIn("exact https://ct.de/", self.errors(dict(row, url=url)))
        self.assertIn("observed link requires", self.errors(dict(row, evidence_status="DERIVED")))

    def test_redirect_requires_observation(self) -> None:
        row = changed(record_type="redirect_verified", url_status="VERIFIED",
                      evidence_status="LIVE_CHECKED", url="https://example.invalid/target",
                      redirect_from="https://ct.de/0000", softlink_code="0000",
                      checked_at="2026-01-01T10:00:00+01:00", http_status="200",
                      verification_evidence="synthetic capture, not a live check")
        self.assertEqual(self.errors(row), "")
        self.assertIn("timezone", self.errors(dict(row, checked_at="2026-01-01T10:00:00")))
        self.assertIn("2xx", self.errors(dict(row, http_status=404)))
        self.assertIn("verification_evidence", self.errors(dict(row, verification_evidence="")))

    def test_pdf_pages_and_ranges(self) -> None:
        source = dict(SOURCE, source_kind="pdf")
        row = changed(source_kind="pdf", printed_page="160-165", pdf_page=1)
        self.assertEqual(self.errors(row, [source]), "")
        self.assertIn("1-based", self.errors(dict(row, pdf_page=0), [source]))
        self.assertIn("reversed", self.errors(dict(row, printed_page="165-160"), [source]))
        self.assertIn("positive integer", self.errors(changed(issue=True)))

    def test_malformed_url(self) -> None:
        for value in ("javascript:alert(1)", "https://user:pass@example.invalid/x",
                      "https://example.invalid/a b", "https://example.invalid/%zz",
                      'https://example.invalid/"quoted"', "https://example.invalid/<tag>",
                      "https://", "https://example.invalid:99999/x"):
            with self.subTest(value=value):
                self.assertFalse(valid_url(value))

    def test_unresolved_article_link_and_unknown_field(self) -> None:
        self.assertIn("article_record_id", self.errors(changed(article_record_id="missing")))
        self.assertIn("unknown field verified", self.errors(changed(verified=True)))

    def test_nested_wrong_types_fail_without_crash(self) -> None:
        for key in ("record_type", "source_kind", "evidence_status", "priority", "source_id", "notes"):
            with self.subTest(key=key):
                self.assertTrue(self.errors(changed(**{key: []})))

    def test_csv_and_jsonl_in_memory(self) -> None:
        self.assertEqual(parse_records(io.StringIO("key,value\na,b\n"), ".csv"),
                         [{"key": "a", "value": "b"}])
        rows = parse_records(io.StringIO(json.dumps(ARTICLE) + "\n"), ".jsonl")
        self.assertEqual(validate_records(rows, [SOURCE]), [])

    def test_ambiguous_or_malformed_input(self) -> None:
        for value, suffix in (("a,a\nx,y\n", ".csv"), ("a,b\nx\n", ".csv"),
                              ('{"a":1,"a":2}\n', ".jsonl"), ("[]\n", ".jsonl"),
                              ("broken", ".jsonl"), ("x", ".txt")):
            with self.subTest(value=value, suffix=suffix):
                with self.assertRaises(ValueError):
                    parse_records(io.StringIO(value), suffix)

    def test_cli_reports_actual_counts_and_success(self) -> None:
        with patch("validate_index.read_records", side_effect=[[changed()], [SOURCE]]):
            with patch("sys.stdout", new_callable=io.StringIO) as stdout:
                result = main(["--index", "synthetic.jsonl", "--sources", "sources.jsonl"])
        report = json.loads(stdout.getvalue())
        self.assertEqual(result, 0)
        self.assertEqual(report["record_count"], 1)
        self.assertEqual(report["source_count"], 1)
        self.assertEqual(report["counts_by_type"], {"article": 1})

    def test_cli_validation_exit(self) -> None:
        with patch("validate_index.read_records", side_effect=[[changed(), changed()], [SOURCE]]):
            with patch("sys.stdout", new_callable=io.StringIO) as stdout:
                result = main(["--index", "synthetic.jsonl", "--sources", "sources.jsonl"])
        self.assertEqual(result, 1)
        self.assertEqual(json.loads(stdout.getvalue())["record_count"], 2)

    def test_cli_read_error_exit(self) -> None:
        with patch("validate_index.read_records", side_effect=OSError("synthetic read error")):
            with patch("sys.stdout", new_callable=io.StringIO) as stdout:
                result = main(["--index", "synthetic.jsonl", "--sources", "sources.jsonl"])
        self.assertEqual(result, 2)
        self.assertEqual(json.loads(stdout.getvalue())["status"], "INPUT_ERROR")


if __name__ == "__main__":
    unittest.main()
