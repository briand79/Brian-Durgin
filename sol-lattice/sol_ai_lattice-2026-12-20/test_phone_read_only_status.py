import copy
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path

from phone_read_only_status import (
    DEFAULT_REPORT,
    build_phone_status_view,
    main,
    render_phone_status_html,
)


class PageInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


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

    def test_html_preview_is_offline_and_labels_unverified_data(self):
        report = copy.deepcopy(self.report)
        report["timeline"][0]["status"]["last_frame_data_quality_fault"] = True
        report["timeline"][1]["status"]["last_frame_data_quality_fault"] = False
        report["timeline"][2]["status"]["last_frame_data_quality_fault"] = None
        report["timeline"][0]["status"]["summary"] = "<script>private</script>"
        view = build_phone_status_view(report, '<img src="bad">{cards}.json')
        page = render_phone_status_html(view)
        self.assertIn("&lt;img src=&quot;bad&quot;&gt;{cards}.json", page)
        self.assertNotIn("private", page)
        for expected in (
            "Offline, unverified simulation only", "No phone connection is implemented",
            "Not performed", "Freshness", "Unknown", "Live status", "Unavailable",
            "Control", "Disabled", "IDLE is not operator approval",
            "Fault reported (unverified)", "No fault reported (unverified)",
            "Data quality: Unknown", "Simulation tick 1", "HOLD", "IDLE",
        ):
            self.assertIn(expected, page)

        inspector = PageInspector()
        inspector.feed(page)
        tags = {tag for tag, _ in inspector.elements}
        self.assertTrue(tags.isdisjoint({"script", "form", "input", "button", "iframe", "img", "link"}))
        for _, attrs in inspector.elements:
            self.assertTrue(set(attrs).isdisjoint({"src", "href", "action", "formaction"}))
        self.assertIn("default-src 'none'", page)
        self.assertNotIn("@import", page)
        self.assertNotIn("url(", page)

    def test_cli_html_export_rejects_bad_input_and_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "report.json"
            output_path = Path(directory) / "preview.html"
            report_path.write_text('{"simulation_only": false}', encoding="utf-8")
            output, error = StringIO(), StringIO()
            with redirect_stdout(output), redirect_stderr(error):
                result = main(["--input", str(report_path), "--html-output", str(output_path)])
            self.assertEqual(result, 2)
            self.assertFalse(output_path.exists())
            self.assertIn("Invalid simulation report", error.getvalue())

            report_path.write_text(json.dumps(self.report), encoding="utf-8")
            with redirect_stdout(StringIO()):
                self.assertEqual(main(["--input", str(report_path), "--html-output", str(output_path)]), 0)
            original = output_path.read_text(encoding="utf-8")
            self.assertIn("Offline, unverified simulation only", original)
            output, error = StringIO(), StringIO()
            with redirect_stdout(output), redirect_stderr(error):
                result = main(["--input", str(report_path), "--html-output", str(output_path)])
            self.assertEqual(result, 2)
            self.assertEqual(output.getvalue(), "")
            self.assertIn("Could not save simulation preview", error.getvalue())
            self.assertEqual(output_path.read_text(encoding="utf-8"), original)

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
            source_report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertIn("q9_full_grid", source_report["timeline"][0]["record"])
            self.assertNotIn("q9_full_grid", formatted.stdout)
            self.assertNotIn("q9_full_codeword", formatted.stdout)
            self.assertEqual(view["evidence_mode"], "simulation")
            self.assertEqual(view["source_verification"], "not_performed")
            self.assertEqual(view["network_connection"], "not_implemented")
            self.assertEqual(view["freshness"], "unknown")
            self.assertIsNone(view["sample_observed_at"])
            self.assertFalse(view["live_status_available"])
            self.assertFalse(view["control_available"])
            self.assertTrue(view["frames"])
            self.assertTrue(all(frame["advisory_only"] for frame in view["frames"]))

            preview_path = Path(directory) / "preview.html"
            preview = subprocess.run(
                [sys.executable, str(subsystem / "phone_read_only_status.py"),
                 "--input", str(report_path), "--html-output", str(preview_path)],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(preview.returncode, 0, preview.stderr)
            page = preview_path.read_text(encoding="utf-8")
            self.assertIn("Offline, unverified simulation only", page)
            self.assertIn("No phone connection is implemented", page)
            self.assertIn("Freshness</dt><dd>Unknown", page)
            for frame in view["frames"]:
                self.assertIn("Simulation tick {}".format(frame["tick"]), page)
                self.assertIn(frame["summary"], page)


if __name__ == "__main__":
    unittest.main()
