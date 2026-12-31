import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG_PATH = HERE / "zeroize_proof_attack_results_2026-12-31.log"
SUMMARY_PATH = HERE / "zeroize_proof_attack_summary_2026-12-31.json"

# Each job: (label, argv, timeout_seconds, kind)
# kind "sby" parses SBY status; kind "sat_ind" parses Yosys sat induction
# output; kind "raw" only records the outcome (the two sat-flow jobs are
# expected to fail: they document the tool-flow discrepancy, they do not
# carry any claim status).
JOBS = [
    ("zeroize_attack_z3", ["sby", "-f", "zeroize_attack_z3.sby"], 1500, "sby"),
    ("zeroize_attack_boolector", ["sby", "-f", "zeroize_attack_boolector.sby"], 1500, "sby"),
    ("pulse_zeroize_attack_boolector", ["sby", "-f", "pulse_zeroize_attack_boolector.sby"], 1500, "sby"),
    ("pulse_zeroize_attack_z3", ["sby", "-f", "pulse_zeroize_attack_z3.sby"], 1500, "sby"),
    ("crypto_control_regression", ["sby", "-f", "crypto_control_regression.sby"], 1500, "sby"),
    ("pulse_refusal_induction", ["yosys", "-Q", "-T", "pulse_refusal_induction_072.ys"], 1500, "sat_ind"),
    ("pulse_zeroize_sat_filed_flow", ["yosys", "-Q", "-T", "pulse_zeroize_sat_filed_flow.ys"], 900, "raw"),
    ("pulse_zeroize_sat_lower_bmc6", ["yosys", "-Q", "-T", "pulse_zeroize_sat_lower_bmc6.ys"], 900, "raw"),
]

ZEROIZE_CLAIMS = [
    "zeroize entry: a zeroize request outside the zeroize sequence moves the block to ST_ZW in one cycle and clears aead_key, salt, pinhash, pin, key_valid, sealed, votes, round_open, challenge, action_id, digest and rsh, and clears zero_done and zero_verified",
    "zeroize progress: in ST_ZW every key-store byte below zk is zero; in ST_ZRA and ST_ZRC every key-store byte below zk is zero or zbad is set (probe form: the universal statement is checked at an arbitrary probed byte)",
    "zeroize completion: zero_done rises only in ST_ZS; at completion zero_verified equals not zbad, the secret registers are still zero, and if zbad is clear all 8192 key-store bytes are zero (probe form: the probed byte is zero)",
]
PULSE_ZEROIZE_CLAIMS = [
    "zeroize clears the instruction memory (read back as zero on the imem read port at an arbitrary probed address, with the probe held, no new writes or starts, and no new zeroize request)",
    "zeroize clears every waveform bank (read back as zero on the wave read port at an arbitrary probed channel and address, under the same held-probe conditions)",
]


def run_job(label, argv, timeout, kind):
    try:
        proc = subprocess.run(argv, cwd=HERE, capture_output=True, text=True, timeout=timeout)
        out = proc.stdout + proc.stderr
        timed_out = False
        rc = proc.returncode
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        out += "\nTIMEOUT after %d s\n" % timeout
        timed_out = True
        rc = None
    if kind == "sby":
        ok = "DONE (PASS" in out
    elif kind == "sat_ind":
        ok = "Induction step proven" in out and "SUCCESS" in out
    else:
        ok = (rc == 0)
    return {"label": label, "kind": kind, "timeout": timed_out, "success": bool(ok and not timed_out), "output": out}


def main():
    results = {}
    log_chunks = []
    for label, argv, timeout, kind in JOBS:
        res = run_job(label, argv, timeout, kind)
        results[label] = res
        log_chunks.append("=" * 70 + "\nJOB " + label + "\n" + "=" * 70 + "\n" + res["output"] + "\n")
    LOG_PATH.write_text("\n".join(log_chunks), encoding="utf-8")

    crypto_ok = results["zeroize_attack_z3"]["success"] and results["zeroize_attack_boolector"]["success"]
    pulse_ok = results["pulse_zeroize_attack_boolector"]["success"] and results["pulse_zeroize_attack_z3"]["success"]
    crypto_status = "proven_unbounded" if crypto_ok else "bounded_verified_depth_4"
    pulse_status = "proven_unbounded" if pulse_ok else "not_discharged"

    summary = {
        "design": "Galactus-255 zeroize proof attack: galactus_crypto zeroize (C5), qubit_pulse_sequencer zeroize (C7)",
        "date": "2026-12-31",
        "base_commit": "3eec30a7a9bb824b0e448c9e4bfcd8e5f2e1b630",
        "note": "Statuses are computed from the solver outcomes of the jobs in this runner; a claim is proven_unbounded only when the SBY prove job (base case plus k-induction step) succeeded under both engines. See README.md for the soundness arguments and the full recorded attempt history.",
        "model": "Attack copies keep the filed design RTL and the filed claim assertions identical; only formal-harness scaffolding changes (reset handling of one harness history bit, an equivalent claim gate, and added auxiliary invariants). Originals of record are untouched.",
        "blocks": [
            {
                "block": "galactus_crypto_zeroize",
                "filed_status": "bounded_verified_depth_4",
                "source_package": "galactus255-formal-crypto-proof-2026-12-31",
                "status": crypto_status,
                "claims": [{"claim": c, "status": crypto_status} for c in ZEROIZE_CLAIMS],
                "attempts": [
                    {"setup": "attack harness v1: probe harness with only the f_wpassed reset-clear fix, SBY prove, smtbmc z3, depth 4",
                     "result": "Base case PASS; induction step FAILED on the zeroize completion claim's register assertions (probe file lines 495-499): with f_reset_done clear throughout the step window the supporting register invariant was gated off while the claims were not, so the step could start mid-sequence via the arbitrary ret register."},
                    {"setup": "attack harness (this package): f_wpassed reset-clear, claims 1/3 gated by f_reset_done (equivalent in every reachable state), auxiliaries A1-A4 tying the sweep counter and readback states to the probe bookkeeping; SBY prove, smtbmc z3, depth 4",
                     "result": "PASS: base case PASS and successful proof by k-induction (about 5 s)."},
                    {"setup": "same attack harness, SBY prove and BMC, smtbmc boolector, depth 4",
                     "result": "PASS: base case PASS and successful proof by k-induction (about 5 s)."},
                ],
            },
            {
                "block": "qubit_pulse_sequencer_zeroize",
                "filed_status": "not_discharged",
                "source_package": "galactus255-formal-q9-pulse-proof-2026-12-31",
                "status": pulse_status,
                "claims": [{"claim": c, "status": pulse_status} for c in PULSE_ZEROIZE_CLAIMS],
                "attempts": [
                    {"setup": "strengthened model of the follow-through package, unmodified, SBY prove, smtbmc boolector, depth 12",
                     "result": "Base case PASS; induction step FAILED on exactly one assertion (bank probe word of channel 15): the induction start state parked the design in S_ZERO with f_zero_seen clear, leaving the host write port un-gated during the window."},
                    {"setup": "attack model with auxiliary B1 (sweep state implies f_zero_seen) ungated, SBY prove, smtbmc boolector, depth 12",
                     "result": "DONE (FAIL) in the base case: B1 itself is violated in the pre-reset initial state, where st is unconstrained; B1 must be gated by f_reset_done."},
                    {"setup": "attack model with B1 gated by f_reset_done, SBY prove, smtbmc boolector, depth 12",
                     "result": "Base case PASS; induction step FAILED on the channel-15 bank probe assertion: the start state parked the sweep counter past the probe address (zaddr 244..255 against probe address 240) with the probe word never written inside the window."},
                    {"setup": "attack model (this package) with B1 plus coverage auxiliaries C1/C2 tying the sweep counter and the swept flag to f_probe_passed; SBY prove, smtbmc boolector, depth 12",
                     "result": "PASS: base case PASS and temporal induction successful (about 7 s)."},
                    {"setup": "same attack model, SBY prove and BMC, smtbmc z3, depth 12",
                     "result": "PASS: base case PASS and temporal induction successful (about 43 s for both tasks)."},
                    {"setup": "filed Yosys sat flow (pulse_zeroize_sat_filed_flow.ys: the follow-through package's strengthened-model BMC script, seq 6) under Yosys 0.72",
                     "result": "ERROR before solving: the sat command has no SAT model for the $check cells Yosys 0.72 creates from the model's assertions (the filed scripts omit chformal -lower). This is the first half of the tool-flow discrepancy recorded in the follow-through package."},
                    {"setup": "same sat flow with chformal -lower added (pulse_zeroize_sat_lower_bmc6.ys), seq 6, on the strengthened model and on this package's attack model",
                     "result": "sat BMC passes at seq 1-3 and FAILS at seq 4-6 on both models, while smtbmc BMC depth 6 and the full k-induction pass on the identical models. The sat counterexample starts from an unreset mid-sweep state (st = S_ZERO, zaddr = 254 posited at init). The residual sat-versus-smtbmc discrepancy is not resolved in this run; no claim status rests on the sat flow."},
                ],
            },
        ],
        "regressions": [
            {"block": "galactus_crypto control claims", "claims_count": 9, "filed_status": "proven_unbounded",
             "rerun": "SBY copy of the filed crypto_proof.sby (crypto_control_regression.sby in this package), Yosys 0.72, Z3 4.15.5: BMC depth 8 PASS, prove PASS",
             "status": "proven_unbounded" if results["crypto_control_regression"]["success"] else "regression_failed"},
            {"block": "qubit_pulse_sequencer opcode refusal", "claims_count": 3, "filed_status": "proven_unbounded",
             "rerun": "Original C7 induction script seq 16 with async2sync + chformal -lower added for Yosys 0.72 (pulse_refusal_induction_072.ys in this package): induction step proven, SUCCESS",
             "status": "proven_unbounded" if results["pulse_refusal_induction"]["success"] else "regression_failed"},
        ],
        "jobs": {k: {"kind": v["kind"], "timeout": v["timeout"], "success": v["success"]} for k, v in results.items()},
        "tool": "OSS CAD Suite: Yosys 0.72+162, SymbiYosys, Z3 4.15.5, Boolector 3.2.4. SBY smtbmc engines as listed per job; the Yosys sat jobs use the built-in sat flow of the same Yosys build.",
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary["jobs"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
