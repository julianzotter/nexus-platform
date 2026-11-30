#!/usr/bin/env python3
"""Build a v2 work-order receipt from GitHub and (optionally) PUT it to the private data point.

Default is a dry run that prints the JSON. --send needs NEXUS_SITES_TOKEN (Sites service access,
sent as OAI-Sites-Authorization: Bearer). The token is never printed or written.

Example: python tools/workorder_push.py --order WO-20261129-ID06-PANEL --writer ID06 --pr 146 --title "Konsolidierung 1"
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone

ENDPOINT = "https://nexus-work-sync.julianzotter.chatgpt.site/api/v1/work-orders/"
REPO = "julianzotter/nexus-platform"


def gh(path: str) -> dict:
    """GitHub REST via the gh CLI (uses the caller's own credentials)."""
    out = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def build(order: str, writer: str, pr: int, title: str, review: str, approval: str) -> dict:
    p = gh(f"repos/{REPO}/pulls/{pr}")
    merged = bool(p.get("merged_at"))
    state = "MERGED" if merged else p["state"].upper()
    head = p["merge_commit_sha"] if merged else p["head"]["sha"]
    return {"version": 2, "order": order, "writer": writer, "title": title[:139],
            "checkedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "git": {"repo": REPO, "branch": p["base"]["ref"] if merged else p["head"]["ref"], "head": head,
                    "status": state, "pr": pr},
            "process": {"pr": state, "commit": head, "delivery": "NOT_OBSERVED", "ack": "NOT_OBSERVED",
                        "review": review, "approval": approval}}


def send(order: str, receipt: dict, token: str) -> tuple[int, str]:
    body = json.dumps(receipt, separators=(",", ":")).encode("utf-8")
    req = urllib.request.Request(ENDPOINT + order, data=body, method="PUT", headers={
        "Content-Type": "application/json", "Content-Length": str(len(body)), "X-Nexus-Sync": "verified-v2",
        "OAI-Sites-Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            return res.status, res.read().decode("utf-8", "replace")[:300]
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:300]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--order", required=True)
    ap.add_argument("--writer", required=True, help="role ID of the writing agent, e.g. ID06")
    ap.add_argument("--pr", type=int, required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--review", default="PENDING")
    ap.add_argument("--approval", default="OPEN", help="never set APPROVED without an ID01 record")
    ap.add_argument("--send", action="store_true")
    a = ap.parse_args(argv)
    receipt = build(a.order, a.writer, a.pr, a.title, a.review, a.approval)
    if not a.send:
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
        return 0
    token = os.environ.get("NEXUS_SITES_TOKEN")
    if not token:
        print("BLOCKED: NEXUS_SITES_TOKEN not set (Sites service access required)")
        return 2
    status, text = send(a.order, receipt, token)
    print(f"HTTP {status} {text}")
    return 0 if status == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
