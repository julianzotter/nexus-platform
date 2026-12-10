"""Tests for tools/wo_done_lint.py (concept 0272 #2, RUN-3)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("wo_done_lint", ROOT / "tools" / "wo_done_lint.py")
lint = importlib.util.module_from_spec(spec)
sys.modules["wo_done_lint"] = lint
spec.loader.exec_module(lint)

GOOD = '---\nname: WO-1\ndone:\n  - check: "tests pass"\n    command: "pytest -q"\n---\n# body\n'


def write(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_pass_with_check_and_command(tmp_path: Path) -> None:
    result = lint.lint_file(write(tmp_path, "26_12_07_1200_ID06_WO-X_0001.md", GOOD))
    assert result["status"] == "PASS" and result["problems"] == []


@pytest.mark.parametrize("frontmatter, problem", [
    ("name: WO-1\n", "NO_DONE"),
    ("name: WO-1\ndone: []\n", "DONE_EMPTY_OR_NOT_LIST"),
    ("name: WO-1\ndone: tests green\n", "DONE_EMPTY_OR_NOT_LIST"),
    ("name: WO-1\ndone:\n  - just prose\n", "DONE_ITEM_1_NOT_MAPPING"),
    ("name: WO-1\ndone:\n  - check: tests pass\n", "DONE_ITEM_1_MISSING_COMMAND"),
    ("name: WO-1\ndone:\n  - check: ' '\n    command: pytest\n", "DONE_ITEM_1_MISSING_CHECK"),
])
def test_fail_cases(tmp_path: Path, frontmatter: str, problem: str) -> None:
    result = lint.lint_file(write(tmp_path, "a_WO-X.md", f"---\n{frontmatter}---\nbody\n"))
    assert result["status"] == "FAIL" and problem in result["problems"]


def test_yaml_error_and_missing_frontmatter(tmp_path: Path) -> None:
    bad = lint.lint_file(write(tmp_path, "x_WO-A.md", "---\nname: [unclosed\n---\n"))
    assert bad["problems"][0].startswith("YAML_ERROR")
    none = lint.lint_file(write(tmp_path, "x_WO-B.md", "# no frontmatter\n"))
    assert none["problems"] == ["NO_FRONTMATTER"]


def test_crlf_and_bom_frontmatter(tmp_path: Path) -> None:
    text = "﻿" + GOOD.replace("\n", "\r\n")
    assert lint.lint_file(write(tmp_path, "x_WO-C.md", text))["status"] == "PASS"


def test_non_work_orders_are_skipped(tmp_path: Path) -> None:
    assert lint.lint_file(write(tmp_path, "26_12_07_ID06_STATUSREPORT_0001.md", "---\nname: report\n---\n")) is None
    by_meta = lint.lint_file(write(tmp_path, "plain.md", "---\nname: WO-FROM-META\n---\n"))
    assert by_meta is not None and by_meta["problems"] == ["NO_DONE"]
    assert lint.WO_NAME.search("WORKFLOW_NOTES.md") is None


def test_template_passes_and_report_only_exit(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    template = ROOT / "work-orders" / "_WO_TEMPLATE.md"
    assert lint.lint_file(template)["status"] == "PASS"
    bad = write(tmp_path, "x_WO-D.md", "---\nname: WO-D\n---\n")
    assert lint.main([str(bad)]) == 0
    assert lint.main(["--strict", str(bad)]) == 1
    assert lint.main(["--strict", str(template)]) == 0
    assert "FAIL" in capsys.readouterr().out


def test_json_report_is_deterministic(tmp_path: Path) -> None:
    paths = [write(tmp_path, "b_WO-2.md", GOOD), write(tmp_path, "a_WO-1.md", "---\nname: WO-1\n---\n")]
    first, second = lint.build_report(sorted(paths)), lint.build_report(sorted(reversed(paths)))
    assert first == second and (first["pass"], first["fail"]) == (1, 1)
