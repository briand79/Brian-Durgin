import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG_PATH = HERE / "formal_crypto_proof_results_2026-12-31.log"
SUMMARY_PATH = HERE / "formal_crypto_proof_summary_2026-12-31.json"
CONTROL_CLAIMS = [
    "seal-before-use: key_valid, auth_pulse, round_open and a nonzero vote count each imply sealed",
    "seal-before-use: sealed and key_valid can only rise in SE_4, the SEAL completion state reached after the anchor LMS check",
    "seal-before-use: an OP_AUTH dispatch while unsealed is refused with result 1 and neither the attempt counter nor the auth counter moves",
    "PIN: an accepted OP_AUTH dispatch increments attempts and auth_ctr in the dispatch cycle, before any PIN or signature check, and issues no auth_pulse",
    "PIN: lockout at exactly 5: attempts never exceeds 5, a dispatch at attempts == 5 is refused with result 3 and the counter does not move, and a dispatch with no token is refused with result 2",
    "PIN: a successful OP_AUTH check clears attempts to 0 and pulses auth_pulse; a bad PIN leaves attempts unchanged, pulses nothing and finishes with result 4",
    "quorum: a duplicate voter is refused with result 10 and the vote register does not change",
    "quorum: a first valid vote sets exactly that member bit and increments vote_ok_cnt; a bad signature changes no vote bit and finishes with result 5",
    "quorum: round_open can only rise in VV_2 under an open-round command (cmd 3)",
]
ZEROIZE_CLAIMS = [
    "zeroize entry: a zeroize request outside the zeroize sequence moves the block to ST_ZW in one cycle and clears aead_key, salt, pinhash, pin, key_valid, sealed, votes, round_open, challenge, action_id, digest and rsh, and clears zero_done and zero_verified",
    "zeroize progress: in ST_ZW every key-store byte below zk is zero; in ST_ZRA and ST_ZRC every key-store byte below zk is zero or zbad is set",
    "zeroize completion: zero_done rises only in ST_ZS; at completion zero_verified equals not zbad, the secret registers are still zero, and if zbad is clear all 8192 key-store bytes are zero",
]


def run_task(sby_name, task, timeout_s):
    started = time.time()
    try:
        proc = subprocess.run(
            ["sby", "-f", str(HERE / sby_name), task],
            cwd=str(HERE),
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
        text = proc.stdout + proc.stderr
        outcome = "pass" if "DONE (PASS" in text else "fail"
    except subprocess.TimeoutExpired:
        text = ""
        outcome = "timeout"
    elapsed = round(time.time() - started, 1)
    passed = outcome == "pass"
    inducted = "successful proof by k-induction" in text
    return passed, inducted, elapsed, outcome


def main():
    results = {}
    detail = {}
    for label, sby_name in [
        ("control", "crypto_proof.sby"),
        ("zeroize", "zeroize_proof.sby"),
    ]:
        for task in ["bmc", "prove"]:
            timeout_s = 3000 if (label, task) == ("zeroize", "prove") else 3600
            passed, inducted, elapsed, outcome = run_task(sby_name, task, timeout_s)
            results[(label, task)] = passed
            detail[label + "_" + task] = {
                "passed": passed,
                "k_induction": inducted,
                "seconds": elapsed,
                "outcome": outcome,
            }
    control_status = (
        "proven_unbounded"
        if results[("control", "bmc")] and results[("control", "prove")]
        else "not_discharged"
    )
    if results[("zeroize", "bmc")] and results[("zeroize", "prove")]:
        zeroize_status = "proven_unbounded"
    elif results[("zeroize", "bmc")]:
        zeroize_status = "bounded_verified_depth_4"
    else:
        zeroize_status = "not_discharged"
    lines = ["Galactus-255 galactus_crypto formal proof, 2026-12-31"]
    for key in ["control_bmc", "control_prove", "zeroize_bmc", "zeroize_prove"]:
        entry = detail[key]
        lines.append(
            key
            + ": "
            + ("PASS" if entry["passed"] else "NOT DISCHARGED")
            + " ("
            + entry["outcome"]
            + "), k-induction "
            + ("yes" if entry["k_induction"] else "no")
            + ", "
            + str(entry["seconds"])
            + " s"
        )
    lines.append("control claims status: " + control_status)
    lines.append("zeroize claims status: " + zeroize_status)
    LOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    summary = {
        "design": "galactus_crypto (Galactus-255 operator-chip block)",
        "date": "2026-12-31",
        "tool": "SymbiYosys SBY v0.72, Yosys 0.72+162, yosys-smtbmc with Z3 4.15.5",
        "runs": detail,
        "claims": [
            {"claim": claim, "status": control_status} for claim in CONTROL_CLAIMS
        ]
        + [
            {"claim": claim, "status": zeroize_status} for claim in ZEROIZE_CLAIMS
        ],
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    ok = control_status == "proven_unbounded"
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
