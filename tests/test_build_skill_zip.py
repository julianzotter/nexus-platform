"""tools/build_skill_zip.py: deterministic bytes, manifest, no overwrite."""
from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

import pytest

from tools.build_skill_zip import build

ARGS = ("nexus-rag-gate", "9.9.9", "skills/nexus-rag-gate/SKILL.md", ["tools/nexus_l1/gate.py"])


def test_z01_deterministic_and_manifest(tmp_path: Path) -> None:
    a, b = build(*ARGS, tmp_path / "a", None), build(*ARGS, tmp_path / "b", None)
    assert a.read_bytes() == b.read_bytes()
    with zipfile.ZipFile(a) as z:
        man = z.read("nexus-rag-gate-9.9.9/MANIFEST.sha256").decode("utf-8").splitlines()
        for line in man:
            digest, name = line.split("  ", 1)
            assert hashlib.sha256(z.read(f"nexus-rag-gate-9.9.9/{name}")).hexdigest() == digest
    assert len(man) == 2


def test_z02_no_overwrite(tmp_path: Path) -> None:
    build(*ARGS, tmp_path, None)
    with pytest.raises(FileExistsError):
        build(*ARGS, tmp_path, None)
