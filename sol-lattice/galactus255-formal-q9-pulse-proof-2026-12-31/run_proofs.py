import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG_PATH = HERE / "formal_q9_pulse_proof_results_2026-12-31.log"
SUMMARY_PATH = HERE / "formal_q9_pulse_proof_summary_2026-12-31.json"
BMC_MARKER = "SAT proof finished - no model found: SUCCESS"
INDUCTION_MARKER = "Induction step proven: SUCCESS"
REFUSAL_CLAIMS = [
    "an unknown or undeclared opcode starts no channel player and no capture (play_start and meas_start stay zero in the execute cycle)",
    "an unknown opcode raises fault with code F_OPCODE, halts the sequencer, and leaves dac_valid and adc_trig at zero on the next cycle (when zeroize and abort do not coincide; those take priority with their own fault codes)",
    "an undeclared-channel PLAY or MEASURE raises fault with code F_UNDECL and leaves dac_valid and adc_trig at zero on the next cycle (same priority note)",
]
ZEROIZE_CLAIMS = [
    "zeroize clears the instruction memory (read back as zero on the imem read port at an arbitrary probed address, with the probe held, no new writes or starts, and no new zeroize request)",
    "zeroize clears every waveform bank (read back as zero on the wave read port at an arbitrary probed channel and address, under the same held-probe conditions)",
]
FSM_CLAIMS = [
    "drive_enable asserts only in the GATE state",
    "readout_enable asserts only in the READOUT state",
    "correct_enable asserts only in the CORRECT state",
    "the three enables are pairwise mutually exclusive and none asserts in HOLD",
    "all_stop forces the HOLD state on the next cycle",
    "a start from IDLE without law_ok, quorum_ok and test_ok all set lands in HOLD (no drive)",
    "a start from IDLE with law_ok, quorum_ok and test_ok all set lands in CALIBRATE",
    "GATE is entered only from CALIBRATE, READOUT only from GATE, CORRECT only from READOUT",
    "the state never takes the illegal value 7 after reset",
]
BRIDGE_CLAIMS = [
    "adc_convst_a_n and adc_convst_b_n are low only inside the ADC_CONV_LOW window, and the window count never exceeds CONVST_PULSE_CLKS",
    "adc_rd_n is low only inside the ADC_RD_LOW and ADC_RD_HIGH windows",
    "adc_valid is high only in the ADC_HOLD state",
    "adc_valid rises only on completion of a full readout (previous state ADC_RD_HIGH with word index 7)",
    "a convst strobe falls only on a trigger accepted in ADC_IDLE with dac_valid low, on the bank selected by trig_ch[3]",
    "dac_sclk is high only inside the DAC_SHIFT window and dac_sync_n is low only inside that window",
    "dac_sync_n falls only on a launched transfer (previous state DAC_IDLE with a pending word)",
    "dac_ldac_n is low only inside the DAC_LDAC_LOW window and falls only after the DAC busy wait with dac_busy_n high",
    "tdm_oe is high only while adc_valid is high (the shared bus is driven only inside the ADC output window)",
]
RUNS = [
    ("sequencer_refusal", "bmc", "pulse_proof_bmc.ys", 40, 1200),
    ("sequencer_refusal", "induction", "pulse_proof_induction.ys", 16, 900),
    ("sequencer_zeroize", "bmc", "pulse_zeroize_bmc.ys", 270, 600),
    ("sequencer_zeroize", "induction", "pulse_zeroize_induction.ys", 30, 900),
    ("q9_control_fsm", "bmc", "fsm_proof_bmc.ys", 20, 300),
    ("q9_control_fsm", "induction", "fsm_proof_induction.ys", 12, 300),
    ("u9_bridge", "bmc", "bridge_proof_bmc.ys", 90, 1500),
    ("u9_bridge", "induction", "bridge_proof_induction.ys", 40, 1200),
]
GROUP_CLAIMS = {
    "sequencer_refusal": REFUSAL_CLAIMS,
    "sequencer_zeroize": ZEROIZE_CLAIMS,
    "q9_control_fsm": FSM_CLAIMS,
    "u9_bridge": BRIDGE_CLAIMS,
}


def run_script(script, timeout_s):
    try:
        proc = subprocess.run(
            ["yosys", "-Q", "-T", str(HERE / script)],
            cwd=str(HERE),
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
        text = proc.stdout + proc.stderr
        if proc.returncode in (-9, 137):
            text += "\nSOLVER KILLED (out of memory in this environment)\n"
        return text, False
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout or ""
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        return out, True


def key_lines(log, markers):
    return [line for line in log.splitlines() if any(m in line for m in markers)]


def main():
    outcomes = {}
    log_parts = ["Galactus-255 Q9 and pulse sequencer formal proof, 2026-12-31"]
    pre_log, pre_timed_out = run_script("pulse_full_preprocess.ys", 240)
    if pre_timed_out:
        pre_result = "TIMEOUT after 240 s in memory_map/opt preprocessing, full sequencer model not discharged in this environment"
    elif "ERROR" in pre_log:
        pre_result = "preprocessing ERROR, full sequencer model not discharged in this environment"
    else:
        pre_result = "preprocessing completed"
    log_parts.append("=== qubit_pulse_sequencer full model (pulse_full_preprocess.ys) ===")
    log_parts.append("outcome: " + pre_result)
    for group, kind, script, depth, timeout_s in RUNS:
        log, timed_out = run_script(script, timeout_s)
        marker = BMC_MARKER if kind == "bmc" else INDUCTION_MARKER
        ok = (marker in log) and not timed_out
        if timed_out:
            result = "TIMEOUT after " + str(timeout_s) + " s, not discharged"
        elif "SOLVER KILLED" in log:
            result = "KILLED (out of memory in this environment), not discharged"
        elif ok:
            result = "SUCCESS, no counterexample" if kind == "bmc" else "SUCCESS, claims hold unbounded"
        else:
            result = "FAILED, see markers in this log"
        outcomes[(group, kind)] = {"depth": depth, "result": result, "success": ok}
        log_parts.append("=== " + group + " " + kind + " (" + script + ", depth " + str(depth) + ") ===")
        log_parts.append("outcome: " + result)
        markers = ["SAT proof finished", "Induction", "Base case", "Solving problem", "ERROR", "FAIL"]
        found = key_lines(log, markers)
        log_parts.extend(found if found else ["(no solver result lines captured)"])
    groups = {}
    all_unbounded = True
    for group, claims in GROUP_CLAIMS.items():
        bmc_ok = outcomes[(group, "bmc")]["success"]
        ind_ok = outcomes[(group, "induction")]["success"]
        if ind_ok:
            status = "proven_unbounded"
        elif bmc_ok:
            status = "bounded_only"
            all_unbounded = False
        else:
            status = "not_discharged"
            all_unbounded = False
        groups[group] = {
            "bmc": outcomes[(group, "bmc")],
            "temporal_induction": outcomes[(group, "induction")],
            "claims": [{"claim": claim, "status": status} for claim in claims],
        }
    LOG_PATH.write_text("\n".join(log_parts) + "\n", encoding="utf-8")
    summary = {
        "design": "qubit_pulse_sequencer, q9_control_fsm and u9_bridge (Galactus-255 Q9 control side)",
        "date": "2026-12-31",
        "tool": "Yosys 0.33, built-in sat prover (BMC and temporal induction)",
        "full_sequencer_model": pre_result,
        "groups": groups,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0 if all_unbounded else 1


if __name__ == "__main__":
    sys.exit(main())
