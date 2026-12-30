"""NEXUS-ROLES v1.4 consistency: governance entrypoints, public projection of Manifest §4 and the capability matrix."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOV = ROOT / "governance" / "current"
ADOPTION = GOV / "ROLE-ADOPTION-v1.4.md"
SOURCE_SHA256 = "10ed939b59bda4d106b6388312a09bdec725a72f440774567cf639cad4557ba1"
MATRIX = ROOT / "registry" / "roles" / "role_capability_matrix.json"
VERSION = "NEXUS-ROLES-v1.4"
CAP_COLS = ("drive_read", "drive_write", "github_read", "github_write", "merge")
STALE = [
    re.compile(r"ChatGPT Private\s*\\?=\s*ID02"),
    re.compile(r"ID02\s*[—-]+\s*ChatGPT Private"),
    re.compile(r"ID03 bleibt ChatGPT Assistant / Peer Reviewer"),
]
HIST_HEADING = re.compile(r"HISTORICAL|SUPERSEDED|STALE|Originalinhalt", re.I)


def current_text(text: str) -> str:
    """Drop <details> blocks and Markdown sections whose heading marks them historical."""
    text = re.sub(r"<details>.*?</details>", "", text, flags=re.S)
    out, skip_level = [], 0
    for line in text.splitlines():
        m = re.match(r"^(#+)\s", line)
        if m:
            level = len(m.group(1))
            if skip_level and level <= skip_level:
                skip_level = 0
            if not skip_level and HIST_HEADING.search(line):
                skip_level = level
        if not skip_level:
            out.append(line)
    return "\n".join(out)


class RoleRegisterConsistency(unittest.TestCase):
    def setUp(self) -> None:
        self.matrix = json.loads(MATRIX.read_text(encoding="utf-8"))

    def test_entrypoints_declare_v14(self) -> None:
        for path in [ROOT / "AGENTS.md", ADOPTION]:
            self.assertIn(VERSION, path.read_text(encoding="utf-8"), path.name)

    def test_no_stale_mapping_outside_historical_sections(self) -> None:
        paths = [ROOT / "AGENTS.md", *sorted(GOV.glob("*.md"))]
        copilot = ROOT / ".github" / "copilot-instructions.md"
        if copilot.exists():
            paths.append(copilot)
        for path in paths:
            body = current_text(path.read_text(encoding="utf-8"))
            for pattern in STALE:
                self.assertIsNone(pattern.search(body), f"{path.name}: {pattern.pattern}")

    def test_adoption_pins_the_complete_canonical_source(self) -> None:
        authority = self.matrix["role_authority"]
        self.assertEqual(authority["repo_path"], ADOPTION.relative_to(ROOT).as_posix())
        self.assertEqual(authority["hash_scope"], "full_manifest_bytes")
        self.assertEqual(authority["source_sha256"], SOURCE_SHA256)
        self.assertIn(SOURCE_SHA256, current_text(ADOPTION.read_text(encoding="utf-8")))

    def test_every_role_key_appears_in_public_section4_projection(self) -> None:
        sec = current_text(ADOPTION.read_text(encoding="utf-8"))
        for role in self.matrix["roles"]:
            self.assertRegex(sec, rf"{role['id']}\b[^\n]{{0,48}}{re.escape(role['manifest_key'])}", role["id"])
        self.assertRegex(sec, r"ID08\b[^\n]*LM Studio")
        self.assertIn("ID93", sec)

    def test_v14_assignments(self) -> None:
        roles = {r["id"]: r for r in self.matrix["roles"]}
        self.assertEqual([r["id"] for r in self.matrix["roles"]], [f"ID{n:02d}" for n in range(1, 22)])
        expected_actors = [
            "Human-AI", "ChatGPT Business", "ChatGPT Private", "Gemini", "Perplexity",
            "Claude", "DeepSeek", "Ollama + LM Studio", "legacy DeepSeek alias", "Meta AI",
            "Microsoft 365 Copilot", "Kimi", "NexusAI Dot – Private", "OpenAI Codex",
            "GitHub Copilot", "Google Antigravity", "Augment Code", "OpenClaw", "Mistral", "Kilo Code",
            "NexusAI Dot – Business",
        ]
        self.assertEqual([r["actor"] for r in self.matrix["roles"]], expected_actors)
        for key, role in roles.items():
            expected = {"ID08": "OPTIONAL", "ID09": "INACTIVE", "ID10": "INACTIVE"}.get(key, "ACTIVE")
            self.assertEqual(role["status"], expected, key)
            if expected == "INACTIVE":
                self.assertTrue(all(role[c] == "NONE" for c in CAP_COLS), key)
        self.assertTrue(set(roles).isdisjoint(self.matrix["invalid_ids"]))
        self.assertIn("Chief Orchestrator", roles["ID03"]["function"])
        self.assertIn("ID93", self.matrix["invalid_ids"])
        self.assertEqual(self.matrix["role_register_version"], VERSION)

    def test_identified_actors_are_not_unassigned_runtimes(self) -> None:
        for item in self.matrix["runtimes_without_role_id"]:
            for role in self.matrix["roles"][10:]:
                self.assertNotIn(role["manifest_key"].casefold(), item["runtime"].casefold())

    def test_panel_contains_every_role_once_with_current_status(self) -> None:
        panel = json.loads((MATRIX.parent / "panel_roles.json").read_text(encoding="utf-8"))
        self.assertEqual(panel["role_register_version"], VERSION)
        self.assertEqual(panel["matrix_version"], self.matrix["version"])
        rows = [row for row in panel["roles"] if row[0] != "—"]
        expected = {"ID01": "OWNER", "ID08": "AVAILABLE", "ID09": "UNASSIGNED", "ID10": "UNASSIGNED"}
        self.assertEqual([r[0] for r in rows], [r["id"] for r in self.matrix["roles"]] + ["ID93"])
        for row, role in zip(rows, self.matrix["roles"]):
            self.assertEqual(row[:3], [role["id"], role["actor"], role["function"]])
            self.assertEqual(row[-1], expected.get(role["id"], "ACTIVE"), role["id"])
        self.assertEqual(rows[-1][-1], "INVALID")

    def test_source_check_rejects_unrelated_input(self) -> None:
        tool = ROOT / "tools" / "render_role_matrix.py"
        result = subprocess.run([sys.executable, str(tool), "--verify-source", str(MATRIX), "--check"],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Canonical manifest SHA-256 mismatch", result.stderr)

    def test_v14_dot_assistants_and_next_free_id(self) -> None:
        roles = {r["id"]: r for r in self.matrix["roles"]}
        self.assertIn("ID03", roles["ID13"]["function"])
        self.assertIn("ID02", roles["ID21"]["function"])
        self.assertNotIn("ID22", roles)
        sec = current_text(ADOPTION.read_text(encoding="utf-8"))
        self.assertIn("ID22", sec)
        self.assertEqual(sorted(p.name for p in GOV.glob("ROLE-ADOPTION-*.md")), [ADOPTION.name])

    def test_public_matrix_omits_private_references(self) -> None:
        self.assertNotIn("drive_id", self.matrix["role_authority"])
        for path in (ADOPTION, MATRIX, MATRIX.parent / "panel_roles.json",
                     ROOT / "governance" / "ROLE-ID-CAPABILITY-MATRIX-v1.4.md"):
            self.assertNotRegex(path.read_text(encoding="utf-8"),
                                r"(?i)(?:gdrive:|(?:drive|docs)\.google\.com/|[\w.+-]+@[\w.-]+\.[a-z]{2,})", path.name)

    def test_capability_values_use_legend(self) -> None:
        allowed = set(self.matrix["legend"])
        for r in self.matrix["roles"]:
            for col in CAP_COLS:
                self.assertIn(r[col], allowed, f"{r['id']}.{col}")
            if "VERIFIED" in (r[c] for c in CAP_COLS):
                self.assertRegex(r["evidence"], r"20\d\d-\d\d-\d\d", f"{r['id']}: VERIFIED needs dated evidence")

    def test_markdown_rendering_is_current(self) -> None:
        res = subprocess.run([sys.executable, str(ROOT / "tools" / "render_role_matrix.py"), "--check"],
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stdout)


if __name__ == "__main__":
    unittest.main()
