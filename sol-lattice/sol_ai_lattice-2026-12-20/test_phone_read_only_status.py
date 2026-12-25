import copy
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from phone_read_only_status import (
    DEFAULT_REPORT,
    build_phone_status_view,
    main,
)


class PhoneReadOnlyStatusTests(unittest.TestCase):
    def setUp(self):
        self.report = json.loads(DEFAULT_REPORT.read_text(encoding="utf-8"))

    def test_checked_in_report_is_labeled_simulation_and_not_live(self):
        result = build_phone_status_view(self.report, "simulation-report.json")
        self.assertEqual(result["evidence_mode"], "simulation")
        self.assertEqual(result["source_revision"], None)
        self.assertEqual(result["source_verification"], "not_performed")
        self.assertIsNone(result["sample_observed_at"])
        self.assertEqual(result["freshness"], "unknown")
        self.assertEqual(result["network_connection"], "not_implemented")
        self.assertFalse(result["live_status_available"])
        self.assertFalse(result["control_available"])
        self.assertEqual(
            [frame["simulation_state"] for frame in result["frames"]],
            ["HOLD", "HOLD", "HOLD", "IDLE"],
        )
        self.assertTrue(all(frame["advisory_only"] for frame in result["frames"]))

    def test_minimized_view_omits_raw_scenario_and_record_fields(self):
        result = build_phone_status_view(self.report, "simulation-report.json")
        serialized = json.dumps(result)
        for excluded in (
            "scenario",
            '"input"',
            '"record"',
            "instance_id",
            "q9_grid",
            '"seal"',
            "simulated_authorization",
        ):
            self.assertNotIn(excluded, serialized)

    def test_unverified_source_summary_is_not_copied(self):
        report = copy.deepcopy(self.report)
        report["timeline"][0]["status"]["summary"] = "private report detail"
        result = build_phone_status_view(report, "simulation-report.json")
        self.assertNotIn("private report detail", json.dumps(result))
        self.assertEqual(
            result["frames"][0]["summary"], "Unverified simulation reports HOLD."
        )
        self.assertEqual(
            result["frames"][-1]["summary"], "Unverified simulation reports IDLE."
        )
        self.assertEqual(result["source_verification"], "not_performed")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["--input", str(path)]), 0)
            self.assertNotIn("private report detail", output.getvalue())

    def test_report_timestamps_do_not_create_sample_freshness(self):
        report = copy.deepcopy(self.report)
        report["sample_observed_at"] = "2026-12-25T00:00:00Z"
        report["generated_at"] = "2026-12-25T00:00:00Z"
        result = build_phone_status_view(report, "simulation-report.json")
        self.assertIsNone(result["sample_observed_at"])
        self.assertEqual(result["freshness"], "unknown")

    def test_untrusted_or_non_simulation_report_is_rejected(self):
        for marker in (False, "true", None):
            report = copy.deepcopy(self.report)
            report["simulation_only"] = marker
            with self.subTest(marker=marker):
                with self.assertRaises(ValueError):
                    build_phone_status_view(report, "report.json")

    def test_malformed_timeline_entry_is_rejected(self):
        report = copy.deepcopy(self.report)
        report["timeline"][0]["status"]["advisory_only"] = False
        with self.assertRaisesRegex(ValueError, "advisory_only"):
            build_phone_status_view(report, "report.json")

    def test_unhashable_state_value_is_rejected(self):
        report = copy.deepcopy(self.report)
        report["timeline"][0]["status"]["state"] = []
        with self.assertRaisesRegex(ValueError, "state must be HOLD or IDLE"):
            build_phone_status_view(report, "report.json")

    def test_malformed_data_quality_flag_is_rejected(self):
        report = copy.deepcopy(self.report)
        report["timeline"][0]["status"]["last_frame_data_quality_fault"] = "false"
        with self.assertRaisesRegex(ValueError, "data-quality flag"):
            build_phone_status_view(report, "report.json")

    def test_cli_prints_json_without_a_live_status_claim(self):
        output = StringIO()
        with redirect_stdout(output):
            result = main(["--input", str(DEFAULT_REPORT)])
        self.assertEqual(result, 0)
        status_view = json.loads(output.getvalue())
        self.assertFalse(status_view["live_status_available"])
        self.assertEqual(status_view["freshness"], "unknown")

    def test_cli_reports_missing_file_without_success_shaped_output(self):
        output = StringIO()
        error = StringIO()
        with redirect_stdout(output), redirect_stderr(error):
            result = main(["--input", str(DEFAULT_REPORT) + ".missing"])
        self.assertEqual(result, 2)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("Could not read simulation report", error.getvalue())

    def test_cli_rejects_ambiguous_and_nonstandard_json(self):
        samples = (
            ('{"simulation_only":false,"simulation_only":true}', "duplicate JSON key"),
            ('{"nested":{"state":"HOLD","state":"IDLE"}}', "duplicate JSON key"),
            ('{"value":NaN}', "non-standard JSON number"),
            ('{"value":Infinity}', "non-standard JSON number"),
            ('{"value":-Infinity}', "non-standard JSON number"),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            for content, expected in samples:
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    output, error = StringIO(), StringIO()
                    with redirect_stdout(output), redirect_stderr(error):
                        result = main(["--input", str(path)])
                    self.assertEqual(result, 2)
                    self.assertEqual(output.getvalue(), "")
                    self.assertIn(expected, error.getvalue())

    def test_cli_rejects_excessive_json_nesting_without_traceback(self):
        subsystem = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested.json"
            depth = max(10000, sys.getrecursionlimit() * 5)
            path.write_text('{"nested":' + "[" * depth + "0" + "]" * depth + "}",
                            encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(subsystem / "phone_read_only_status.py"),
                 "--input", str(path)],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("Could not read simulation report:", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_fresh_demo_report_is_formatted_without_live_or_control_claims(self):
        subsystem = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "simulation.json"
            demo = subprocess.run(
                [sys.executable, str(subsystem / "sol_lattice_demo.py"),
                 "--output", str(report_path)],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(demo.returncode, 0, demo.stderr)
            formatted = subprocess.run(
                [sys.executable, str(subsystem / "phone_read_only_status.py"),
                 "--input", str(report_path)],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(formatted.returncode, 0, formatted.stderr)
            view = json.loads(formatted.stdout)
            self.assertEqual(view["evidence_mode"], "simulation")
            self.assertEqual(view["source_verification"], "not_performed")
            self.assertEqual(view["network_connection"], "not_implemented")
            self.assertEqual(view["freshness"], "unknown")
            self.assertIsNone(view["sample_observed_at"])
            self.assertFalse(view["live_status_available"])
            self.assertFalse(view["control_available"])
            self.assertTrue(view["frames"])
            self.assertTrue(all(frame["advisory_only"] for frame in view["frames"]))


if __name__ == "__main__":
    unittest.main()
