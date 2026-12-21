import json
import sys
import time
from pathlib import Path

from fuzz import run_fuzz
from proofs import run_all_proofs


def main():
    start = time.perf_counter()
    output_path = Path(__file__).resolve().parent / "results.json"
    try:
        proofs = run_all_proofs()
        fuzz = run_fuzz()
        assert proofs["sections"]["quorum"]["passed"] == 162
        assert proofs["sections"]["quorum"]["masks_checked"] == 2048
        assert fuzz["total_cases"] >= 100000
        elapsed = time.perf_counter() - start
        results = {"status": "pass", "simulation_only": True, "elapsed_seconds": round(elapsed, 6), "proofs": proofs, "fuzz": fuzz}
        output_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("Rank 3 proofs: PASS (simulation only)")
        print("Exhaustive checks:", proofs["total_checked"])
        print("Quorum: 162/2048 pass")
        print("Fuzz cases:", fuzz["total_cases"], "seed", fuzz["seed"])
        print("Elapsed seconds:", round(elapsed, 3))
        print("Results:", str(output_path))
        return 0
    except Exception as exc:
        elapsed = time.perf_counter() - start
        results = {"status": "fail", "simulation_only": True, "elapsed_seconds": round(elapsed, 6), "error_type": type(exc).__name__, "error": str(exc)}
        output_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("Rank 3 proofs: FAIL (simulation only)")
        print(type(exc).__name__ + ":", str(exc))
        print("Results:", str(output_path))
        return 1


if __name__ == "__main__":
    sys.exit(main())
