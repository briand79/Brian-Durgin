from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from tools import setup_lattice


class SetupTests(unittest.TestCase):
    def test_core_setup_creates_usable_environment_without_downloading(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp) / "env"
            python = setup_lattice.setup(env)
            self.assertTrue(python.is_file())
            subprocess.run([str(python), "-c", "import json, unittest"], check=True)
            subprocess.run(
                [str(python), str(setup_lattice.SUBSYSTEM / "sol_lattice_demo.py")],
                check=True, capture_output=True, text=True,
            )
            self.assertEqual(setup_lattice.setup(env), python)

    def test_existing_non_environment_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "keep.txt"
            marker.write_text("keep", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "not a Python virtual environment"):
                setup_lattice.setup(tmp)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_optional_profiles_use_existing_requirements(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp)
            python = setup_lattice.environment_python(env)
            python.parent.mkdir(parents=True)
            python.touch()
            (env / "pyvenv.cfg").touch()
            version = subprocess.CompletedProcess([], 0, stdout="3.12\n")
            with mock.patch.object(setup_lattice.subprocess, "run", side_effect=[version, None]) as run:
                setup_lattice.setup(env, tests=True, cad=True, bitcoin=True)
            command = run.call_args_list[1].args[0]
            self.assertEqual(command[:4], [str(python), "-m", "pip", "install"])
            paths = [Path(command[i + 1]) for i, value in enumerate(command) if value == "-r"]
            self.assertEqual(len(paths), 3)
            self.assertTrue(all(path.is_file() for path in paths))

    def test_cad_rejects_an_unsupported_environment_before_installing(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp)
            python = setup_lattice.environment_python(env)
            python.parent.mkdir(parents=True)
            python.touch()
            (env / "pyvenv.cfg").touch()
            version = subprocess.CompletedProcess([], 0, stdout="3.13\n")
            with mock.patch.object(setup_lattice.subprocess, "run", return_value=version) as run:
                with self.assertRaisesRegex(ValueError, "CAD dependencies require Python 3.12"):
                    setup_lattice.setup(env, cad=True)
            self.assertEqual(run.call_count, 1)

    def test_dependency_installation_failure_is_reported(self):
        error = subprocess.CalledProcessError(1, ["python", "-m", "pip"])
        output = StringIO()
        with mock.patch.object(setup_lattice, "setup", side_effect=error), redirect_stderr(output):
            with self.assertRaises(SystemExit) as result:
                setup_lattice.main(["--tests"])
        self.assertEqual(result.exception.code, 1)
        self.assertIn("Setup failed:", output.getvalue())


if __name__ == "__main__":
    unittest.main()
