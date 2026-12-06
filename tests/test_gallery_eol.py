"""Every file hashed in the design-gallery manifest must be checked out byte-exact (-text),
otherwise Windows (core.autocrlf) changes its SHA-256 and test_design_gallery fails."""
from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "prototypes" / "design-gallery" / "designs.manifest.js"
CATALOG = "docs/concepts/2026-10-13/catalog.json"


def hashed_paths() -> set[str]:
    text = MANIFEST.read_text(encoding="utf-8")
    data = json.loads(text.removeprefix("window.NEXUS_DESIGNS = ").rstrip().rstrip(";"))
    found: set[str] = {CATALOG}

    def walk(node: object) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("preview", "script") and isinstance(value, str):
                    found.add(value.replace("../../", ""))
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return found


class GalleryEolTests(unittest.TestCase):
    def test_hashed_files_are_not_eol_converted(self) -> None:
        paths = sorted(hashed_paths())
        out = subprocess.run(["git", "check-attr", "text", "--", *paths], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
        converted = [line for line in out.splitlines() if not line.endswith(": text: unset")]
        self.assertEqual(converted, [], "add these paths to .gitattributes with -text")


if __name__ == "__main__":
    unittest.main()
