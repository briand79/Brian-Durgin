import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = HERE / "formal_q9_pulse_proof_summary_2026-12-31.json"
LOG = HERE / "formal_q9_pulse_proof_results_2026-12-31.log"
ALLOWED = {"proven_unbounded", "bounded_only", "not_discharged"}
ANYSEQ_FREE = chr(36) + "anyseq"


def load_summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def test_summary_covers_three_blocks_with_claims():
    summary = load_summary()
    groups = summary["groups"]
    assert set(groups) == {"sequencer_refusal", "sequencer_zeroize", "q9_control_fsm", "u9_bridge"}
    assert len(groups["sequencer_refusal"]["claims"]) == 3
    assert len(groups["sequencer_zeroize"]["claims"]) == 2
    assert len(groups["q9_control_fsm"]["claims"]) == 9
    assert len(groups["u9_bridge"]["claims"]) == 9
    for group in groups.values():
        for entry in group["claims"]:
            assert entry["status"] in ALLOWED, entry


def test_statuses_match_recorded_run_outcomes():
    summary = load_summary()
    for block in summary["groups"].values():
        bmc_ok = block["bmc"]["success"]
        ind_ok = block["temporal_induction"]["success"]
        if ind_ok:
            expected = "proven_unbounded"
        elif bmc_ok:
            expected = "bounded_only"
        else:
            expected = "not_discharged"
        for entry in block["claims"]:
            assert entry["status"] == expected, entry


def test_fsm_claims_proven_unbounded():
    summary = load_summary()
    for entry in summary["groups"]["q9_control_fsm"]["claims"]:
        assert entry["status"] == "proven_unbounded", entry


def test_bridge_claims_proven_unbounded():
    summary = load_summary()
    for entry in summary["groups"]["u9_bridge"]["claims"]:
        assert entry["status"] == "proven_unbounded", entry


def test_log_records_every_run():
    text = LOG.read_text(encoding="utf-8")
    for name in ["pulse_proof_bmc.ys", "pulse_proof_induction.ys", "pulse_zeroize_bmc.ys",
                 "pulse_zeroize_induction.ys", "fsm_proof_bmc.ys", "fsm_proof_induction.ys",
                 "bridge_proof_bmc.ys", "bridge_proof_induction.ys", "pulse_full_preprocess.ys"]:
        assert name in text, name
    assert text.count("outcome:") == 9


def test_harnesses_carry_the_assertions():
    fsm = (HERE / "q9_control_fsm_formal.v").read_text(encoding="utf-8")
    bridge = (HERE / "u9_bridge_formal.v").read_text(encoding="utf-8")
    pulse = (HERE / "qubit_pulse_sequencer_formal.v").read_text(encoding="utf-8")
    assert "drive_enable || state == GATE" in fsm
    assert "readout_enable || state == READOUT" in fsm
    assert "correct_enable || state == CORRECT" in fsm
    assert "state == HOLD" in fsm
    assert "adc_convst_a_n || adc_state == ADC_CONV_LOW" in bridge
    assert "adc_rd_n || adc_state == ADC_RD_LOW" in bridge
    assert "dac_sync_n || dac_state == DAC_SHIFT" in bridge
    assert "dac_ldac_n || dac_state == DAC_LDAC_LOW" in bridge
    refusal = (HERE / "qubit_pulse_sequencer_refusal_model.v").read_text(encoding="utf-8")
    zeroize = (HERE / "qubit_pulse_sequencer_zeroize_model.v").read_text(encoding="utf-8")
    assert "refuse_op" in refusal and "F_OPCODE" in refusal
    assert "refuse_acc" in refusal and "F_UNDECL" in refusal
    assert "f_zero_done_seen" in zeroize
    assert "imem_rdata == 32'd0" in zeroize
    assert ANYSEQ_FREE.replace("seq", "const") in zeroize


def test_formal_copies_match_originals_outside_formal_sections():
    pairs = [
        ("q9_control_fsm.v", "q9_control_fsm_formal.v"),
        ("u9_bridge.v", "u9_bridge_formal.v"),
        ("qubit_pulse_sequencer.v", "qubit_pulse_sequencer_formal.v"),
    ]
    for plain, formal in pairs:
        plain_text = (HERE / plain).read_text(encoding="utf-8")
        formal_text = (HERE / formal).read_text(encoding="utf-8")
        start = formal_text.index("`ifdef FORMAL")
        end = formal_text.index("`endif") + len("`endif")
        stripped = formal_text[:start] + formal_text[end:]
        plain_lines = [ln for ln in plain_text.splitlines() if ln.strip()]
        stripped_lines = [ln for ln in stripped.splitlines() if ln.strip()]
        assert stripped_lines == plain_lines, formal


def test_u9_bridge_fuzz_bench_passes_short_seeds(tmp_path):
    exe = tmp_path / "tb_u9_bridge_fuzz.vvp"
    build = subprocess.run(
        ["iverilog", "-g2005", "-o", str(exe),
         str(HERE / "u9_bridge.v"), str(HERE / "tb_u9_bridge_fuzz.v")],
        capture_output=True, text=True)
    assert build.returncode == 0, build.stderr
    total_checks = 0
    for seed in [20261231, 777, 424242]:
        run = subprocess.run(
            ["vvp", str(exe), "+seed=" + str(seed), "+cycles=3000"],
            capture_output=True, text=True, timeout=300)
        assert "U9FUZZ PASS seed=" + str(seed) in run.stdout, run.stdout[-2000:]
        for line in run.stdout.splitlines():
            if line.startswith("U9FUZZ seed="):
                total_checks += int(line.split("checks=")[1].split()[0])
    assert total_checks > 10000
