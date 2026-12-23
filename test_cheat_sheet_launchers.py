import importlib.util
from pathlib import Path
import subprocess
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


if __name__ == "__main__":
    unittest.main()
