"""Run tools/windows/nexus_work_writeback.ps1 against a temporary WORK folder.

Checks the report name pattern, UTF-8 without BOM, the NO_RELEASE_GO frontmatter,
the raw-byte SHA-256 readback and the fail-closed exit on a missing WORK folder.
Needs PowerShell (pwsh or Windows PowerShell); GitHub's ubuntu and windows runners ship it.
"""

import hashlib
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "windows" / "nexus_work_writeback.ps1"
SHELL = shutil.which("pwsh") or shutil.which("powershell")


@unittest.skipUnless(SHELL, "PowerShell not installed")
class NexusWorkWritebackTest(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run(
            [SHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args],
            capture_output=True, text=True, timeout=120,
        )

    def test_writes_report_with_readback(self):
        with tempfile.TemporaryDirectory() as td:
            work = Path(td) / "WORK"
            work.mkdir()
            missing_plugin = Path(td) / "no-plugin"
            result = self.run_script("-WorkRoot", str(work), "-PluginSrc", str(missing_plugin),
                                     "-PluginDriveDst", str(Path(td) / "dst"))
            self.assertEqual(result.returncode, 0, result.stderr)
            reports = list(work.iterdir())
            self.assertEqual(len(reports), 1)
            report = reports[0]
            self.assertRegex(report.name, r"^\d\d_\d\d_\d\d_\d{4}_ID04_POWERSHELL-WORK-WRITEBACK_LEDGER-PENDING\.md$")
            raw = report.read_bytes()
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), "report must be UTF-8 without BOM")
            text = raw.decode("utf-8")
            self.assertIn("release_gate: NO_RELEASE_GO", text)
            self.assertIn("NOT_COPIED", text)
            self.assertFalse((Path(td) / "dst").exists(), "no plugin copy without a plugin source")
            digest = hashlib.sha256(raw).hexdigest().upper()
            self.assertIn(digest, re.sub(r"\s+", "", result.stdout))

    def test_missing_work_root_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            result = self.run_script("-WorkRoot", str(Path(td) / "missing"))
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list(Path(td).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
