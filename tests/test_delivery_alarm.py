"""O2: end-to-end delivery alarm – positive outage evidence only (ID06, 2026-12-30)."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from scheduler_runtime import delivery_outage, inspect_workflow, WORKFLOWS
import monitor_repo as monitor

NOW = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)


def item(name: str, last_success_hours: float | None, status: str = "FAIL") -> dict:
    last = None if last_success_hours is None else (NOW - timedelta(hours=last_success_hours)).isoformat()
    return {"file": name, "status": status, "reason": "FIXTURE", "runs": [{"id": 1}], "last_success_at": last,
            "observed_since": (NOW - timedelta(days=20)).isoformat()}


def runtime(poll: float | None, delivery: float | None) -> dict:
    return {"status": "FAIL", "workflows": [item("nexus-drive-poll.yml", poll),
                                            item("nexus-delivery.yml", delivery)]}


class DeliveryAlarmTests(unittest.TestCase):
    def test_outage_since_18_december_is_fail(self):
        # Real pattern: last success 17.12., outage 18.12.-29.12.
        result = delivery_outage(runtime(11 * 24 + 12, 11 * 24 + 12), NOW)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("nexus-drive-poll.yml", result["reason"])

    def test_no_success_in_observed_window_is_fail(self):
        self.assertEqual(delivery_outage(runtime(None, 2), NOW)["status"], "FAIL")

    def test_recent_success_passes_even_if_scheduling_gaps(self):
        self.assertEqual(delivery_outage(runtime(23, 1), NOW)["status"], "PASS")

    def test_missing_metadata_is_unverified_not_outage(self):
        result = delivery_outage({"status": "ERROR", "workflows": []}, NOW)
        self.assertEqual(result["status"], "UNVERIFIED")
        broken = {"workflows": [item("nexus-drive-poll.yml", 1, status="ERROR"),
                                item("nexus-delivery.yml", 1)]}
        self.assertEqual(delivery_outage(broken, NOW)["status"], "UNVERIFIED")

    def test_monitor_itself_is_never_an_alarm_input(self):
        rt = runtime(1, 1)
        rt["workflows"].append(item("nexus-monitor.yml", None))
        self.assertEqual(delivery_outage(rt, NOW)["status"], "PASS")

    def test_inspect_workflow_records_last_success(self):
        spec = next(s for s in WORKFLOWS if s[0] == "nexus-drive-poll.yml")
        meta = {"id": 7, "state": "active", "path": ".github/workflows/nexus-drive-poll.yml"}
        runs = [{"id": 10 + i, "workflow_id": 7, "run_attempt": 1, "event": "schedule",
                 "head_branch": "main", "head_sha": "b" * 40,
                 "created_at": (NOW - timedelta(hours=6 * i)).isoformat(), "status": "completed",
                 "conclusion": "failure" if i < 3 else "success", "html_url": "u"} for i in range(5)]
        calls = iter([meta, {"workflow_runs": runs}])
        result = inspect_workflow("o/r", spec, lambda _e: next(calls), NOW)
        self.assertEqual(result["last_success_at"], (NOW - timedelta(hours=18)).isoformat())

    def test_monitor_goes_red_and_annotates_on_outage(self):
        with tempfile.TemporaryDirectory() as directory:
            args = ["monitor", "--repository", "owner/repo", "--report-dir", directory]
            with patch.object(sys, "argv", args), \
                    patch.object(monitor, "validation_checks", return_value={"registry": {"status": "PASS"}}), \
                    patch.object(monitor, "inspect_prs", return_value={"status": "PASS"}), \
                    patch.object(monitor, "inspect_runtime", return_value=runtime(300, 300)), \
                    patch("sys.stdout") as out:
                self.assertEqual(monitor.main(), 1)
            printed = "".join(c.args[0] for c in out.write.call_args_list)
            self.assertIn("::error title=NEXUS delivery outage::", printed)
            report = json.loads((Path(directory) / "report.json").read_text())
            self.assertEqual(report["checks"]["delivery_e2e"]["status"], "FAIL")
            self.assertIn("Delivery alarm", (Path(directory) / "report.md").read_text())


if __name__ == "__main__":
    unittest.main()
