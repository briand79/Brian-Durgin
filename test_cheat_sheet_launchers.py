import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parent
SUBSYSTEM = ROOT / "sol-lattice" / "sol_ai_lattice-2026-12-20"


class CheatSheetLauncherTests(unittest.TestCase):
    def test_launchers_propagate_failures(self):
        for area in ("event-horizon", "lattice", "plane-omega-prime", "q9"):
            with self.subTest(area=area):
                path = SUBSYSTEM / area / "cheat-sheets" / "RUN_ME.py"
                spec = importlib.util.spec_from_file_location("launcher", path)
                launcher = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(launcher)
                result = subprocess.CompletedProcess([], 3)
                with mock.patch.object(launcher.subprocess, "run", return_value=result) as run:
                    self.assertEqual(launcher.main(), 3)
                self.assertEqual(run.call_count, 1)


@unittest.skipUnless(os.name == "nt", "Windows launcher")
class WindowsDemoLauncherTests(unittest.TestCase):
    def run_launcher(self, launcher, **kwargs):
        return subprocess.run(
            f'"{os.environ["COMSPEC"]}" /d /c call "{launcher}"',
            input="\n", capture_output=True, text=True, timeout=30, **kwargs,
        )

    def test_runs_from_another_directory_and_keeps_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project with spaces"
            target = root / "sol-lattice" / "sol_ai_lattice-2026-12-20"
            target.mkdir(parents=True)
            shutil.copy(ROOT / "RUN_SOL_LATTICE.cmd", root)
            for name in ("sol_lattice_demo.py", "sol_ai_lattice.py"):
                shutil.copy(SUBSYSTEM / name, target)
            result = self.run_launcher(root / "RUN_SOL_LATTICE.cmd", cwd=directory)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("simulated inputs only", result.stdout)
            self.assertIn("Press any key to close", result.stdout)

    def test_missing_simulation_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            launcher = Path(directory) / "RUN_SOL_LATTICE.cmd"
            shutil.copy(ROOT / launcher.name, launcher)
            result = self.run_launcher(launcher)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Simulation file not found", result.stdout)
            self.assertIn("Press any key to close", result.stdout)

    def test_missing_python_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "sol-lattice" / "sol_ai_lattice-2026-12-20"
            target.mkdir(parents=True)
            (target / "sol_lattice_demo.py").touch()
            shutil.copy(ROOT / "RUN_SOL_LATTICE.cmd", root)
            shutil.copy(Path(os.environ["SystemRoot"]) / "System32" / "where.exe", root)
            env = os.environ.copy()
            env["PATH"] = str(root)
            result = self.run_launcher(root / "RUN_SOL_LATTICE.cmd", cwd=root, env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Python was not found", result.stdout)
            self.assertIn("Press any key to close", result.stdout)

    def test_simulation_failure_preserves_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "sol-lattice" / "sol_ai_lattice-2026-12-20"
            target.mkdir(parents=True)
            (target / "sol_lattice_demo.py").write_text("raise SystemExit(7)\n")
            shutil.copy(ROOT / "RUN_SOL_LATTICE.cmd", root)
            result = self.run_launcher(root / "RUN_SOL_LATTICE.cmd")
            self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
            self.assertIn("did not finish successfully", result.stdout)


if __name__ == "__main__":
    unittest.main()
