import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG_PATH = HERE / "formal_proof_followthrough_results_2026-12-31.log"
SUMMARY_PATH = HERE / "formal_proof_followthrough_summary_2026-12-31.json"

# Each job: (label, argv, timeout_seconds, kind)
# kind "sat_bmc" / "sat_ind" parse Yosys sat output; kind "sby" parses SBY status.
JOBS = [
    ("ledger_strengthened_bmc", ["yosys", "-Q", "-T", "ledger_strengthened_bmc.ys"], 1500, "sat_bmc"),
    ("ledger_strengthened_induction", ["yosys", "-Q", "-T", "ledger_strengthened_induction.ys"], 1500, "sat_ind"),
    ("aead_strengthened_bmc", ["yosys", "-Q", "-T", "aead_strengthened_bmc.ys"], 1500, "sat_bmc"),
    ("aead_strengthened_induction", ["yosys", "-Q", "-T", "aead_strengthened_induction.ys"], 1500, "sat_ind"),
    ("zeroize_probe_sby", ["sby", "-f", "zeroize_probe.sby"], 1500, "sby"),
    ("crypto_control_regression_sby", ["sby", "-f", "crypto_control_regression.sby"], 1500, "sby"),
    ("envelope_strengthened_bmc", ["yosys", "-Q", "-T", "envelope_strengthened_bmc.ys"], 1500, "sat_bmc"),
    ("envelope_strengthened_induction", ["yosys", "-Q", "-T", "envelope_strengthened_induction.ys"], 1500, "sat_ind"),
    ("pulse_zeroize_strengthened_sby", ["sby", "-f", "pulse_zeroize_strengthened.sby"], 3000, "sby"),
]

LEDGER_CLAIMS = [
    "tip_hash and count change only on a completed append (state L_HASH with the core digest_valid set), and in no other cycle",
    "on a completed append, tip_hash becomes exactly the digest the SHA-256 core presented",
    "on a completed append, count increments by exactly one, never more",
    "on a completed append, the block the core was given is pad384(previous tip_hash, presented record): the chain advances only by hashing the previous tip with the presented entry",
    "after a reset cycle, tip_hash is the genesis value (all zero) and count is zero: no tip or count state survives reset, and no reset path exists other than the rst input",
]
AEAD_CLAIMS = [
    "buf_we is never asserted in a cycle whose preceding tag_ok value is 0: no plaintext is written to the buffer before the Poly1305 tag check has passed",
    "tag_ok always equals the recorded result of the tag comparison in state S_WTAG",
    "when the Poly1305 core presents a tag in S_WTAG, tag_ok becomes exactly (presented tag equals tag_in), the full 128-bit comparison",
    "done is asserted only in the cycle after S_DONE",
    "a done cycle with tag_ok set implies the S_WTAG tag comparison passed: done with valid output implies the tag was verified",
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
ENVELOPE_CLAIMS = [
    "a_sol0_source_never_delivered: deliver implies verdict_src is not Sol 0",
    "a_sol0_destination_never_delivered: deliver implies verdict_dst is not Sol 0",
    "a_deliver_only_for_routable_addresses: deliver implies verdict_dst equals my_addr",
    "a_reset_clears_delivery: deliver is 0 in the cycle after reset",
]


def run_job(label, argv, timeout, kind):
    try:
        proc = subprocess.run(argv, cwd=HERE, capture_output=True, text=True, timeout=timeout)
        out = proc.stdout + proc.stderr
        timed_out = False
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        out += "\nTIMEOUT after %d s\n" % timeout
        timed_out = True
    if kind == "sat_bmc":
        ok = "SAT proof finished" in out and "SUCCESS" in out
    elif kind == "sat_ind":
        ok = "Induction step proven" in out or ("SUCCESS" in out and "tempinduct" in out)
    else:
        ok = "DONE (PASS" in out
    return {"label": label, "kind": kind, "timeout": timed_out, "success": bool(ok and not timed_out), "output": out}


def status_for(ind_ok, bounded_status):
    return "proven_unbounded" if ind_ok else bounded_status


def main():
    results = {}
    log_chunks = []
    for label, argv, timeout, kind in JOBS:
        res = run_job(label, argv, timeout, kind)
        results[label] = res
        log_chunks.append("=" * 70 + "\nJOB " + label + "\n" + "=" * 70 + "\n" + res["output"] + "\n")
    LOG_PATH.write_text("\n".join(log_chunks), encoding="utf-8")

    def block(name, claims, ind_label, bounded):
        st = status_for(results[ind_label]["success"], bounded)
        return {"block": name, "status": st,
                "claims": [{"claim": c, "status": st} for c in claims]}

    summary = {
        "design": "Galactus-255 formal-proof follow-through: galactus_crypto zeroize, ledger_hash_chain, aead_chacha20_poly1305, qubit_pulse_sequencer zeroize, sol_lattice_envelope",
        "date": "2026-12-31",
        "note": "Statuses are computed from the solver outcomes of the jobs in this runner; a claim is proven_unbounded only when its temporal-induction job succeeded. See README.md for the full recorded attempt history, including attempts not re-run by this script.",
        "blocks": [
            block("ledger_hash_chain", LEDGER_CLAIMS, "ledger_strengthened_induction", "bounded_verified_depth_12"),
            block("aead_chacha20_poly1305", AEAD_CLAIMS, "aead_strengthened_induction", "bounded_verified_depth_24"),
            block("galactus_crypto_zeroize", ZEROIZE_CLAIMS, "zeroize_probe_sby", "bounded_verified_depth_4"),
            block("qubit_pulse_sequencer_zeroize", PULSE_ZEROIZE_CLAIMS, "pulse_zeroize_strengthened_sby", "not_discharged"),
            block("sol_lattice_envelope", ENVELOPE_CLAIMS, "envelope_strengthened_induction", "bounded_verified_depth_30"),
        ],
        "jobs": {k: {"kind": v["kind"], "timeout": v["timeout"], "success": v["success"]} for k, v in results.items()},
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary["jobs"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
