import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import generate_cad


class GenerateCadTests(unittest.TestCase):
    def test_existing_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "existing"
            output.mkdir()
            sentinel = output / "keep.txt"
            sentinel.write_text("keep", encoding="utf-8")
            with mock.patch.object(generate_cad, "check_dependencies"):
                with self.assertRaises(FileExistsError):
                    generate_cad.generate(output)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep")

    def test_missing_dependency_fails_before_creating_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "new"
            with mock.patch.object(
                generate_cad, "check_dependencies", side_effect=RuntimeError("missing")
            ):
                with self.assertRaisesRegex(RuntimeError, "missing"):
                    generate_cad.generate(output)
            self.assertFalse(output.exists())

    def test_pipeline_runs_in_new_output_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "new"
            with mock.patch.object(generate_cad, "check_dependencies"), mock.patch.object(
                generate_cad.subprocess, "run"
            ) as run:
                generate_cad.generate(output)
            self.assertEqual(
                [Path(call.args[0][-1]).name for call in run.call_args_list],
                list(generate_cad.STAGES),
            )
            self.assertTrue(all(call.kwargs["check"] for call in run.call_args_list))
            self.assertTrue(all((output / "src" / name).is_file() for name in generate_cad.SCRIPTS))
            self.assertTrue(all((output / name).is_dir() for name in ("step", "stl", "drawings", "renders")))

    def test_failed_stage_stops_pipeline(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "new"
            with mock.patch.object(generate_cad, "check_dependencies"), mock.patch.object(
                generate_cad.subprocess, "run",
                side_effect=subprocess.CalledProcessError(1, "build_all.py"),
            ) as run:
                with self.assertRaises(subprocess.CalledProcessError):
                    generate_cad.generate(output)
            self.assertEqual(run.call_count, 1)


@unittest.skipUnless(importlib.util.find_spec("cadquery"), "CadQuery not installed")
class GeometryBoundsTests(unittest.TestCase):
    def test_step_round_trip_ignores_cached_tessellation(self):
        import cadquery as cq
        from geometry_bounds import geometry_dimensions

        shape = cq.Workplane("XY").circle(40).extrude(20).val()
        expected = geometry_dimensions(shape)
        shape.tessellate(2.0)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "shape.step"
            cq.exporters.export(shape, str(path))
            actual = geometry_dimensions(cq.importers.importStep(str(path)).val())
        self.assertLess(max(abs(a - b) for a, b in zip(expected, actual)), 0.1)


@unittest.skipUnless(sys.platform == "win32", "Windows launcher")
class WindowsLauncherTests(unittest.TestCase):
    def test_paths_with_spaces_are_passed_intact(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "launcher directory"
            root.mkdir()
            launcher = root / "cad_launcher.exe"
            shutil.copy2(generate_cad.SOURCE / "cad_launcher.exe", launcher)
            (root / "generate_cad.py").write_text(
                "import pathlib, sys\n"
                "pathlib.Path(sys.argv[1]).write_text('ok', encoding='utf-8')\n",
                encoding="utf-8",
            )
            target = root / "output with spaces.txt"
            env = dict(os.environ, CAD_PYTHON=sys.executable)
            subprocess.run([str(launcher), str(target)], env=env, check=True, capture_output=True)
            self.assertEqual(target.read_text(encoding="utf-8"), "ok")

    def test_prefers_local_virtual_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "launcher directory"
            root.mkdir()
            launcher = root / "cad_launcher.exe"
            shutil.copy2(generate_cad.SOURCE / "cad_launcher.exe", launcher)
            (root / "generate_cad.py").write_text(
                "import pathlib, sys\n"
                "pathlib.Path(sys.argv[1]).write_text(sys.prefix, encoding='utf-8')\n",
                encoding="utf-8",
            )
            venv = root / ".venv"
            subprocess.run(
                [sys.executable, "-m", "venv", "--without-pip", str(venv)],
                check=True,
                capture_output=True,
            )
            target = root / "output.txt"
            env = dict(os.environ)
            env.pop("CAD_PYTHON", None)
            subprocess.run([str(launcher), str(target)], env=env, check=True, capture_output=True)
            self.assertEqual(Path(target.read_text(encoding="utf-8")).resolve(), venv.resolve())


if __name__ == "__main__":
    unittest.main()
