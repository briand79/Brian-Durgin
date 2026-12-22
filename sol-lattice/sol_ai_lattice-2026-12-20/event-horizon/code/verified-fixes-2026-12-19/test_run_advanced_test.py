from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import run_advanced_test


class AdvancedRunnerTests(unittest.TestCase):
    def test_missing_and_empty_sources_fail_without_output(self):
        runner = Path(__file__).resolve().with_name("run_advanced_test.py")
        for empty in (False, True):
            with self.subTest(empty=empty), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "advanced"
                if empty:
                    (root / "source_pull").mkdir(parents=True)
                report = Path(tmp) / "report.json"
                env = dict(os.environ, EVENT_HORIZON_ADVANCED_TEST_ROOT=str(root))
                result = subprocess.run(
                    [sys.executable, str(runner), "--json-out", str(report)],
                    cwd=tmp, env=env, capture_output=True, text=True, timeout=30,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(
                    "No Python source files" if empty else "EVENT_HORIZON_ADVANCED_TEST_ROOT",
                    result.stderr,
                )
                self.assertFalse((root / "tests").exists())
                self.assertFalse(report.exists())

    def test_missing_target_fails_before_creating_output(self):
        runner = Path(__file__).resolve().with_name("run_advanced_test.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "advanced"
            (root / "source_pull").mkdir(parents=True)
            env = dict(os.environ, EVENT_HORIZON_ADVANCED_TEST_ROOT=str(root))
            result = subprocess.run(
                [sys.executable, str(runner), "--target", str(Path(tmp) / "missing")],
                cwd=tmp, env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Target directory does not exist", result.stderr)
            self.assertFalse((root / "tests").exists())

    def test_result_status_reflects_failures_and_empty_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source_pull"
            source.mkdir()
            (source / "example.py").write_text("pass\n", encoding="utf-8")
            for results, expected in (
                ([{"category": "test", "name": "ok", "passed": True, "detail": ""}], 0),
                ([{"category": "test", "name": "failed", "passed": False, "detail": ""}], 1),
                ([], 1),
            ):
                with self.subTest(expected=expected, results=results), \
                     mock.patch.object(run_advanced_test, "SRC", str(source)), \
                     mock.patch.object(sys, "argv", ["run_advanced_test.py", "--target", str(source)]), \
                     mock.patch.object(run_advanced_test.Runner, "run_all", return_value=results), \
                     redirect_stdout(io.StringIO()):
                    self.assertEqual(run_advanced_test.main(), expected)

    def test_subprocess_python_paths_use_platform_separator(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = str(Path(tmp) / "target")
            source = str(Path(tmp) / "source")
            result = SimpleNamespace(returncode=1, stdout="", stderr="failed")
            with mock.patch.object(run_advanced_test, "ROOT", tmp), \
                 mock.patch.object(run_advanced_test, "SRC", source), \
                 mock.patch.object(run_advanced_test.os, "pathsep", ";"), \
                 mock.patch.object(run_advanced_test.subprocess, "run", return_value=result) as run:
                run_advanced_test.Runner(target).cat1_code_and_build()
            paths = [call.kwargs["env"]["PYTHONPATH"].split(";")
                     for call in run.call_args_list
                     if "PYTHONPATH" in call.kwargs.get("env", {})
                     and "EH_OUT_DIR" not in call.kwargs["env"]]
            self.assertEqual(len(paths), 10)
            self.assertEqual(paths[0], [
                os.path.join(base, folder)
                for folder in ("05_GATE05_Structure", "11_Master_Computer_Code")
                for base in (target, source)
            ])
            self.assertEqual(paths[-1], [
                os.path.join(base, folder)
                for base in (target, source)
                for folder in ("11_Master_Computer_Code", "12_Formulas_Studies", "05_GATE05_Structure")
            ])
            steering = [call for call in run.call_args_list
                        if call.args[0][-1].endswith("steering_spin.py")]
            self.assertEqual(len(steering), 1)
            self.assertIn("EH_OUT_DIR", steering[0].kwargs["env"])
            self.assertFalse(Path(steering[0].kwargs["env"]["EH_OUT_DIR"]).exists())

    def test_relative_target_is_resolved_before_running(self):
        with tempfile.TemporaryDirectory(dir=os.getcwd()) as tmp:
            source = Path(tmp) / "source_pull"
            source.mkdir()
            (source / "example.py").write_text("pass\n", encoding="utf-8")
            with mock.patch.object(run_advanced_test, "SRC", str(source)), \
                 mock.patch.object(sys, "argv", ["run_advanced_test.py", "--target", os.path.relpath(source)]), \
                 mock.patch.object(run_advanced_test.Runner, "run_all", return_value=[]) as run, \
                 mock.patch.object(run_advanced_test.Runner, "__init__", return_value=None) as init, \
                 redirect_stdout(io.StringIO()):
                self.assertEqual(run_advanced_test.main(), 1)
            init.assert_called_once_with(str(source))
            run.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
