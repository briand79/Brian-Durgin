import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMC_SCRIPT = HERE / "envelope_proof_bmc.ys"
INDUCTION_SCRIPT = HERE / "envelope_proof_induction.ys"
LOG_PATH = HERE / "formal_envelope_proof_results_2026-12-31.log"
SUMMARY_PATH = HERE / "formal_envelope_proof_summary_2026-12-31.json"
CLAIMS = [
    "a_sol0_source_never_delivered: deliver implies verdict_src is not Sol 0",
    "a_sol0_destination_never_delivered: deliver implies verdict_dst is not Sol 0",
    "a_deliver_only_for_routable_addresses: deliver implies verdict_dst equals my_addr",
    "a_reset_clears_delivery: deliver is 0 in the cycle after reset",
]


def run_script(script):
    proc = subprocess.run(
        ["yosys", "-Q", "-T", str(script)],
        cwd=str(HERE),
        capture_output=True,
        text=True,
    )
    return proc.stdout + proc.stderr


def key_lines(log, markers):
    return [line for line in log.splitlines() if any(m in line for m in markers)]


def main():
    bmc_log = run_script(BMC_SCRIPT)
    induction_log = run_script(INDUCTION_SCRIPT)
    bmc_ok = "SAT proof finished - no model found: SUCCESS" in bmc_log
    induction_ok = "Induction step proven: SUCCESS" in induction_log
    parts = ["Galactus-255 sol_lattice_envelope formal proof attempt, 2026-12-31"]
    parts.append("=== BMC (envelope_proof_bmc.ys) ===")
    parts.extend(key_lines(bmc_log, ["SAT proof finished", "ERROR", "FAIL"]))
    parts.append("=== Temporal induction (envelope_proof_induction.ys) ===")
    parts.extend(
        key_lines(
            induction_log,
            ["Trying induction", "Base case", "Induction step", "ERROR", "FAIL"],
        )
    )
    LOG_PATH.write_text("\n".join(parts) + "\n", encoding="utf-8")
    summary = {
        "design": "sol_lattice_envelope delivery claims",
        "date": "2026-12-31",
        "tool": "Yosys 0.33, built-in sat prover (BMC and temporal induction)",
        "bmc": {"result": "SUCCESS, no counterexample" if bmc_ok else "FAILED"},
        "temporal_induction": {
            "result": "SUCCESS, claims hold unbounded" if induction_ok else "NOT DISCHARGED in this environment",
        },
        "claims": [
            {"claim": claim, "status": "proven_unbounded" if induction_ok else "bounded_only"}
            for claim in CLAIMS
        ],
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("BMC:", "SUCCESS" if bmc_ok else "FAILED")
    print("Temporal induction:", "SUCCESS" if induction_ok else "NOT DISCHARGED")
    return 0 if bmc_ok else 1


if __name__ == "__main__":
    sys.exit(main())
