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
    def test_missing_source_tree_fails_before_creating_output(self):
        runner = Path(__file__).resolve().with_name("run_advanced_test.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "missing"
            report = Path(tmp) / "report.json"
            env = dict(os.environ, EVENT_HORIZON_ADVANCED_TEST_ROOT=str(root))
            result = subprocess.run(
                [sys.executable, str(runner), "--json-out", str(report)],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("EVENT_HORIZON_ADVANCED_TEST_ROOT", result.stderr)
            self.assertFalse(root.exists())
            self.assertFalse(report.exists())

    def test_missing_target_fails_before_creating_output(self):
        runner = Path(__file__).resolve().with_name("run_advanced_test.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "advanced"
            (root / "source_pull").mkdir(parents=True)
            target = Path(tmp) / "missing-target"
            env = dict(os.environ, EVENT_HORIZON_ADVANCED_TEST_ROOT=str(root))
            result = subprocess.run(
                [sys.executable, str(runner), "--target", str(target)],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Target directory does not exist", result.stderr)
            self.assertFalse((root / "tests").exists())

    def test_empty_source_tree_fails_before_creating_output(self):
        runner = Path(__file__).resolve().with_name("run_advanced_test.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "advanced"
            (root / "source_pull").mkdir(parents=True)
            env = dict(os.environ, EVENT_HORIZON_ADVANCED_TEST_ROOT=str(root))
            result = subprocess.run(
                [sys.executable, str(runner)],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("No Python source files", result.stderr)
            self.assertFalse((root / "tests").exists())

    def test_existing_source_tree_reaches_runner(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source_pull"
            source.mkdir()
            (source / "example.py").write_text("pass\n", encoding="utf-8")
            with mock.patch.object(run_advanced_test, "SRC", str(source)), \
                 mock.patch.object(sys, "argv", ["run_advanced_test.py"]), \
                 mock.patch.object(run_advanced_test.Runner, "run_all", return_value=[]) as run, \
                 redirect_stdout(io.StringIO()):
                run_advanced_test.main()
            run.assert_called_once_with()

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
                     for call in run.call_args_list if "env" in call.kwargs]
            self.assertEqual(len(paths), 10)
            self.assertEqual(paths[0], [
                os.path.join(target, "05_GATE05_Structure"),
                os.path.join(source, "05_GATE05_Structure"),
                os.path.join(target, "11_Master_Computer_Code"),
                os.path.join(source, "11_Master_Computer_Code"),
            ])
            self.assertEqual(paths[-1], [
                os.path.join(base, folder)
                for base in (target, source)
                for folder in ("11_Master_Computer_Code", "12_Formulas_Studies", "05_GATE05_Structure")
            ])


if __name__ == "__main__":
    unittest.main()
