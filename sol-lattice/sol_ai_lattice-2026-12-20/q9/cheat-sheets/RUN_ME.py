"""Run the Quantum Nine Prime simulation test."""

from pathlib import Path
import subprocess
import sys


TEST = Path(__file__).resolve().parent.parent / "code" / "test_quantum_nine_prime.py"


def main():
    print(f"Running {TEST}", flush=True)
    return subprocess.run([sys.executable, str(TEST)]).returncode


if __name__ == "__main__":
    sys.exit(main())
