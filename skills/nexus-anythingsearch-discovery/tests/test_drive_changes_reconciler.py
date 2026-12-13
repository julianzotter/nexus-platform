import json, tempfile, unittest
from pathlib import Path
from scripts.drive_changes_reconciler import poll_changes, classify_change, normalize_change

class TestDriveChanges(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(classify_change({"removed":True}),"REMOVED_FROM_SCOPE")
        self.assertEqual(classify_change({"file":{"trashed":True}}),"TRASHED")
        self.assertEqual(classify_change({"file":{"id":"x"}}),"UPSERT_CANDIDATE")
    def test_initialization_and_paged_poll_idempotent(self):
        with tempfile.TemporaryDirectory() as td:
            state=Path(td)/"state.json"; ledger=Path(td)/"events.jsonl"
            r=poll_changes(lambda t:{},lambda:"start-1",state,ledger)
            self.assertEqual(r["status"],"INITIALIZED")
            pages={
              "start-1":{"nextPageToken":"p2","changes":[{"fileId":"A","file":{"id":"A","name":"a.txt"}}]},
              "p2":{"newStartPageToken":"start-2","changes":[{"fileId":"B","removed":True}]}
            }
            r=poll_changes(lambda t:pages[t],lambda:"unused",state,ledger)
            self.assertEqual(r["changes_written"],2)
            self.assertEqual(json.loads(state.read_text())["page_token"],"start-2")
            r=poll_changes(lambda t:{"newStartPageToken":"start-3","changes":[{"fileId":"B","removed":True}]},lambda:"unused",state,ledger)
            self.assertEqual(r["changes_written"],0)
            rows=[json.loads(x) for x in ledger.read_text().splitlines()]
            self.assertEqual(len(rows),2)
            self.assertEqual(rows[1]["status"],"REMOVED_FROM_SCOPE")
    def test_no_checkpoint_advance_if_final_token_missing(self):
        with tempfile.TemporaryDirectory() as td:
            state=Path(td)/"state.json"; ledger=Path(td)/"events.jsonl"
            state.write_text(json.dumps({"page_token":"old"}))
            with self.assertRaises(RuntimeError):
                poll_changes(lambda t:{"changes":[{"fileId":"A","removed":True}]},lambda:"unused",state,ledger)
            self.assertEqual(json.loads(state.read_text())["page_token"],"old")
if __name__=="__main__": unittest.main()
