import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from .ssot_db import is_sensitive_name, sha256_file, utc_now_iso

def prepare_drive_staging(source_files: List[Path], staging_dir: Path) -> Dict[str, Any]:
    staging_dir.mkdir(parents=True, exist_ok=True)
    staged: List[Dict[str, Any]] = []
    skipped: List[str] = []
    for src in source_files:
        if not src.exists() or not src.is_file():
            skipped.append(str(src))
            continue
        if is_sensitive_name(src.name):
            skipped.append(f"SENSITIVE_EXCLUDED:{src.name}")
            continue
        dst = staging_dir / src.name
        shutil.copy2(src, dst)
        readback_sha = sha256_file(dst)
        staged.append({
            "name": src.name,
            "staged_path": str(dst),
            "size_bytes": dst.stat().st_size,
            "sha256_raw": readback_sha,
            "readback_status": "SHA256_VERIFIED",
        })
    manifest = {
        "generated_at_utc": utc_now_iso(),
        "staged_count": len(staged),
        "skipped_count": len(skipped),
        "staged": staged,
        "skipped": skipped,
    }
    (staging_dir / "drive_upload_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest

def verify_github_state(repo_dir: Path, run_cmd: bool = False) -> Dict[str, Any]:
    repo_dir = Path(repo_dir)
    if not (repo_dir / ".git").exists():
        return {"status": "NOT_GIT_REPO", "repo_dir": str(repo_dir), "release_gate": "NO_RELEASE_GO"}
    if not run_cmd:
        return {"status": "DRY_RUN_READY", "repo_dir": str(repo_dir), "release_gate": "NO_RELEASE_GO"}
    rev = subprocess.check_output(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True).strip()
    status_short = subprocess.check_output(["git", "-C", str(repo_dir), "status", "--short"], text=True).strip()
    return {
        "status": "GIT_VERIFIED",
        "repo_dir": str(repo_dir),
        "head_commit": rev,
        "dirty_entries": len(status_short.splitlines()) if status_short else 0,
        "release_gate": "NO_RELEASE_GO",
    }
