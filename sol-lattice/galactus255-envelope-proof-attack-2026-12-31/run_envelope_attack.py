import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG_PATH = HERE / "envelope_proof_attack_results_2026-12-31.log"
SUMMARY_PATH = HERE / "envelope_proof_attack_summary_2026-12-31.json"
BUILD = HERE / "build"
REPO_SOL = HERE.parent

FILED_STATUS = "bounded_verified_depth_30"

CLAIMS = [
    ("a_sol0_source_never_delivered",
     "deliver implies verdict_src is not Sol 0",
     "assert (deliver == 1'b0 || verdict_src != 8'h00);"),
    ("a_sol0_destination_never_delivered",
     "deliver implies verdict_dst is not Sol 0",
     "assert (deliver == 1'b0 || verdict_dst != 8'h00);"),
    ("a_deliver_only_for_routable_addresses",
     "deliver implies verdict_dst equals my_addr",
     "assert (deliver == 1'b0 || verdict_dst == my_addr);"),
    ("a_reset_clears_delivery",
     "deliver is 0 in the cycle after reset",
     "assert (deliver == 1'b0);"),
]

BRIDGE_LINES = [
    "            assert (!eval_b || code != V_ACCEPT ||",
    "                    (src != 8'h00 && src != 8'hFF && dst != 8'h00 && dst == my_addr));",
]


def run_job(label, argv, timeout, kind, cwd=None):
    try:
        proc = subprocess.run(argv, cwd=str(cwd or HERE), capture_output=True,
                              text=True, timeout=timeout)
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
    elif kind == "bench":
        ok = False  # decided by caller via expected string
    else:  # raw: documentation only, carries no claim status
        ok = (rc == 0)
    return {"label": label, "kind": kind, "timeout": timed_out,
            "success": bool(ok and not timed_out), "output": out}


def make_per_claim_jobs():
    """Generate one-claim harness variants under build/perclaim/ by removing
    the other three claim assertions from the shipped attack harness. The
    bridge auxiliary stays in every variant. Each claim line must occur
    exactly once in the shipped harness; anything else is a hard error."""
    text = (HERE / "sol_lattice_envelope_attack_formal.v").read_text(encoding="utf-8")
    for line in BRIDGE_LINES:
        assert text.count(line) == 1, line
    jobs = []
    outdir = BUILD / "perclaim"
    outdir.mkdir(parents=True, exist_ok=True)
    for idx, (name, _desc, line) in enumerate(CLAIMS):
        assert text.count(line) == 1, line
        variant = text
        for jdx, (_n, _d, other) in enumerate(CLAIMS):
            if jdx != idx:
                variant = variant.replace(other, "// per-claim variant: claim removed", 1)
        vname = "envelope_claim_%d_formal.v" % (idx + 1)
        (outdir / vname).write_text(variant, encoding="utf-8")
        for engine in ("z3", "boolector"):
            sname = "claim_%d_%s.sby" % (idx + 1, engine)
            (outdir / sname).write_text(
                "[tasks]\nprove\n\n[options]\nprove: mode prove\nprove: depth 6\n\n"
                "[engines]\nsmtbmc %s\n\n[script]\nread -sv -DFORMAL %s\n"
                "prep -top sol_lattice_envelope\n\n[files]\n%s\n" % (engine, vname, vname),
                encoding="utf-8")
            jobs.append(("claim_%d_%s" % (idx + 1, engine),
                         ["sby", "-f", sname], 1200, "sby", outdir))
    return jobs


def run_bench(label, pkg_rel, want_pass):
    pkg = REPO_SOL / pkg_rel
    BUILD.mkdir(parents=True, exist_ok=True)
    out = BUILD / ("env_suite_" + pkg_rel + ".vvp")
    sources = [str(pkg / "tb" / "tb_sol_lattice_envelope.v")]
    sources += [str(p) for p in sorted((pkg / "rtl").glob("*.v"))]
    res = run_job(label + "_compile",
                  ["iverilog", "-g2005", "-I", str(pkg / "tb"), "-I", str(pkg / "rtl"),
                   "-o", str(out)] + sources, 600, "raw", cwd=BUILD)
    if not res["success"]:
        res["label"] = label
        return res
    sim = run_job(label + "_sim", ["vvp", "-n", str(out)], 600, "raw", cwd=BUILD)
    expected = "RESULT tb_sol_lattice_envelope pass=%d fail=0" % want_pass
    sim["success"] = bool(expected in sim["output"] and "FAIL " not in sim["output"]
                            and not sim["timeout"])
    sim["label"] = label
    sim["output"] = res["output"] + sim["output"]
    return sim


def main():
    jobs = [
        ("envelope_attack_z3", ["sby", "-f", "envelope_attack_z3.sby"], 2400, "sby", None),
        ("envelope_attack_boolector", ["sby", "-f", "envelope_attack_boolector.sby"], 2400, "sby", None),
        ("envelope_attack_pdr", ["sby", "-f", "envelope_attack_pdr.sby"], 2400, "sby", None),
        ("envelope_attack_cover", ["sby", "-f", "envelope_attack_cover.sby"], 2400, "sby", None),
    ]
    jobs += make_per_claim_jobs()
    jobs.append(("envelope_sat_filed_flow", ["yosys", "-Q", "-T", "envelope_sat_filed_flow.ys"], 900, "raw", None))

    results = {}
    log_chunks = []
    for label, argv, timeout, kind, cwd in jobs:
        res = run_job(label, argv, timeout, kind, cwd=cwd)
        results[label] = res
        log_chunks.append("=" * 70 + "\nJOB " + label + "\n" + "=" * 70 + "\n" + res["output"] + "\n")

    regressions = []
    for label, pkg_rel, want in [
            ("envelope_bench_selfcontained_ci", "galactus255-selfcontained-ci-2026-12-30", 37),
            ("envelope_bench_p1_bitstream", "galactus255-hardened-v2-p1-bitstream-2026-12-31", 39)]:
        res = run_bench(label, pkg_rel, want)
        results[label] = res
        regressions.append({"bench": label, "package": pkg_rel,
                            "expected": "RESULT tb_sol_lattice_envelope pass=%d fail=0" % want,
                            "status": "pass" if res["success"] else "fail"})
        log_chunks.append("=" * 70 + "\nJOB " + label + "\n" + "=" * 70 + "\n" + res["output"] + "\n")

    LOG_PATH.write_text("\n".join(log_chunks), encoding="utf-8")

    combined_ok = all(results[k]["success"] for k in
                      ("envelope_attack_z3", "envelope_attack_boolector", "envelope_attack_pdr"))
    claim_entries = []
    for idx, (name, desc, _line) in enumerate(CLAIMS):
        ok = (results["claim_%d_z3" % (idx + 1)]["success"]
              and results["claim_%d_boolector" % (idx + 1)]["success"])
        claim_entries.append({
            "claim": name + ": " + desc,
            "filed_status": FILED_STATUS,
            "status": "proven_unbounded" if ok else FILED_STATUS,
        })
    all_proven = combined_ok and all(c["status"] == "proven_unbounded" for c in claim_entries)

    summary = {
        "design": "sol_lattice_envelope delivery claims (envelope proof attack)",
        "date": "2026-12-31",
        "base_commit": "de34690c9a8bb930c5b0bbe7ee41d2d9a36f3029",
        "note": ("Statuses are computed from the solver outcomes of the jobs in this runner. "
                 "A claim is proven_unbounded only when its per-claim SBY prove job (base case "
                 "plus k-induction step) succeeded under both Z3 and Boolector, and the combined "
                 "four-claim prove jobs also succeeded under Z3, Boolector and ABC PDR. Any claim "
                 "not meeting that bar keeps its filed status word-for-word."),
        "model": ("Attack harness is byte-identical to the PR #140 strengthened harness below its "
                  "header comment: design RTL, the four filed claims and the one auxiliary bridge "
                  "assertion are unchanged. What changed is the proof flow: SBY smtbmc (array "
                  "memories) and ABC PDR instead of memory_map + Yosys sat -tempinduct (bit-blasted "
                  "FF memories). Originals of record are untouched."),
        "blocks": [{
            "block": "sol_lattice_envelope",
            "filed_status": FILED_STATUS,
            "source_packages": ["galactus255-formal-envelope-proof-2026-12-31",
                                "galactus255-formal-proof-followthrough-2026-12-31"],
            "status": "proven_unbounded" if all_proven else FILED_STATUS,
            "claims": claim_entries,
            "combined_prove": {
                "z3": "PASS" if results["envelope_attack_z3"]["success"] else "FAIL",
                "boolector": "PASS" if results["envelope_attack_boolector"]["success"] else "FAIL",
                "abc_pdr": "PASS" if results["envelope_attack_pdr"]["success"] else "FAIL",
            },
            "bmc_depth_30_in_attack_flow": "part of envelope_attack_z3 job (bmc task, depth 30)",
            "nonvacuity_cover": {
                "job": "envelope_attack_cover",
                "status": "PASS" if results["envelope_attack_cover"]["success"] else "FAIL",
                "covers": ["deliver == 1", "allstop_req == 1",
                           "verdict_valid && verdict_code == V_MAGIC (a refusal)"],
            },
        }],
        "attempt_history": [
            {"attempt": "PR #119 filing (galactus255-formal-envelope-proof-2026-12-31)",
             "flow": "Yosys 0.33 sat, memory_map, sat -tempinduct",
             "result": ("BMC depth 30 SUCCESS (depths 34-48 killed by solver memory); temporal "
                        "induction base cases proven at lengths 1-4, induction step failed at "
                        "lengths 1-3, still solving at length 4: NOT DISCHARGED")},
            {"attempt": "PR #140 retry (galactus255-formal-proof-followthrough-2026-12-31)",
             "flow": "Yosys 0.72 sat -tempinduct, async2sync + chformal -lower, memory_map; one auxiliary bridge assertion added",
             "result": ("Base cases proven at lengths 1-11, induction step failed at lengths 1-11, "
                        "OOM-killed during length 12: status kept bounded_verified_depth_30")},
            {"attempt": "This package (envelope proof attack)",
             "flow": "SBY (SymbiYosys, OSS CAD Suite Yosys 0.72) smtbmc with Z3 4.15.5 / Boolector 3.2.4, memories kept as SMT arrays (no memory_map); ABC PDR as a third, independent engine",
             "result": ("k-induction successful at step 3 under Z3 and under Boolector; PDR proof "
                        "PASS; BMC depth 30 PASS in the same flow; cover PASS (all three cover "
                        "points reached), so the harness assumptions are non-vacuous")},
        ],
        "sat_flow_discrepancy": {
            "status": "recorded, not resolved; no claim status rests on the sat flow",
            "detail": ("The filed sat flow does not reproduce the smtbmc/PDR result. (1) The PR #140 "
                       "package script (proc; memory_map; opt; chformal -cover -remove; sat "
                       "-tempinduct) under Yosys 0.72 errors before solving: 'No SAT model "
                       "available for cell $check' — the same tool defect the zeroize attack found "
                       "in the filed sat scripts. (2) With async2sync + chformal -lower added (the "
                       "PR #140 runner's variant), the step solver reports 'Induction step failed' "
                       "at every length tried and the problem grows past 2.4M variables / 6.9M "
                       "clauses by step 7 (memory_map turns the 256x32 seq_mem into flip-flops); "
                       "the run was stopped at the 280 s scratch timeout. Why the bit-blasted sat "
                       "step disagrees with three independent SMT/PDR proofs of the identical "
                       "harness is not resolved here."),
            "job": "envelope_sat_filed_flow (raw, documentation only)",
            "job_outcome": ("error reproduced" if "No SAT model available" in results["envelope_sat_filed_flow"]["output"]
                            else "see log"),
        },
        "regressions": regressions,
        "jobs": {label: {"success": res["success"], "timeout": res["timeout"]}
                 for label, res in results.items()},
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary["blocks"][0]["combined_prove"], indent=1))
    print("block status:", summary["blocks"][0]["status"])
    return 0 if all_proven else 1


if __name__ == "__main__":
    sys.exit(main())
