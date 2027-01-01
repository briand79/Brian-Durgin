import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = HERE / "sat_flow_resolution_summary_2026-12-31.json"
LOG = HERE / "sat_flow_resolution_results_2026-12-31.log"
SUMS = HERE / "SHA256SUMS.txt"

EXPECTED_OUTCOMES = {
    "min_sat_noassumes": "FAIL (counterexample found)",
    "min_sat_assumes": "SUCCESS",
    "min_smtbmc": "PASS",
    "seq_filed_flow": "ERROR ($check cell, before solving)",
    "seq_lower_noassumes": "FAIL (counterexample found)",
    "seq_corrected_bmc": "SUCCESS",
    "seq_corrected_induction": "SUCCESS",
    "seq_smtbmc_noassume_referee": "FAIL at assertion line 335 (expected)",
    "env_filed_flow": "ERROR ($check cell, before solving)",
    "env_corrected_induction": "SUCCESS",
}


def load_summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def test_resolution_recorded():
    summary = load_summary()
    assert summary["resolution"] == "resolved"
    assert "-set-assumes" in summary["mechanism"]
    assert summary["claim_status_changes"].startswith("none")
    assert summary["design_rtl_changes"] == "none"


def test_all_jobs_met_expectations():
    summary = load_summary()
    assert summary["all_expectations_met"]
    for label, outcome in EXPECTED_OUTCOMES.items():
        job = summary["jobs"][label]
        assert job["success"], label
        assert job["outcome"] == outcome, (label, job["outcome"])
    for label in ("seq_replay_violation", "seq_replay_control"):
        assert summary["jobs"][label]["success"], label


def test_corrected_flows_agree_with_smtbmc():
    jobs = load_summary()["jobs"]
    assert jobs["seq_corrected_bmc"]["outcome"] == "SUCCESS"
    assert jobs["seq_corrected_induction"]["outcome"] == "SUCCESS"
    assert jobs["env_corrected_induction"]["outcome"] == "SUCCESS"
    assert jobs["min_smtbmc"]["outcome"] == "PASS"


def test_files_exist():
    for name in [
        "qubit_pulse_sequencer_zeroize_strengthened_model.v",
        "qubit_pulse_sequencer_zeroize_attack_model.v",
        "sol_lattice_envelope_attack_formal.v",
        "pulse_zeroize_sat_filed_flow.ys",
        "pulse_zeroize_sat_lower_bmc6.ys",
        "pulse_zeroize_sat_corrected_bmc.ys",
        "pulse_zeroize_sat_corrected_induction.ys",
        "envelope_sat_filed_flow.ys",
        "envelope_sat_corrected_induction.ys",
        "min_assume.v",
        "min_sat_noassumes.ys",
        "min_sat_assumes.ys",
        "min_smtbmc.sby",
        "model_noassume.v",
        "noassume_bmc.sby",
        "model_simreplay.v",
        "tb_replay.v",
        "tb_control.v",
        "run_sat_resolution.py",
        "README.md",
    ]:
        assert (HERE / name).is_file(), name


def test_models_match_filed_packages():
    zdir = HERE.parent / "galactus255-zeroize-proof-attack-2026-12-31"
    edir = HERE.parent / "galactus255-envelope-proof-attack-2026-12-31"
    for name in [
        "qubit_pulse_sequencer_zeroize_strengthened_model.v",
        "qubit_pulse_sequencer_zeroize_attack_model.v",
        "pulse_zeroize_sat_filed_flow.ys",
        "pulse_zeroize_sat_lower_bmc6.ys",
    ]:
        assert (HERE / name).read_bytes() == (zdir / name).read_bytes(), name
    for name in [
        "sol_lattice_envelope_attack_formal.v",
        "envelope_sat_filed_flow.ys",
    ]:
        assert (HERE / name).read_bytes() == (edir / name).read_bytes(), name


def test_log_exists_and_is_nonempty():
    assert LOG.is_file() and LOG.stat().st_size > 0


def test_sha256sums_match():
    seen = {}
    for line in SUMS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, name = line.split(None, 1)
        seen[name.strip()] = digest
    assert seen
    for name, digest in seen.items():
        path = HERE / name
        assert path.is_file(), name
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        assert actual == digest, name


def test_no_credit_line_names_an_ai():
    banned = ["Code by " + "Claude", "Code by " + "Muse"]
    for path in HERE.iterdir():
        if path.is_file() and path.suffix in {".md", ".py", ".v", ".ys", ".sby", ".json", ".txt", ".log"}:
            text = path.read_text(encoding="utf-8", errors="replace")
            for phrase in banned:
                assert phrase not in text, (path.name, phrase)
