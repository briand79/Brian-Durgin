"""Run selected Sol Lattice simulation and paper checks."""

from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
SUBSYSTEM = HERE.parent.parent
TESTS = (
    SUBSYSTEM / "test_sol_ai_lattice.py",
    HERE.parent / "code" / "act-lifecycle-2026-12-19" / "test_act_lifecycle.py",
    HERE.parent / "code" / "vlan_mapping_2026_12_19" / "test_vlan_mapping.py",
    HERE.parent / "code" / "deep-paper-layer-2026-12-19" / "test_assurance_validator.py",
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
