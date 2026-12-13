import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from nexus_source import (
    NexusSSOTDatabase,
    reconcile_registries,
    prepare_drive_staging,
    refresh_discovery,
    find_in_discovery,
    compare_cloud_vs_mount,
)


class TestNexusSSOT(unittest.TestCase):
    def test_reconcile_by_id_and_sha256_not_name_only(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            db_path = tmp / "shadow.sqlite"
            p1 = tmp / "file-registry.jsonl"
            p2 = tmp / "FILE-REGISTRYX.JSONL"

            p1.write_text(
                json.dumps({"artifact_id": "ART-001", "canonical_name": "same_name.md", "sha256_raw": "a" * 64, "drive_file_id": "DRV-1"}) + "\n",
                encoding="utf-8",
            )
            p2.write_text(
                json.dumps({"artifact_id": "ART-001", "canonical_name": "same_name.md", "sha256_raw": "b" * 64, "drive_file_id": "DRV-2"}) + "\n",
                encoding="utf-8",
            )

            db = NexusSSOTDatabase(db_path)
            res = reconcile_registries(db, p1, p2)
            self.assertEqual(res["unique_artifact_ids"], 1)
            self.assertEqual(res["conflicts_count"], 1)
            self.assertTrue(db.integrity_check())

            sample = tmp / "sample_note.txt"
            sample.write_text("NEXUS test payload", encoding="utf-8")
            man = prepare_drive_staging([sample], tmp / "staging")
            self.assertEqual(man["staged_count"], 1)
            self.assertEqual(man["staged"][0]["readback_status"], "SHA256_VERIFIED")
            db.close()

    def test_discovery_sidecar_and_cloud_reconcile(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mount_root = tmp / "MountDrive"
            sub = mount_root / "_developement" / "LLM-HISTORY-LOG"
            sub.mkdir(parents=True)
            f1 = sub / "log1.md"
            f1.write_text("hello nexus", encoding="utf-8")
            gdoc = sub / "notes.gdoc"
            gdoc.write_text("{}", encoding="utf-8")

            # Fake AnythingSearch.db aufbauen
            as_db = tmp / "AnythingSearch.db"
            conn = sqlite3.connect(as_db)
            conn.executescript(
                """
                CREATE TABLE Folders (Id INTEGER PRIMARY KEY, Path TEXT);
                CREATE TABLE Files (Id INTEGER PRIMARY KEY, Name TEXT, FolderId INTEGER, Ext TEXT, Size INTEGER, Modified INTEGER, IsFolder INTEGER);
                """
            )
            conn.execute("INSERT INTO Folders VALUES (1, ?)", (str(sub).replace("MountDrive", "mountdrive"),))
            conn.execute("INSERT INTO Files VALUES (1, 'log1.md', 1, 'md', ?, 0, 0)", (f1.stat().st_size,))
            conn.execute("INSERT INTO Files VALUES (2, 'notes.gdoc', 1, 'gdoc', ?, 0, 0)", (gdoc.stat().st_size,))
            conn.commit()
            conn.close()

            disc_home = tmp / "DiscoveryHome"
            rep = refresh_discovery(disc_home, mount_root, as_db)
            self.assertEqual(rep["state"], "LOCAL_METADATA_ONLY")
            self.assertEqual(rep["counts"]["PATH_SIZE"], 2)

            found = find_in_discovery(disc_home, "log1.md")
            self.assertEqual(len(found["matches"]), 1)
            self.assertEqual(found["matches"][0][1], "PATH_SIZE")

            # Cloud-vs-Mount Abgleich testen (inkl. .gdoc & Formula-Injection-Schutz)
            cloud_dir = tmp / "cloud"
            cloud_dir.mkdir()
            (cloud_dir / "cloud4_0.json").write_text(
                json.dumps([
                    ["LOG1.MD", "ID-1", "text/markdown", f1.stat().st_size, True],
                    ["notes", "ID-2", "application/vnd.google-apps.document", None, True],
                    ["=evil.md", "ID-3", "text/markdown", 10, True],
                ]),
                encoding="utf-8",
            )
            out_csv = tmp / "Drive_Abgleich.csv"
            cres = compare_cloud_vs_mount(
                mount_sqlite=disc_home / "inventory.sqlite",
                cloud_dir=cloud_dir,
                base_root=mount_root / "_developement",
                targets=[(4, "LLM-HISTORY-LOG")],
                out_csv=out_csv,
            )
            self.assertEqual(cres["rows_written"], 3)
            csv_txt = out_csv.read_text(encoding="utf-8-sig")
            self.assertIn("Pfad und Größe", csv_txt)
            self.assertIn("Google-Objekt", csv_txt)
            self.assertIn("nur Cloud", csv_txt)
            self.assertIn("'=evil.md", csv_txt)


if __name__ == "__main__":
    unittest.main()
