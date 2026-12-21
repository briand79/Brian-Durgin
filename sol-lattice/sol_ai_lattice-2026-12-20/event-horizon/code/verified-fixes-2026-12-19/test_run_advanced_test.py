from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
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


if __name__ == "__main__":
    unittest.main()
