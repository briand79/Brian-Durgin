import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMC_SCRIPT = HERE / "node_proof_bmc.ys"
INDUCTION_SCRIPT = HERE / "node_proof_induction.ys"
LOG_PATH = HERE / "formal_node_proof_results_2026-12-31.log"
SUMMARY_PATH = HERE / "formal_node_proof_summary_2026-12-31.json"
CLAIMS = [
    "node_addr is never Sol 0 (0x00) after reset",
    "node_addr is never broadcast (0xFF) after reset",
    "a Sol 0 write to R_NODE never changes node_addr",
    "an Act 256 write (bus_wdata[31:8] nonzero) to R_NODE never changes node_addr",
    "a broadcast (0xFF) write to R_NODE never changes node_addr",
    "any refused R_NODE write never changes node_addr",
    "an accepted R_NODE write lands exactly on node_addr",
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
    parts = ["Galactus-255 NODE register formal proof, 2026-12-31"]
    parts.append("=== BMC, depth 10 (node_proof_bmc.ys) ===")
    parts.extend(key_lines(bmc_log, ["SAT proof finished", "ERROR", "FAIL"]))
    parts.append("=== Temporal induction (node_proof_induction.ys) ===")
    parts.extend(
        key_lines(
            induction_log,
            ["Trying induction", "Base case", "Induction step", "ERROR", "FAIL"],
        )
    )
    LOG_PATH.write_text("\n".join(parts) + "\n", encoding="utf-8")
    status = "proven_unbounded" if (bmc_ok and induction_ok) else "not_discharged"
    summary = {
        "design": "galactus255_top NODE register (R_NODE enrolment address)",
        "date": "2026-12-31",
        "tool": "Yosys 0.33, built-in sat prover (BMC and temporal induction)",
        "bmc": {"depth": 10, "result": "SUCCESS, no counterexample" if bmc_ok else "FAILED"},
        "temporal_induction": {
            "length": 2,
            "result": "SUCCESS, claims hold unbounded" if induction_ok else "FAILED",
        },
        "claims": [{"claim": claim, "status": status} for claim in CLAIMS],
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("BMC depth 10:", "SUCCESS" if bmc_ok else "FAILED")
    print("Temporal induction length 2:", "SUCCESS" if induction_ok else "FAILED")
    return 0 if (bmc_ok and induction_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
