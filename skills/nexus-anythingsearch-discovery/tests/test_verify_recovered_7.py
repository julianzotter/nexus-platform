import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from scripts.verify_recovered_7_originals import verify_recovered_7


class VerifyRecovered7Tests(unittest.TestCase):
    def make_case(self, root, files):
        for name, data in files.items():
            (root / name).write_bytes(data)
        items = [{"name": n, "bytes": len(d), "sha256_expected": hashlib.sha256(d).hexdigest()}
                 for n, d in files.items()]
        manifest = root / "RECOVERED_7_SHA256SUMS.json"
        manifest.write_text(json.dumps({"items": items}), encoding="utf-8")
        return manifest

    def test_exact_match_and_atomic_report(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            manifest = self.make_case(root, {"a.txt": b"alpha"})
            report = verify_recovered_7(root, manifest, root / "report.json")
            self.assertTrue(report["all_verified"])
            self.assertEqual(report["exact_match_count"], 1)
            self.assertTrue((root / "report.json").is_file())

    def test_size_mismatch_is_not_pass(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            manifest = self.make_case(root, {"a.txt": b"alpha"})
            (root / "a.txt").write_bytes(b"alpha!")
            report = verify_recovered_7(root, manifest)
            self.assertFalse(report["all_verified"])
            self.assertEqual(report["results"][0]["status"], "SIZE_MISMATCH")

    def test_missing_is_not_pass(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            manifest = self.make_case(root, {"a.txt": b"alpha"})
            (root / "a.txt").unlink()
            report = verify_recovered_7(root, manifest)
            self.assertEqual(report["results"][0]["status"], "MISSING")

    def test_case_insensitive_duplicate_is_ambiguous(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            manifest = self.make_case(root, {"a.txt": b"alpha"})
            # Separate subfolder: on case-insensitive file systems (Windows/NTFS, macOS)
            # writing A.TXT next to a.txt would overwrite it instead of creating a duplicate.
            (root / "sub").mkdir()
            (root / "sub" / "A.TXT").write_bytes(b"alpha")
            report = verify_recovered_7(root, manifest)
            self.assertEqual(report["results"][0]["status"], "AMBIGUOUS")

    def test_duplicate_manifest_names_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            digest = hashlib.sha256(b"x").hexdigest()
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"items": [
                {"name":"x.txt","bytes":1,"sha256_expected":digest},
                {"name":"X.TXT","bytes":1,"sha256_expected":digest}
            ]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_recovered_7(root, manifest)


if __name__ == "__main__":
    unittest.main()
