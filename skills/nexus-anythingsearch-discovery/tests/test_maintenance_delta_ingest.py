import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class MaintenanceDeltaIngestTests(unittest.TestCase):
    def test_runner_ingests_existing_delta_and_keeps_no_release_gate(self):
        txt=(ROOT/"scripts/run_nexus_maintenance_15m.ps1").read_text(encoding="utf-8")
        self.assertIn("$CloudDeltaJson",txt)
        self.assertIn("delta-ingest",txt)
        self.assertIn("Get-FileHash",txt)
        self.assertIn("NO_RELEASE_GO",txt)
        self.assertIn("throw",txt)
    def test_scheduler_passes_cloud_delta_on_install_and_runnow(self):
        txt=(ROOT/"scripts/register_nexus_scheduler_15m.ps1").read_text(encoding="utf-8")
        self.assertIn("[string]$CloudDeltaJson",txt)
        self.assertIn("-CloudDeltaJson",txt)
        self.assertIn('if ($Action -eq "RunNow")',txt)
        self.assertIn("Set-ScheduledTask",txt)
        self.assertIn("NO_RELEASE_GO",txt)
if __name__=="__main__": unittest.main()
