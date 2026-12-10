"""Exercise real CLI pipes under a legacy Windows output encoding on any OS."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.nexus_l1.pipeline import ingest

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/public/nexus_l1/sample_norm_synthetic.md"


class CliEncodingTest(unittest.TestCase):
    def setUp(self):
        self.out = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "tools.nexus_l1.cli", *args],
            cwd=ROOT,
            env={**os.environ, "PYTHONIOENCODING": "cp1252"},
            capture_output=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout.decode("utf-8"), result.stderr.decode("utf-8")

    def test_query_utf8_json(self):
        pkg = ingest(FIXTURE, "SYNTH", self.out)
        output, _ = self.cli("query", pkg, "Teilsicherheitsbeiwert")
        hit = json.loads(output)[0]
        self.assertEqual(hit["clause_id"], "SYNTH#2.4(1)")
        self.assertIn("γM", hit["text"])

    def test_check_utf8_block(self):
        pkg = ingest(FIXTURE, "SYNTH", self.out)
        output, _ = self.cli("check", pkg, "Test", "--cite", "SYNTH#γ", code=2)
        decision = json.loads(output)
        self.assertEqual(decision["status"], "BLOCK")
        self.assertIn("G2_UNKNOWN_CLAUSE:SYNTH#γ", decision["reasons"])

    def test_ingest_utf8_path(self):
        out = self.out / "Daten γ"
        output, _ = self.cli("ingest", FIXTURE, "--doc-id", "SYNTH", "--out", out)
        pkg = Path(output.strip())
        self.assertEqual(pkg.parent, out)
        self.assertTrue((pkg / "manifest.json").is_file())

    def test_utf8_diagnostic(self):
        output, error = self.cli("ingest", FIXTURE, "--doc-id", "SYNTH", "--classification", "γ", code=11)
        self.assertEqual(output, "")
        self.assertIn("invalid classification 'γ'", error)
