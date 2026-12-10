"""Deterministic skill ZIP: SKILL.md + code files + MANIFEST.sha256 (sha256sum format).

Same inputs -> byte-identical ZIP (sorted entries, fixed timestamp 1980-01-01, fixed permissions).
Files are read from the working tree, or from a git revision with --ref (e.g. the v0.2.0 commit).

Usage:
  python tools/build_skill_zip.py --name nexus-rag-gate --version 0.2.1 \\
      --skill artifacts/skill-releases/nexus-rag-gate/0.2.1/SKILL.md \\
      --file tools/nexus_l1/gate.py --file tools/nexus_l1/cli.py --out dist/
Prints the ZIP path and its SHA-256. Exit 0 ok, 1 missing input. Never overwrites an existing ZIP.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPOCH = (1980, 1, 1, 0, 0, 0)


def read(path: str, ref: str | None) -> bytes:
    if ref:
        return subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:{path}"],
                              capture_output=True, check=True).stdout
    return (ROOT / path).read_bytes()


def build(name: str, version: str, skill: str, files: list[str], out_dir: Path, ref: str | None) -> Path:
    prefix = f"{name}-{version}/"
    entries = {prefix + "SKILL.md": read(skill, ref)}
    entries.update({prefix + f: read(f, ref) for f in files})
    manifest = "".join(f"{hashlib.sha256(b).hexdigest()}  {k[len(prefix):]}\n" for k, b in sorted(entries.items()))
    entries[prefix + "MANIFEST.sha256"] = manifest.encode("utf-8")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{name}_v{version}.zip"
    if target.exists():
        raise FileExistsError(f"{target} exists - R1: no overwrite")
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for arc, data in sorted(entries.items()):
            info = zipfile.ZipInfo(arc, date_time=EPOCH)
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    return target


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="build-skill-zip")
    ap.add_argument("--name", required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--skill", required=True, help="repo-relative SKILL.md")
    ap.add_argument("--file", action="append", default=[], help="repo-relative code file (repeatable)")
    ap.add_argument("--ref", help="git revision to read from instead of the working tree")
    ap.add_argument("--out", type=Path, default=Path("dist"))
    a = ap.parse_args(argv)
    try:
        z = build(a.name, a.version, a.skill, sorted(a.file), a.out, a.ref)
    except (FileNotFoundError, FileExistsError, subprocess.CalledProcessError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"{hashlib.sha256(z.read_bytes()).hexdigest()}  {z.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
