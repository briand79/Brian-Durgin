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
    def test_exact_cli_shape(self):
        result = subprocess.run([sys.executable, "omega_bundle_runner.py", "--help"], cwd=pathlib.Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("--out-dir", result.stdout)
if __name__ == "__main__":
    unittest.main()
