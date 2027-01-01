import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG_PATH = HERE / "sat_flow_resolution_results_2026-12-31.log"
SUMMARY_PATH = HERE / "sat_flow_resolution_summary_2026-12-31.json"
BUILD = HERE / "build"

MECHANISM = (
    "Yosys `sat` does not enforce $assume cells under -prove-asserts unless "
    "-set-assumes is passed. The filed sat scripts omit -set-assumes (and, "
    "under Yosys 0.72, also omit chformal -lower, so they error on $check "
    "cells before solving). smtbmc enforces $assume cells by construction. "
    "Every sat 'counterexample' in the two attack packages is a trace that "
    "violates a harness $assume; with -set-assumes added, the sat flow "
    "agrees with smtbmc on both models."
)


def run_job(label, argv, timeout, expect, cwd=None):
    """expect: dict with 'kind' in {yosys_sat_success, yosys_sat_fail,
    yosys_error_check, sby_fail_line335, sby_pass, grep} plus parameters."""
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
    kind = expect["kind"]
    if kind == "yosys_sat_success":
        ok = (rc == 0) and ("SUCCESS!" in out) and not timed_out
        outcome = "SUCCESS" if ok else ("TIMEOUT" if timed_out else "FAIL")
    elif kind == "yosys_sat_fail":
        ok = ("model found: FAIL!" in out) and not timed_out
        outcome = "FAIL (counterexample found)" if ok else ("TIMEOUT" if timed_out else "UNEXPECTED")
    elif kind == "yosys_error_check":
        ok = ("No SAT model available for cell" in out) and ("$check" in out) and not timed_out
        outcome = "ERROR ($check cell, before solving)" if ok else ("TIMEOUT" if timed_out else "UNEXPECTED")
    elif kind == "sby_fail_line335":
        ok = ("DONE (FAIL" in out) and ("335" in out) and not timed_out
        outcome = "FAIL at assertion line 335 (expected)" if ok else ("TIMEOUT" if timed_out else "UNEXPECTED")
    elif kind == "sby_pass":
        ok = ("DONE (PASS" in out) and not timed_out
        outcome = "PASS" if ok else ("TIMEOUT" if timed_out else "UNEXPECTED")
    elif kind == "grep":
        ok = all(s in out for s in expect["present"]) and not any(
            s in out for s in expect.get("absent", [])) and not timed_out
        outcome = expect["outcome"] if ok else ("TIMEOUT" if timed_out else "UNEXPECTED")
    else:
        raise ValueError(kind)
    return {"label": label, "success": bool(ok), "outcome": outcome,
            "timeout": timed_out, "output": out}


def main():
    BUILD.mkdir(exist_ok=True)
    jobs = {}

    def record(job):
        jobs[job["label"]] = {k: job[k] for k in ("success", "outcome", "timeout")}
        return job

    plan = [
        # --- minimal reproduction ---
        ("min_sat_noassumes",
         ["yosys", "-Q", "min_sat_noassumes.ys"], 300,
         {"kind": "yosys_sat_fail"}),
        ("min_sat_assumes",
         ["yosys", "-Q", "min_sat_assumes.ys"], 300,
         {"kind": "yosys_sat_success"}),
        ("min_smtbmc",
         ["sby", "-f", "min_smtbmc.sby"], 600,
         {"kind": "sby_pass"}),
        # --- sequencer: the disagreement as filed ---
        ("seq_filed_flow",
         ["yosys", "-Q", "pulse_zeroize_sat_filed_flow.ys"], 900,
         {"kind": "yosys_error_check"}),
        ("seq_lower_noassumes",
         ["yosys", "-Q", "pulse_zeroize_sat_lower_bmc6.ys"], 900,
         {"kind": "yosys_sat_fail"}),
        # --- sequencer: corrected flow ---
        ("seq_corrected_bmc",
         ["yosys", "-Q", "pulse_zeroize_sat_corrected_bmc.ys"], 900,
         {"kind": "yosys_sat_success"}),
        ("seq_corrected_induction",
         ["yosys", "-Q", "pulse_zeroize_sat_corrected_induction.ys"], 1800,
         {"kind": "yosys_sat_success"}),
        # --- sequencer: referee (smtbmc with the assumes removed) ---
        ("seq_smtbmc_noassume_referee",
         ["sby", "-f", "noassume_bmc.sby"], 900,
         {"kind": "sby_fail_line335"}),
        # --- envelope: the disagreement as filed ---
        ("env_filed_flow",
         ["yosys", "-Q", "envelope_sat_filed_flow.ys"], 1800,
         {"kind": "yosys_error_check"}),
        # --- envelope: corrected flow ---
        ("env_corrected_induction",
         ["yosys", "-Q", "envelope_sat_corrected_induction.ys"], 7200,
         {"kind": "yosys_sat_success"}),
    ]
    outputs = []
    for label, argv, timeout, expect in plan:
        job = record(run_job(label, argv, timeout, expect))
        outputs.append("=" * 78 + "\nJOB %s\n" % label + "=" * 78 + "\n" + job["output"])

    # --- sequencer: iverilog replay referee ---
    for label, tb, expect in [
        ("seq_replay_violation", "tb_replay.v",
         {"kind": "grep",
          "present": ["L335 VIOLATED", "model_simreplay.v:318", "model_simreplay.v:335"],
          "outcome": "violation reproduced; the model's own assume statements (lines 316-321) fire on the same trace"}),
        ("seq_replay_control", "tb_control.v",
         {"kind": "grep",
          "present": ["L335_ok=1"],
          "absent": ["VIOLATED", "ERROR"],
          "outcome": "no violation and no assume error when the harness assumptions are honored"}),
    ]:
        comp = subprocess.run(
            ["iverilog", "-g2012", "-DFORMAL", "-o", str(BUILD / (tb + ".vvp")),
             "model_simreplay.v", tb],
            cwd=str(HERE), capture_output=True, text=True, timeout=300)
        if comp.returncode != 0:
            job = {"label": label, "success": False, "outcome": "COMPILE FAILED",
                   "timeout": False, "output": comp.stdout + comp.stderr}
        else:
            job = record(run_job(label, ["vvp", str(BUILD / (tb + ".vvp"))], 300, expect))
        outputs.append("=" * 78 + "\nJOB %s\n" % label + "=" * 78 + "\n" + job["output"])
        jobs[label] = {k: job[k] for k in ("success", "outcome", "timeout")}

    LOG_PATH.write_text("\n".join(outputs), encoding="utf-8")
    summary = {
        "resolution": "resolved",
        "mechanism": MECHANISM,
        "wrong_side": ("the filed sat scripts: they omit chformal -lower "
                       "(Yosys 0.72 sat cannot model $check cells) and omit "
                       "-set-assumes (sat then silently drops every $assume "
                       "cell, so it solves a problem without the harness's "
                       "environment assumptions). smtbmc was right; the "
                       "design and the harness were right."),
        "claim_status_changes": "none: all 19 claims remain proven_unbounded on the smtbmc/PDR evidence of PRs #140, #143 and #144",
        "design_rtl_changes": "none",
        "jobs": jobs,
        "all_expectations_met": all(j["success"] for j in jobs.values()),
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v["outcome"] for k, v in jobs.items()}, indent=2))
    print("all_expectations_met:", summary["all_expectations_met"])


if __name__ == "__main__":
    main()
