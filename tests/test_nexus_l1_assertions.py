"""N1: quantity binding, package integrity. Synthetic text only, no norm content."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tools.nexus_l1.gate import IntegrityError, Package, check_claim, verify_package
from tools.nexus_l1.pipeline import ingest

SOURCE = """# 1 Testregel

## 1.1 Festigkeit

(1) Der Bemessungswert der Biegefestigkeit muss mit kmod = 0,8 und dem Teilsicherheitsbeiwert 1,3 ermittelt werden.

(2) Die Durchbiegung darf nicht größer als 20 mm sein.

(3) Die Höhe muss mindestens 120 mm betragen.

(4) Der Beiwert kmod beträgt ständig 0,60, mittel 0,80 und kurz 0,90.
"""
D = "TESTREGEL#1.1"


@pytest.fixture()
def pkg_dir(tmp_path: Path) -> Path:
    src = tmp_path / "r.md"
    src.write_text(SOURCE, encoding="utf-8")
    return Path(ingest(src, "TESTREGEL", tmp_path / "p", "public"))


# Development cases: known while the rules were written.
DEV = [
    ("Der Teilsicherheitsbeiwert für die Biegefestigkeit ist 1,3", 1, "PASS"),
    ("Der Teilsicherheitsbeiwert der Biegefestigkeit ist 0,8 und kmod = 1,3", 1, "BLOCK"),
    ("Die Durchbiegung darf größer als 20 mm sein", 2, "BLOCK"),
    ("Die Durchbiegung darf nicht größer als 20 cm sein", 2, "BLOCK"),
    ("Die Durchbiegung darf höchstens 20 mm sein", 2, "PASS"),
    ("Die Durchbiegung darf 20 mm nicht überschreiten", 2, "PASS"),
    ("Der Beiwert kmod beträgt kurz 0,80", 4, "REVIEW"),
]


@pytest.mark.parametrize("claim,para,want", DEV)
def test_n1_assertions(pkg_dir: Path, claim: str, para: int, want: str) -> None:
    d = check_claim(Package(pkg_dir), claim, [f"{D}({para})"])
    assert d.status == want, d.reasons


def test_n1_tampered_package_rejected(pkg_dir: Path) -> None:
    f = pkg_dir / "clauses.jsonl"
    f.write_text(f.read_text(encoding="utf-8").replace("1,3", "1,1"), encoding="utf-8")
    with pytest.raises(IntegrityError, match="FILE_HASH_MISMATCH"):
        Package(pkg_dir)


def test_n1_missing_file_and_root(pkg_dir: Path, tmp_path: Path) -> None:
    copy = tmp_path / "copy"
    shutil.copytree(pkg_dir, copy)
    (copy / "bm25.json").unlink()
    with pytest.raises(IntegrityError, match="FILE_MISSING"):
        Package(copy)
    m = json.loads((pkg_dir / "manifest.json").read_text(encoding="utf-8"))
    assert verify_package(pkg_dir, m["root_hash"])
    with pytest.raises(IntegrityError, match="ROOT_NOT_EXPECTED"):
        Package(pkg_dir, expected_root="0" * 64)
    m["classification"] = "restricted"
    (pkg_dir / "manifest.json").write_text(json.dumps(m), encoding="utf-8")
    with pytest.raises(IntegrityError, match="ROOT_HASH_MISMATCH"):
        Package(pkg_dir)
