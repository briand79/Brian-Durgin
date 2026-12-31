import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG_PATH = HERE / "formal_lms_ledger_aead_proof_results_2026-12-31.log"
SUMMARY_PATH = HERE / "formal_lms_ledger_aead_proof_summary_2026-12-31.json"
TIMEOUT_SECONDS = 1500
BMC_MARKERS = ["SAT proof finished", "ERROR", "FAIL"]
INDUCTION_MARKERS = ["Trying induction", "Base case", "Induction step", "SAT proof finished", "ERROR", "FAIL"]
BLOCKS = [
    {
        "block": "ledger_hash_chain",
        "bmc_script": "ledger_proof_bmc.ys",
        "induction_script": "ledger_proof_induction.ys",
        "bmc_depth": 12,
        "induction_seq": 10,
        "claims": [
            "tip_hash and count change only on a completed append (state L_HASH with the core digest_valid set), and in no other cycle",
            "on a completed append, tip_hash becomes exactly the digest the SHA-256 core presented",
            "on a completed append, count increments by exactly one, never more",
            "on a completed append, the block the core was given is pad384(previous tip_hash, presented record): the chain advances only by hashing the previous tip with the presented entry",
            "after a reset cycle, tip_hash is the genesis value (all zero) and count is zero: no tip or count state survives reset, and no reset path exists other than the rst input",
        ],
    },
    {
        "block": "aead_chacha20_poly1305",
        "bmc_script": "aead_proof_bmc.ys",
        "induction_script": "aead_proof_induction.ys",
        "bmc_depth": 24,
        "induction_seq": 10,
        "claims": [
            "buf_we is never asserted in a cycle whose preceding tag_ok value is 0: no plaintext is written to the buffer before the Poly1305 tag check has passed",
            "tag_ok always equals the recorded result of the tag comparison in state S_WTAG",
            "when the Poly1305 core presents a tag in S_WTAG, tag_ok becomes exactly (presented tag equals tag_in), the full 128-bit comparison",
            "done is asserted only in the cycle after S_DONE",
            "a done cycle with tag_ok set implies the S_WTAG tag comparison passed: done with valid output implies the tag was verified",
        ],
    },
    {
        "block": "lms_verify",
        "bmc_script": "lms_proof_bmc.ys",
        "induction_script": "lms_proof_induction.ys",
        "bmc_depth": 24,
        "induction_seq": 10,
        "claims": [
            "done is asserted only in the cycle after M_DONE",
            "ok on a done cycle equals (recorded error code is zero): an accept is issued only when every check in the run passed, ending with the computed root matching the public-key root at M_CMP",
            "a done cycle whose recorded error code is 2, 3, 5 or 6 never has ok set",
            "a bad HSS level count or subkey count at M_HCHK (L outside 1..8, or Nspk different from L-1) goes to M_DONE with error 1",
            "malformed public-key typecodes at M_PKDEC (LMS type outside 5..9 or LM-OTS type outside 1..4) go to M_DONE with error 2",
            "an LM-OTS type mismatch at M_SHCHK goes to M_DONE with error 3, and an out-of-range leaf index q at M_SHCHK goes to M_DONE with error 5",
            "an LMS type mismatch at M_STCHK goes to M_DONE with error 3",
            "a computed root different from the public-key root at M_CMP goes to M_DONE with error 6",
        ],
    },
]


def run_script(name):
    try:
        proc = subprocess.run(
            ["yosys", "-Q", "-T", str(HERE / name)],
            cwd=str(HERE),
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        return proc.stdout + proc.stderr, False
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout or ""
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        return out, True


def key_lines(log, markers):
    return [line for line in log.splitlines() if any(m in line for m in markers)]


def block_result(block):
    bmc_log, bmc_timeout = run_script(block["bmc_script"])
    ind_log, ind_timeout = run_script(block["induction_script"])
    bmc_ok = "SAT proof finished - no model found: SUCCESS" in bmc_log
    ind_ok = "Induction step proven: SUCCESS" in ind_log
    if bmc_ok and ind_ok:
        status = "proven_unbounded"
    elif bmc_ok:
        status = "bounded_verified_depth_" + str(block["bmc_depth"])
    else:
        status = "not_discharged"
    entry = {
        "block": block["block"],
        "bmc": {
            "script": block["bmc_script"],
            "depth": block["bmc_depth"],
            "timeout": bmc_timeout,
            "result": "SUCCESS, no counterexample" if bmc_ok else "FAILED or incomplete, see log",
        },
        "temporal_induction": {
            "script": block["induction_script"],
            "seq": block["induction_seq"],
            "timeout": ind_timeout,
            "result": "SUCCESS, claims hold unbounded" if ind_ok else "NOT DISCHARGED, see log",
        },
        "status": status,
        "claims": [{"claim": claim, "status": status} for claim in block["claims"]],
    }
    lines = []
    lines.append("=== " + block["block"] + ": BMC, depth " + str(block["bmc_depth"]) + " (" + block["bmc_script"] + ") ===")
    if bmc_timeout:
        lines.append("runner timeout after " + str(TIMEOUT_SECONDS) + " s")
    lines.extend(key_lines(bmc_log, BMC_MARKERS))
    lines.append("=== " + block["block"] + ": temporal induction (" + block["induction_script"] + ") ===")
    if ind_timeout:
        lines.append("runner timeout after " + str(TIMEOUT_SECONDS) + " s")
    lines.extend(key_lines(ind_log, INDUCTION_MARKERS))
    lines.append("status: " + status)
    return entry, lines


def main():
    parts = ["Galactus-255 formal proofs: lms_verify, ledger_hash_chain, aead_chacha20_poly1305, 2026-12-31"]
    entries = []
    all_unbounded = True
    for block in BLOCKS:
        entry, lines = block_result(block)
        entries.append(entry)
        parts.extend(lines)
        if entry["status"] != "proven_unbounded":
            all_unbounded = False
    LOG_PATH.write_text("\n".join(parts) + "\n", encoding="utf-8")
    summary = {
        "design": "Galactus-255 chip line: lms_verify, ledger_hash_chain, aead_chacha20_poly1305",
        "date": "2026-12-31",
        "tool": "Yosys 0.33, built-in sat prover (BMC and temporal induction)",
        "model": "Each formal file is a source-identical copy of the gateway rtl_support RTL with one FORMAL section added (history registers, assertions, covers, and power-on values equal to the reset values). Submodules are stubs whose outputs are anyseq (free): sha256_core for the ledger, chacha20_core and poly1305_core for the AEAD, sha256_stream for lms_verify. The ledger is instantiated at DEPTH_LOG2=2; its tip, count and append-path logic does not depend on the depth parameter except for the full gate and the count width. Claims are stated over the values the submodules present, so they hold for the real submodules whenever they hold for every possible presented value.",
        "blocks": entries,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for entry in entries:
        sys.stdout.write(entry["block"] + ": " + entry["status"] + "\n")
    return 0 if all_unbounded else 1


if __name__ == "__main__":
    sys.exit(main())
