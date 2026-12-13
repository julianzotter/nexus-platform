"""Idempotent Cloud-Delta ingestion into the NEXUS SQLite shadow SSOT.

All events are retained. Tombstone candidates are never treated as proof of
permanent deletion: they remain pending review until independently confirmed.
"""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path
from typing import Any, Dict, Optional
from .ssot_db import NexusSSOTDatabase, utc_now_iso

def _event_digest(source_label: str, event: Dict[str, Any]) -> str:
    canonical=json.dumps({"source":source_label,"event":event},ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def _artifact_id(event: Dict[str, Any], index: int) -> str:
    drive_id=str(event.get("drive_file_id") or event.get("file_id") or "").strip()
    if drive_id: return f"DRV-{drive_id}"
    rel=str(event.get("rel_path") or f"unknown-{index}").replace("\\","/").casefold()
    return "PATH-"+hashlib.sha256(rel.encode("utf-8")).hexdigest()[:16]

def _status(delta_state: str) -> str:
    state=delta_state.upper()
    if state.startswith("AMBIGUOUS"): return "CONFLICT_MANUAL_ID01"
    if state in {"TOMBSTONE_TRASHED","TRASHED"}: return "TOMBSTONE_TRASHED"
    if state.startswith("TOMBSTONE") or state in {"REMOVED","REMOVED_FROM_SCOPE","MISSING_IN_CURRENT_SCOPE"}:
        return "TOMBSTONE_PENDING"
    if state in {"ADDED","MODIFIED","UNCHANGED"}: return "DELTA_"+state
    return "SHADOW_CANDIDATE"

def ingest_cloud_delta_report(db: NexusSSOTDatabase, delta_report: Dict[str, Any],
                              source_label: str="cloud_delta_reconciler",
                              local_root: Optional[Path]=None) -> Dict[str, Any]:
    if not isinstance(delta_report,dict) or not isinstance(delta_report.get("events",[]),list):
        raise ValueError("Delta report must be an object with an events array")
    started=utc_now_iso()
    events=delta_report.get("events",[])
    inserted=duplicates=tombstones=conflicts=0
    db.conn.execute("BEGIN IMMEDIATE")
    try:
        # A partial unique index makes replay protection persistent across runs.
        db.conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS uq_registry_events_event_id ON registry_events(event_id) WHERE event_id IS NOT NULL")
        for idx,event in enumerate(events,1):
            if not isinstance(event,dict): raise ValueError(f"events[{idx-1}] must be an object")
            drive_id=str(event.get("drive_file_id") or event.get("file_id") or "").strip()
            rel_path=str(event.get("rel_path") or "").strip()
            if not drive_id and not rel_path:
                raise ValueError(f"events[{idx-1}] lacks drive_file_id and rel_path")
            art_id=_artifact_id(event,idx)
            state=str(event.get("delta_state") or "UNKNOWN").upper()
            reg_status=_status(state)
            tombstones += int(reg_status.startswith("TOMBSTONE"))
            conflicts += int(reg_status=="CONFLICT_MANUAL_ID01")
            canonical_name=Path(rel_path).name if rel_path else art_id
            local_exists=bool(event.get("local_exists",False))
            local_path=str(local_root/Path(rel_path)) if local_root and rel_path and local_exists else None
            raw_sha=event.get("local_sha256_raw")
            if raw_sha is not None and (not isinstance(raw_sha,str) or not re.fullmatch(r"[0-9a-fA-F]{64}",raw_sha)):
                raise ValueError(f"Invalid local_sha256_raw for {art_id}")
            event_id=_event_digest(source_label,event)
            # D-13: deduplicate BEFORE any artifact write; a byte-identical replay writes nothing.
            if db.conn.execute("SELECT 1 FROM registry_events WHERE event_id=?",(event_id,)).fetchone():
                duplicates+=1
                continue
            db.upsert_artifact({
                "artifact_id":art_id,"canonical_name":canonical_name,
                "artifact_type":f"cloud_delta:{event.get('mime_type') or 'unknown'}",
                "source_system":source_label,"local_path":local_path,
                "drive_file_id":drive_id or None,"drive_path":rel_path or None,
                "size_bytes":event.get("size_bytes"),"mtime_utc":event.get("modified_time_utc"),
                "sha256_raw":raw_sha,"registry_status":reg_status,
            }, commit=False)
            payload=json.dumps(event,ensure_ascii=False,sort_keys=True,separators=(",",":"))
            digest=hashlib.sha256(payload.encode("utf-8")).hexdigest()
            cur=db.conn.execute(
                """INSERT OR IGNORE INTO registry_events
                (event_id,artifact_id,event_source,event_type,payload_sha256,observed_at_utc,raw_json)
                VALUES (?,?,?,?,?,?,?)""",
                (event_id,art_id,source_label,state,digest,str(delta_report.get("generated_at_utc") or started),payload))
            if cur.rowcount: inserted+=1
            else: duplicates+=1
        finished=utc_now_iso()
        details={"events_seen":len(events),"events_inserted":inserted,"duplicates_skipped":duplicates,
                 "tombstones_pending":tombstones,"conflicts":conflicts,"release_gate":"NO_RELEASE_GO"}
        db.conn.execute(
            """INSERT OR REPLACE INTO sync_runs
            (run_id,component,status,started_at_utc,finished_at_utc,items_processed,conflicts_found,details_json)
            VALUES (?,?,?,?,?,?,?,?)""",
            ("delta-ingest-"+_event_digest(source_label,{"generated_at_utc":delta_report.get("generated_at_utc"),"events":events})[:24],
             "delta_ingest","WARN" if conflicts or tombstones else "PASS",started,finished,inserted,conflicts,json.dumps(details,ensure_ascii=False)))
        db.conn.commit()
    except Exception:
        db.conn.rollback()
        raise
    return {"events_seen":len(events),"ingested_events":inserted,"duplicates_skipped":duplicates,
            "tombstones_pending":tombstones,"conflicts_detected":conflicts,
            "integrity_ok":db.integrity_check(),"release_gate":"NO_RELEASE_GO"}

