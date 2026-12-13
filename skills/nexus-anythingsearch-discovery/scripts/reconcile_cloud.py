"""CLI wrapper for Drive metadata-dump vs local mount reconciliation."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from nexus_source.discovery_sidecar import compare_cloud_vs_mount

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--mount-db", required=True)
    p.add_argument("--cloud-dir", required=True)
    p.add_argument("--base-root", default="G:/Meine Ablage/_developement")
    p.add_argument("--out-csv", required=True)
    p.add_argument("--out-json")
    p.add_argument("--target", action="append", default=[],
                   help="Repeat as INDEX:RELATIVE_FOLDER; default NEXUS focus folders")
    a = p.parse_args()
    targets=[]
    for item in a.target:
        idx, rel = item.split(":",1)
        targets.append((int(idx),rel))
    if not targets:
        targets=[
            (1,"USECASES/GPT-DATA-MANAGEMENT-BOARD/_DOWNLOAD"),
            (3,"LLM-LOCAL-SSOT/LLM-HISTORY-LOG"),
            (4,"LLM-HISTORY-LOG"),
        ]
    result=compare_cloud_vs_mount(
        mount_sqlite=Path(a.mount_db), cloud_dir=Path(a.cloud_dir),
        base_root=Path(a.base_root), targets=targets,
        out_csv=Path(a.out_csv),
        out_summary_json=Path(a.out_json) if a.out_json else None)
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
