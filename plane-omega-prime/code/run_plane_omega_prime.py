import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from plane_omega_prime import run_scenarios, run_seeded_trials


def main():
    report = {
        "system": "Plane Omega Prime",
        "mode": "paper and simulation only",
        "scenarios": run_scenarios(),
        "seeded_trials": run_seeded_trials(),
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    ok = report["scenarios"]["scenario_pass"] == report["scenarios"]["scenario_count"]
    ok = ok and report["seeded_trials"]["invariant_violations"] == 0
    ok = ok and report["seeded_trials"]["ledger_valid"]
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
