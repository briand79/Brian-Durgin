"""Run the Plane Omega Prime simulation tests."""

from pathlib import Path
import subprocess
import sys


CODE = Path(__file__).resolve().parent.parent / "code"
TESTS = (
    CODE / "test_plane_omega_prime.py",
    CODE / "omega_q9_phase_advisory_2026-12-19" / "test_omega_q9_phase_advisory.py",
    CODE / "master_addendum_lattice_omega_q9_ai_2026-12-19" / "test_master_addendum.py",
)


def main():
    for test in TESTS:
        print(f"Running {test}", flush=True)
        result = subprocess.run([sys.executable, str(test)])
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
