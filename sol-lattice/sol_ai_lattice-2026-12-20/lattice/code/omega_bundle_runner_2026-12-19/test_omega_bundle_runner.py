import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import omega_bundle_runner as runner
class OmegaBundleRunnerTests(unittest.TestCase):
    def test_record_locked(self):
        self.assertEqual(runner.RECORD["wireguard_record"], "10.99.0.0/16")
        self.assertEqual(runner.RECORD["wireguard_retired"], "10.255.0.0/16")
        self.assertEqual(runner.RECORD["flash"], "REFUSED_DRY_RUN_ONLY")
        self.assertFalse(runner.RECORD["soc2_compliant"])
    def test_nft_structural(self):
        text = pathlib.Path(__file__).with_name("omega_nftables.nft").read_text(encoding="utf-8")
        self.assertTrue(runner.nft_structural_check(text)["passed"])
        self.assertFalse(runner.nft_structural_check(text.replace("10.99.0.0/16", "10.1.0.0/16"))["passed"])
    def test_timing_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = pathlib.Path(tmp) / "timing.json"
            report.write_text(json.dumps({"fmax": {"clk": {"max_freq": 31.5}}, "timing_violations": 0}), encoding="utf-8")
            self.assertTrue(runner.timing_check(report, 25)["passed"])
            report.write_text(json.dumps({"fmax": {"clk": {"max_freq": 20.0}}, "timing_violations": 0}), encoding="utf-8")
            self.assertFalse(runner.timing_check(report, 25)["passed"])
            report.write_text(json.dumps({"fmax": {"clk": {"achieved": 31.5}}, "timing_violations": 0}), encoding="utf-8")
            self.assertTrue(runner.timing_check(report, 25)["passed"])
            report.write_text(json.dumps({"fmax": {"clk": {"achieved": 20.0}}, "timing_violations": 0}), encoding="utf-8")
            self.assertFalse(runner.timing_check(report, 25)["passed"])
    def test_complete_verified_pin_map(self):
        lpf = pathlib.Path(__file__).with_name("constraints") / "ulx3s_v20.lpf"
        result = runner.lpf_pin_map_check(lpf)
        self.assertTrue(result["passed"], result)
        self.assertEqual(result["mapped"], 39)
    def test_pin_map_rejects_bad_site_and_duplicate_site(self):
        lpf = pathlib.Path(__file__).with_name("constraints") / "ulx3s_v20.lpf"
        text = lpf.read_text(encoding="utf-8")
        text = text.replace('LOCATE COMP "pwr_ok"        SITE "A7";', 'LOCATE COMP "pwr_ok"        SITE "C11";')
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "bad.lpf"
            path.write_text(text, encoding="utf-8")
            result = runner.lpf_pin_map_check(path)
        self.assertFalse(result["passed"])
        self.assertIn("duplicate_sites", result["errors"])
        self.assertIn("pwr_ok_expected_A7", result["errors"])
    def test_verify_manifest_tamper_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            staged = pathlib.Path(tmp)
            manifest = []
            for relative in runner.INPUTS:
                target = staged / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"omega-" + relative.encode("utf-8"))
                manifest.append({"path": relative, "bytes": target.stat().st_size, "sha256": runner.sha256_file(target)})
            self.assertTrue(runner.verify_manifest(manifest, staged)["passed"])
            victim = staged / runner.INPUTS[0]
            victim.write_bytes(victim.read_bytes() + b"tamper")
            result = runner.verify_manifest(manifest, staged)
            self.assertFalse(result["passed"])
            self.assertTrue(any("mismatch" in e for e in result["errors"]))
    def test_verify_only_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", tmp, "--verify-only"], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            summary = json.loads((pathlib.Path(tmp) / "omega_bundle_summary.json").read_text(encoding="utf-8"))
            self.assertTrue(summary["verify_only"])
            self.assertEqual([s["step"] for s in summary["steps"]], ["verify_manifest"])
    def test_strict_manifest_extra_missing_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            staged = pathlib.Path(tmp)
            manifest = []
            for relative in runner.INPUTS:
                target = staged / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"omega")
                manifest.append({"path": relative, "bytes": 5, "sha256": runner.sha256_file(target)})
            self.assertTrue(runner.strict_manifest_check(manifest, staged)["passed"])
            (staged / "extra.txt").write_bytes(b"x")
            result = runner.strict_manifest_check(manifest, staged)
            self.assertFalse(result["passed"])
            self.assertIn("extra.txt:extra_file", result["errors"])
            (staged / "extra.txt").unlink()
            (staged / runner.INPUTS[0]).unlink()
            result = runner.strict_manifest_check(manifest, staged)
            self.assertFalse(result["passed"])
            self.assertIn(runner.INPUTS[0] + ":missing_file", result["errors"])
    def test_verify_only_strict_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", tmp, "--verify-only", "--strict-manifest"], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    def test_json_report_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = pathlib.Path(tmp) / "report.json"
            result = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", tmp, "--verify-only", "--strict-manifest", "--json-report", str(report)], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            data = json.loads(report.read_text(encoding="utf-8"))
            self.assertTrue(data["all_passed"])
            self.assertTrue(data["verify_only"])
    def test_compare_report_exact_and_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = pathlib.Path(tmp) / "left.json"
            right = pathlib.Path(tmp) / "right.json"
            data = {"all_passed": True, "record": runner.RECORD, "steps": [{"step": "verify_manifest", "passed": True}], "manifest": [{"path": "a", "sha256": "x"}]}
            left.write_text(json.dumps(data), encoding="utf-8")
            right.write_text(json.dumps(data), encoding="utf-8")
            result = subprocess.run([sys.executable, "omega_bundle_runner.py", "compare-report", str(left), str(right)], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            data["all_passed"] = False
            right.write_text(json.dumps(data), encoding="utf-8")
            result = subprocess.run([sys.executable, "omega_bundle_runner.py", "--compare-report", str(left), str(right)], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("all_passed_mismatch", result.stdout)
    def test_allow_new_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            staged = pathlib.Path(tmp)
            manifest = []
            for relative in runner.INPUTS:
                target = staged / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"omega")
                manifest.append({"path": relative, "bytes": 5, "sha256": runner.sha256_file(target)})
            (staged / "new_artifact.txt").write_bytes(b"new")
            self.assertFalse(runner.strict_manifest_check(manifest, staged)["passed"])
            self.assertTrue(runner.strict_manifest_check(manifest, staged, True)["passed"])
            (staged / runner.INPUTS[0]).unlink()
            self.assertFalse(runner.strict_manifest_check(manifest, staged, True)["passed"])
            left = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "x"}]}
            right = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "x"}, {"path": "b", "sha256": "y"}]}
            self.assertFalse(runner.compare_reports(left, right)["passed"])
            self.assertTrue(runner.compare_reports(left, right, True)["passed"])
    def test_allow_removed_artifacts(self):
        left = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "x"}, {"path": "b", "sha256": "y"}]}
        right = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "x"}]}
        self.assertFalse(runner.compare_reports(left, right)["passed"])
        result = runner.compare_reports(left, right, allow_removed_artifacts=True)
        self.assertTrue(result["passed"], result)
        self.assertEqual(result["removed_artifacts"], ["b"])
        changed = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "z"}]}
        self.assertFalse(runner.compare_reports(left, changed, allow_removed_artifacts=True)["passed"])
        added = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "x"}, {"path": "c", "sha256": "w"}]}
        self.assertFalse(runner.compare_reports(left, added, allow_removed_artifacts=True)["passed"])
        self.assertTrue(runner.compare_reports(left, added, allow_new_artifacts=True, allow_removed_artifacts=True)["passed"])
        with tempfile.TemporaryDirectory() as tmp:
            staged = pathlib.Path(tmp)
            manifest = []
            for relative in runner.INPUTS:
                target = staged / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"omega")
                manifest.append({"path": relative, "bytes": 5, "sha256": runner.sha256_file(target)})
            (staged / runner.INPUTS[0]).unlink()
            self.assertFalse(runner.strict_manifest_check(manifest, staged)["passed"])
            self.assertTrue(runner.strict_manifest_check(manifest, staged, allow_removed_artifacts=True)["passed"])
            self.assertFalse(runner.verify_manifest(manifest, staged)["passed"])
            self.assertTrue(runner.verify_manifest(manifest, staged, allow_removed_artifacts=True)["passed"])
    def test_allow_removed_exact_cli_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "omega_stage"
            out.mkdir()
            baseline = out / "report.json"
            first = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", str(out), "--verify-only", "--json-report", str(baseline)], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            data = json.loads(baseline.read_text(encoding="utf-8"))
            data["manifest"].append({"path": "removed_artifact.txt", "bytes": 1, "sha256": "0" * 64})
            baseline.write_text(json.dumps(data), encoding="utf-8")
            denied = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", str(out), "--verify-only", "--compare-report", str(baseline), "--json-report", str(out / "report_next.json")], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(denied.returncode, 1, denied.stdout + denied.stderr)
            allowed = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", str(out), "--verify-only", "--compare-report", str(baseline), "--allow-removed-artifacts", "--json-report", str(out / "report_next.json")], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(allowed.returncode, 0, allowed.stdout + allowed.stderr)
            nxt = json.loads((out / "report_next.json").read_text(encoding="utf-8"))
            self.assertTrue(nxt["all_passed"])
            self.assertEqual(nxt["compare_report"]["removed_artifacts"], ["removed_artifact.txt"])
    def test_require_unchanged_allow_new(self):
        left = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "x"}]}
        added = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "x"}, {"path": "b", "sha256": "y"}]}
        result = runner.compare_reports(left, added, allow_new_artifacts=True, require_unchanged=True)
        self.assertTrue(result["passed"], result)
        self.assertEqual(result["unchanged_artifacts"], ["a"])
        changed = {"all_passed": True, "record": runner.RECORD, "steps": [], "manifest": [{"path": "a", "sha256": "z"}, {"path": "b", "sha256": "y"}]}
        result = runner.compare_reports(left, changed, allow_new_artifacts=True, require_unchanged=True)
        self.assertFalse(result["passed"])
        self.assertIn("unchanged_violation:a", result["errors"])
    def test_exit_code_on_drift_42(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "omega_stage"
            out.mkdir()
            baseline = out / "report.json"
            first = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", str(out), "--verify-only", "--json-report", str(baseline)], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            ok = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", str(out), "--verify-only", "--compare-report", str(baseline), "--allow-new-artifacts", "--require-unchanged", "--exit-code-on-drift", "42", "--json-report", str(out / "report_next.json")], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            data = json.loads(baseline.read_text(encoding="utf-8"))
            data["manifest"][0]["sha256"] = "0" * 64
            baseline.write_text(json.dumps(data), encoding="utf-8")
            drift = subprocess.run([sys.executable, "omega_bundle_runner.py", "--out-dir", str(out), "--verify-only", "--compare-report", str(baseline), "--allow-new-artifacts", "--require-unchanged", "--exit-code-on-drift", "42", "--json-report", str(out / "report_next.json")], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
            self.assertEqual(drift.returncode, 42, drift.stdout + drift.stderr)
            nxt = json.loads((out / "report_next.json").read_text(encoding="utf-8"))
            self.assertFalse(nxt["all_passed"])
            self.assertEqual(nxt["compare_report"]["exit_code_on_drift"], 42)
            self.assertTrue(nxt["compare_report"]["changed_artifacts"])
    def test_exact_cli_shape(self):
        result = subprocess.run([sys.executable, "omega_bundle_runner.py", "--help"], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("--out-dir", result.stdout)
        self.assertIn("--allow-removed-artifacts", result.stdout)
        self.assertIn("--require-unchanged", result.stdout)
        self.assertIn("--exit-code-on-drift", result.stdout)
if __name__ == "__main__":
    unittest.main()
