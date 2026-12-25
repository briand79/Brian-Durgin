"""Create a Python environment for the repository's runnable components."""

import argparse
import os
from pathlib import Path
import subprocess
import venv


ROOT = Path(__file__).resolve().parents[1]
SUBSYSTEM = ROOT / "sol-lattice" / "sol_ai_lattice-2026-12-20"


def environment_python(directory):
    if os.name == "nt":
        return directory / "Scripts" / "python.exe"
    return directory / "bin" / "python"


def setup(directory, *, tests=False, cad=False, bitcoin=False):
    directory = Path(directory).resolve()
    python = environment_python(directory)
    if directory.exists():
        if not (directory / "pyvenv.cfg").is_file() or not python.is_file():
            raise ValueError(f"{directory} exists but is not a Python virtual environment")
    else:
        venv.EnvBuilder(with_pip=True).create(directory)

    version = subprocess.run(
        [str(python), "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    major, minor = (int(part) for part in version.split("."))
    if (major, minor) < (3, 12):
        raise ValueError(f"Python 3.12 or newer is required; environment uses {version}")
    if cad and (major, minor) != (3, 12):
        raise ValueError(f"The CAD dependencies require Python 3.12; environment uses {version}")

    requirements = []
    if tests:
        requirements.append(ROOT / "requirements-tests.txt")
    if cad:
        requirements.append(
            ROOT / "event-horizon" / "research" / "code" / "cad_solids_2026-12-20"
            / "requirements-cad.txt"
        )
    if bitcoin:
        requirements.append(SUBSYSTEM / "bitcoin" / "requirements.txt")
    if requirements:
        command = [str(python), "-m", "pip", "install"]
        for path in requirements:
            command.extend(["-r", str(path)])
        subprocess.run(command, check=True)
    return python


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--venv", type=Path, default=ROOT / ".venv",
                        help="virtual environment directory (default: repository .venv)")
    parser.add_argument("--tests", action="store_true", help="install Python test dependencies")
    parser.add_argument("--cad", action="store_true", help="install CAD dependencies (Python 3.12)")
    parser.add_argument("--bitcoin", action="store_true", help="install Bitcoin prototype dependencies")
    args = parser.parse_args(argv)
    try:
        python = setup(args.venv, tests=args.tests, cad=args.cad, bitcoin=args.bitcoin)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Setup failed: {exc}\n")
    print(f"Environment ready: {python}")
    print("See docs/SETUP.md for commands and component-specific requirements.")


if __name__ == "__main__":
    main()
