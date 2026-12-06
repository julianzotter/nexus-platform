"""Behaviour tests for integrations/claude-code-kit (Stop hook exit codes, settings shape)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1] / "integrations" / "claude-code-kit"
HOOK = KIT / ".claude" / "hooks" / "nexus_done_gate.py"


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


class DoneGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Path(tempfile.mkdtemp())
        (self.repo / "tests").mkdir()
        (self.repo / "tests" / "test_ok.py").write_text("def test_ok():\n    assert True\n")
        git(self.repo, "init", "-q")
        git(self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "add", ".")
        git(self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init")

    def tearDown(self) -> None:
        shutil.rmtree(self.repo, ignore_errors=True)

    def hook(self, event: dict) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(HOOK)], cwd=self.repo, input=json.dumps(event),
                              capture_output=True, text=True, timeout=120)

    def test_clean_tree_allows_stop(self) -> None:
        self.assertEqual(self.hook({}).returncode, 0)

    def test_failing_test_returns_2_with_reason(self) -> None:
        (self.repo / "tests" / "test_bad.py").write_text("def test_bad():\n    assert 1 == 2\n")
        r = self.hook({})
        self.assertEqual(r.returncode, 2)
        self.assertIn("pytest failed", r.stderr)

    def test_stop_hook_active_prevents_loop(self) -> None:
        (self.repo / "tests" / "test_bad.py").write_text("def test_bad():\n    assert 1 == 2\n")
        r = self.hook({"stop_hook_active": True})
        self.assertEqual(r.returncode, 0)
        self.assertIn("not done yet", r.stderr)

    def test_installed_kit_files_are_ignored(self) -> None:
        (self.repo / ".claude" / "hooks").mkdir(parents=True)
        (self.repo / ".claude" / "hooks" / "nexus_done_gate.py").write_text("x = 1\n")
        (self.repo / "tests" / "test_bad.py").write_text("def test_bad():\n    assert 1 == 2\n")
        git(self.repo, "add", "tests/test_bad.py")
        git(self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "bad")
        self.assertEqual(self.hook({}).returncode, 0)

    def test_baseline_known_failure_does_not_block(self) -> None:
        (self.repo / "tests" / "test_old.py").write_text("def test_old():\n    assert 1 == 2\n")
        git(self.repo, "add", "tests/test_old.py")
        git(self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "old")
        rec = subprocess.run([sys.executable, str(HOOK), "--record-baseline"], cwd=self.repo,
                             capture_output=True, text=True, timeout=120)
        self.assertIn("1 known failures", rec.stdout)
        (self.repo / "tests" / "test_more.py").write_text("def test_more():\n    assert True\n")
        self.assertEqual(self.hook({}).returncode, 0)
        (self.repo / "tests" / "test_new.py").write_text("def test_new():\n    assert 1 == 3\n")
        self.assertEqual(self.hook({}).returncode, 2)

    def test_passing_change_allows_stop(self) -> None:
        (self.repo / "tests" / "test_more.py").write_text("def test_more():\n    assert 2 == 2\n")
        self.assertEqual(self.hook({}).returncode, 0)


class SettingsTests(unittest.TestCase):
    def test_r1_deny_rules_and_stop_hook(self) -> None:
        s = json.loads((KIT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        deny = s["permissions"]["deny"]
        for rule in ("Bash(rm:*)", "mcp__Gmail__send_message", "mcp__Google_Drive__trash_file",
                     "mcp__Microsoft_365__outlook_send_mail"):
            self.assertIn(rule, deny)
        cmd = s["hooks"]["Stop"][0]["hooks"][0]["command"]
        self.assertIn("nexus_done_gate.py", cmd)


if __name__ == "__main__":
    unittest.main()
