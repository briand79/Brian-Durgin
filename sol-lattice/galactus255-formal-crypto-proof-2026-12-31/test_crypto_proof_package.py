import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = HERE / "formal_crypto_proof_summary_2026-12-31.json"
LOG = HERE / "formal_crypto_proof_results_2026-12-31.log"
CONTROL = HERE / "galactus_crypto_formal.v"
ZEROIZE = HERE / "galactus_crypto_zeroize_formal.v"
ANYSEQ = chr(36) + "anyseq"


def load_summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def test_claim_counts_and_statuses():
    summary = load_summary()
    claims = summary["claims"]
    assert len(claims) == 12
    control = claims[:9]
    zeroize = claims[9:]
    for entry in control:
        assert entry["status"] == "proven_unbounded", entry
    for entry in zeroize:
        assert entry["status"] == "bounded_verified_depth_4", entry


def test_run_outcomes_recorded():
    summary = load_summary()
    runs = summary["runs"]
    assert runs["control_bmc"]["passed"] is True
    assert runs["control_prove"]["passed"] is True
    assert runs["control_prove"]["k_induction"] is True
    assert runs["zeroize_bmc"]["passed"] is True
    assert runs["zeroize_prove"]["passed"] is False
    assert runs["zeroize_prove"]["outcome"] == "timeout"


def test_log_records_the_same_outcomes():
    text = LOG.read_text(encoding="utf-8")
    assert "control_prove: PASS" in text
    assert "zeroize_bmc: PASS" in text
    assert "zeroize_prove: NOT DISCHARGED (timeout)" in text
    assert "control claims status: proven_unbounded" in text
    assert "zeroize claims status: bounded_verified_depth_4" in text


def test_control_harness_carries_the_claims():
    text = CONTROL.read_text(encoding="utf-8")
    assert text.count("assert (") >= 40
    assert "f_reaches_sealed" in text
    assert "attempts <= 3'd5" in text
    assert "res_n == 4'd10" in text
    assert "FORMAL_RAM_ABSTRACT" in text


def test_zeroize_harness_carries_the_claims():
    text = ZEROIZE.read_text(encoding="utf-8")
    assert text.count("assert (") >= 25
    assert "f_allzero" in text
    assert "f_zw_ok" in text
    assert "f_zread_ok" in text
    assert "8192" in text


def test_stubs_are_free_output_models():
    for name in ["stub_sha256_stream.v", "stub_lms_verify.v"]:
        text = (HERE / name).read_text(encoding="utf-8")
        assert ANYSEQ in text, name


def test_sby_files_use_smtbmc_z3():
    for name in ["crypto_proof.sby", "zeroize_proof.sby"]:
        text = (HERE / name).read_text(encoding="utf-8")
        assert "smtbmc z3" in text, name
        assert "mode prove" in text, name
