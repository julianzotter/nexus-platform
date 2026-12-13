import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
from nexus_source import (
    NexusSSOTDatabase,
    reconcile_registries,
    prepare_drive_staging,
    verify_github_state,
    sha256_file,
    utc_now_iso,
    refresh_discovery,
    find_in_discovery,
    compare_cloud_vs_mount,
    ingest_cloud_delta_report,
)

def run_maintenance_cycle(
    db_path: Path,
    primary_jsonl: Path | None,
    secondary_jsonl: Path | None,
    staging_dir: Path,
    stage_files: list[Path],
    repo_dir: Path | None,
) -> dict:
    started = utc_now_iso()
    db = NexusSSOTDatabase(db_path)

    reconcile_res = None
    if primary_jsonl and primary_jsonl.exists():
        reconcile_res = reconcile_registries(
            db,
            primary_jsonl,
            secondary_jsonl if (secondary_jsonl and secondary_jsonl.exists()) else None,
        )

    integrity_ok = db.integrity_check()
    db_sha256 = sha256_file(db_path) if db_path.exists() else None

    existing_stage_files = [p for p in stage_files if p.exists() and p.is_file()]
    if db_path.exists():
        existing_stage_files.append(db_path)

    staging_manifest = prepare_drive_staging(existing_stage_files, staging_dir)

    # Readback-Verifikation aller gestagten Dateien + DB-Snapshot
    readback_ok = all(
        item.get("readback_status") == "SHA256_VERIFIED"
        and Path(item["staged_path"]).exists()
        and sha256_file(Path(item["staged_path"])) == item["sha256_raw"]
        for item in staging_manifest.get("staged", [])
    )

    git_info = verify_github_state(repo_dir, run_cmd=False) if repo_dir else {"status": "SKIPPED"}

    conflicts = reconcile_res["conflicts_count"] if reconcile_res else 0
    overall_ok = integrity_ok and readback_ok and conflicts == 0
    status = "PASS" if overall_ok else ("WARN" if (integrity_ok and readback_ok) else "FAIL")

    summary = {
        "status": status,
        "started_at_utc": started,
        "finished_at_utc": utc_now_iso(),
        "sqlite_integrity_ok": integrity_ok,
        "sqlite_sha256_raw": db_sha256,
        "readback_verified_ok": readback_ok,
        "staged_count": staging_manifest["staged_count"],
        "reconcile": reconcile_res,
        "git_state": git_info,
        "release_gate": "NO_RELEASE_GO",
    }

    db.record_sync_run(
        run_id=f"maint-{started}",
        component="scheduled_maintenance_15m",
        status=status,
        started_at=started,
        finished_at=summary["finished_at_utc"],
        items_processed=staging_manifest["staged_count"],
        conflicts_found=conflicts,
        details=summary,
    )
    db.close()

    (staging_dir / "last_maintenance_report.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary

def main() -> int:
    parser = argparse.ArgumentParser(description="NEXUS AI-OS SSOT, Reconciliation, Drive-Sync, Maintenance & PR CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-db", help="Initialize SQLite SSOT database and run integrity check")
    p_init.add_argument("--db", required=True)

    p_rec = sub.add_parser("reconcile", help="Reconcile file-registry.jsonl and optional FILE-REGISTRYX.JSONL into SQLite SSOT")
    p_rec.add_argument("--db", required=True)
    p_rec.add_argument("--primary", required=True)
    p_rec.add_argument("--secondary", default=None)

    p_drv = sub.add_parser("stage-drive", help="Stage non-sensitive artifacts with SHA-256 readback manifest")
    p_drv.add_argument("--out", required=True)
    p_drv.add_argument("--files", nargs="+", required=True)

    p_gh = sub.add_parser("check-git", help="Check Git repository commit and working tree status")
    p_gh.add_argument("--repo", required=True)
    p_gh.add_argument("--execute", action="store_true")

    p_maint = sub.add_parser("maintenance", help="Run 15-minute maintenance cycle with SQLite integrity & SHA-256 readback check")
    p_maint.add_argument("--db", required=True)
    p_maint.add_argument("--primary", default=None)
    p_maint.add_argument("--secondary", default=None)
    p_maint.add_argument("--staging", required=True)
    p_maint.add_argument("--files", nargs="*", default=[])
    p_maint.add_argument("--repo", default=None)


    p_dref = sub.add_parser("discover-refresh", help="Run local mount vs AnythingSearch.db sidecar refresh")
    p_dref.add_argument("--home", default=str(Path.home() / "AppData/Local/NEXUS/Discovery"))
    p_dref.add_argument("--root", default="G:/Meine Ablage")
    p_dref.add_argument("--db", required=True)

    p_dfind = sub.add_parser("discover-find", help="Find exact basename in validated local discovery cache")
    p_dfind.add_argument("--home", default=str(Path.home() / "AppData/Local/NEXUS/Discovery"))
    p_dfind.add_argument("--name", required=True)

    p_crec = sub.add_parser("cloud-reconcile", help="Reconcile mount SQLite against Drive cloud*.json dumps")
    p_crec.add_argument("--mount-db", required=True)
    p_crec.add_argument("--cloud-dir", required=True)
    p_crec.add_argument("--base-root", default="G:/Meine Ablage/_developement")
    p_crec.add_argument("--out-csv", required=True)
    p_crec.add_argument("--out-json", default=None)

    p_delta = sub.add_parser("delta-ingest", help="Idempotently ingest Cloud-Delta JSON into SQLite shadow SSOT")
    p_delta.add_argument("--db", required=True)
    p_delta.add_argument("--delta-json", required=True)
    p_delta.add_argument("--source-label", default="cloud_delta_reconciler")
    p_delta.add_argument("--local-root", default=None)

    args = parser.parse_args()
    started = utc_now_iso()

    if args.command == "delta-ingest":
        delta_path = Path(args.delta_json)
        delta_obj = json.loads(delta_path.read_text(encoding="utf-8"))
        db = NexusSSOTDatabase(Path(args.db))
        try:
            result = ingest_cloud_delta_report(
                db, delta_obj, source_label=args.source_label,
                local_root=Path(args.local_root) if args.local_root else None,
            )
            ok = db.integrity_check()
        finally:
            db.close()
        result.update({"command":"delta-ingest","delta_json":str(delta_path),"integrity_ok":ok})
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0 if ok else 1

    if args.command == "init-db":
        db = NexusSSOTDatabase(Path(args.db))
        ok = db.integrity_check()
        db.record_sync_run("init-db", "ssot_db", "PASS" if ok else "FAIL", started, utc_now_iso(), 0, 0, {"integrity": ok})
        db.close()
        print(json.dumps({"command": "init-db", "integrity_ok": ok, "release_gate": "NO_RELEASE_GO"}, indent=2))
        return 0 if ok else 1

    if args.command == "reconcile":
        db = NexusSSOTDatabase(Path(args.db))
        res = reconcile_registries(
            db,
            Path(args.primary),
            Path(args.secondary) if args.secondary else None,
        )
        ok = db.integrity_check() and res["conflicts_count"] == 0
        db.record_sync_run("reconcile", "reconciler", "PASS" if ok else "WARN", started, utc_now_iso(), res["unique_artifact_ids"], res["conflicts_count"], res)
        db.close()
        print(json.dumps({**res, "integrity_ok": ok, "release_gate": "NO_RELEASE_GO"}, indent=2))
        return 0

    if args.command == "stage-drive":
        manifest = prepare_drive_staging([Path(p) for p in args.files], Path(args.out))
        print(json.dumps(manifest, indent=2))
        return 0

    if args.command == "check-git":
        info = verify_github_state(Path(args.repo), run_cmd=args.execute)
        print(json.dumps(info, indent=2))
        return 0

    if args.command == "maintenance":
        summary = run_maintenance_cycle(
            db_path=Path(args.db),
            primary_jsonl=Path(args.primary) if args.primary else None,
            secondary_jsonl=Path(args.secondary) if args.secondary else None,
            staging_dir=Path(args.staging),
            stage_files=[Path(p) for p in args.files],
            repo_dir=Path(args.repo) if args.repo else None,
        )
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0 if summary["status"] in ("PASS", "WARN") else 1


    if args.command == "discover-refresh":
        res = refresh_discovery(Path(args.home), Path(args.root), Path(args.db))
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "discover-find":
        res = find_in_discovery(Path(args.home), args.name)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "cloud-reconcile":
        targets = [
            (1, "USECASES/GPT-DATA-MANAGEMENT-BOARD/_DOWNLOAD"),
            (3, "LLM-LOCAL-SSOT/LLM-HISTORY-LOG"),
            (4, "LLM-HISTORY-LOG"),
        ]
        res = compare_cloud_vs_mount(
            mount_sqlite=Path(args.mount_db),
            cloud_dir=Path(args.cloud_dir),
            base_root=Path(args.base_root),
            targets=targets,
            out_csv=Path(args.out_csv),
            out_summary_json=Path(args.out_json) if args.out_json else None,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    return 1

if __name__ == "__main__":
    sys.exit(main())
