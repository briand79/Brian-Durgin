import argparse
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path


SOURCE = Path(__file__).resolve().parent
SCRIPTS = (
    "params.py", "parts.py", "cables.py", "pinions.py", "geometry_bounds.py",
    "build_all.py", "assembly_clearance.py", "drawings.py",
    "renders.py", "verify.py",
)
STAGES = (
    "build_all.py", "assembly_clearance.py", "drawings.py",
    "renders.py", "verify.py",
)


def check_dependencies():
    modules = ("cadquery", "matplotlib", "numpy", "stl", "svglib", "reportlab")
    missing = [name for name in modules if importlib.util.find_spec(name) is None]
    if missing:
        raise RuntimeError(
            "Missing CAD dependencies: " + ", ".join(missing)
            + ". Install requirements-cad.txt in the selected Python environment."
        )


def generate(output):
    output = Path(output).resolve()
    check_dependencies()
    output.mkdir(parents=True, exist_ok=False)
    for folder in ("src", "step", "stl", "drawings", "renders"):
        (output / folder).mkdir()
    for name in SCRIPTS:
        shutil.copy2(SOURCE / name, output / "src" / name)
    for name in STAGES:
        print("Running " + name, flush=True)
        subprocess.run(
            [sys.executable, "-u", str(output / "src" / name)],
            cwd=output,
            check=True,
        )
    print("Outputs: " + str(output), flush=True)


def main():
    parser = argparse.ArgumentParser(
        description="Generate paper CAD into a new directory without changing the source."
    )
    parser.add_argument("output", help="new output directory; must not already exist")
    args = parser.parse_args()
    try:
        generate(args.output)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print("CAD generation failed: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
