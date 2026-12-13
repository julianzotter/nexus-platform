import json, sqlite3, subprocess, sys, tempfile, unittest
from pathlib import Path

class DeltaIngestCliTests(unittest.TestCase):
    def test_ingest_and_idempotent_replay_and_tombstone_pending(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); db=root/"ssot.sqlite"; report=root/"delta.json"
            payload={"generated_at_utc":"2026-12-13T05:00:00Z","events":[
              {"drive_file_id":"ID-1","rel_path":"docs/spec_v1.md","mime_type":"text/markdown","size_bytes":120,"delta_state":"ADDED","local_exists":False},
              {"drive_file_id":"ID-DEL","rel_path":"docs/old_draft.md","mime_type":"text/markdown","size_bytes":55,"delta_state":"TOMBSTONE_MISSING_IN_CURR","local_exists":False}
            ]}
            report.write_text(json.dumps(payload),encoding="utf-8")
            cli=Path(__file__).resolve().parents[1]/"scripts/nexus_cli.py"
            def run():
                return subprocess.run([sys.executable,"-X","utf8",str(cli),"delta-ingest","--db",str(db),"--delta-json",str(report)],
                    capture_output=True,text=True,check=True)
            out=json.loads(run().stdout)
            self.assertEqual(out["ingested_events"],2)
            self.assertEqual(out["tombstones_pending"],1)
            self.assertTrue(out["integrity_ok"])
            out2=json.loads(run().stdout)
            self.assertEqual(out2["ingested_events"],0)
            self.assertEqual(out2["duplicates_skipped"],2)
            con=sqlite3.connect(db)
            rows=con.execute("SELECT artifact_id,registry_status,release_gate FROM artifacts ORDER BY artifact_id").fetchall()
            events=con.execute("SELECT count(*) FROM registry_events").fetchone()[0]
            fts=con.execute("SELECT count(*) FROM artifacts_fts").fetchone()[0]
            con.close()
            self.assertEqual(rows,[("DRV-ID-1","DELTA_ADDED","NO_RELEASE_GO"),("DRV-ID-DEL","TOMBSTONE_PENDING","NO_RELEASE_GO")])
            self.assertEqual(events,2)
            self.assertEqual(fts,2)

if __name__=="__main__": unittest.main()
