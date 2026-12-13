"""ID06 ADDED-Replay-Regressionstest (Scratch, 2026-12-13).
Frage: Ueberschreibt ein wiederholtes ADDED-Ereignis einen bestehenden Konflikt
(CONFLICT_MANUAL_ID01) im Artefaktstatus? Soll: Nein - ein Konflikt darf nur von
ID01 manuell aufgeloest werden, nicht durch Replay/neues ADDED."""
import json, sqlite3, subprocess, sys, tempfile, unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts/nexus_cli.py"
EV_ADDED = {"drive_file_id": "ID-X", "rel_path": "docs/spec.md", "mime_type": "text/markdown",
            "size_bytes": 10, "delta_state": "ADDED", "local_exists": False}
EV_AMBIG = dict(EV_ADDED, delta_state="AMBIGUOUS_DUPLICATE_NAME")

def ingest(db, report_path, payload):
    report_path.write_text(json.dumps(payload), encoding="utf-8")
    p = subprocess.run([sys.executable, "-X", "utf8", str(CLI), "delta-ingest", "--db", str(db),
                        "--delta-json", str(report_path)], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def status(db):
    con = sqlite3.connect(db)
    try:
        return con.execute("SELECT registry_status FROM artifacts WHERE artifact_id='DRV-ID-X'").fetchone()[0]
    finally:
        con.close()

class AddedReplayConflictTests(unittest.TestCase):
    def test_identical_added_replay_keeps_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); db = root / "ssot.sqlite"
            rep_a = {"generated_at_utc": "2026-12-13T05:00:00Z", "events": [EV_ADDED]}
            rep_b = {"generated_at_utc": "2026-12-13T05:15:00Z", "events": [EV_AMBIG]}
            o1 = ingest(db, root / "a.json", rep_a); self.assertEqual(o1["ingested_events"], 1)
            o2 = ingest(db, root / "b.json", rep_b); self.assertEqual(o2["conflicts_detected"], 1)
            self.assertEqual(status(db), "CONFLICT_MANUAL_ID01")
            o3 = ingest(db, root / "a2.json", rep_a)          # byte-identical replay of report A
            self.assertEqual(o3["ingested_events"], 0)
            self.assertEqual(o3["duplicates_skipped"], 1)
            self.assertEqual(status(db), "CONFLICT_MANUAL_ID01",
                             "Replay eines bereits gesehenen ADDED-Ereignisses hat den Konflikt ueberschrieben")

    def test_new_added_event_keeps_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); db = root / "ssot.sqlite"
            ingest(db, root / "b.json", {"generated_at_utc": "2026-12-13T05:15:00Z", "events": [EV_AMBIG]})
            self.assertEqual(status(db), "CONFLICT_MANUAL_ID01")
            ingest(db, root / "c.json", {"generated_at_utc": "2026-12-13T05:30:00Z",
                                         "events": [dict(EV_ADDED, size_bytes=11)]})
            self.assertEqual(status(db), "CONFLICT_MANUAL_ID01",
                             "Neues ADDED-Ereignis hat den offenen Konflikt ohne ID01-Entscheid ueberschrieben")

    def test_only_explicit_id01_resolution_changes_conflict(self):
        import sys as _s; _s.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from nexus_source.ssot_db import NexusSSOTDatabase
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); db = root / "ssot.sqlite"
            ingest(db, root / "b.json", {"generated_at_utc": "2026-12-13T05:15:00Z", "events": [EV_AMBIG]})
            d = NexusSSOTDatabase(db)
            try:
                with self.assertRaises(ValueError):
                    d.resolve_conflict_id01("DRV-ID-X", "CONFLICT_MANUAL_ID01")
                self.assertTrue(d.resolve_conflict_id01("DRV-ID-X", "DELTA_ADDED"))
                self.assertFalse(d.resolve_conflict_id01("DRV-ID-X", "DELTA_ADDED"))
            finally:
                d.close()
            self.assertEqual(status(db), "DELTA_ADDED")

if __name__ == "__main__":
    unittest.main()
