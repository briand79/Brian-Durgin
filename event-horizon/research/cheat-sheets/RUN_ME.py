"""Run the Gate 07 research tests without controlling hardware."""

from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
TESTS = HERE.parent / "audits" / "gate07-research-2026-12-20"


def main():
    print("Running Gate 07 theoretical research tests; no hardware is controlled.", flush=True)
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(TESTS),
         "-p", "test_eh_gate07.py", "-v"],
    ).returncode


if __name__ == "__main__":
    sys.exit(main())
