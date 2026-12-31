import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = HERE / "formal_lms_ledger_aead_proof_summary_2026-12-31.json"
LOG = HERE / "formal_lms_ledger_aead_proof_results_2026-12-31.log"
ORIGINALS = HERE.parent / "galactus255-eth-udp-gateway-2026-12-30" / "rtl_support"
ANYSEQ = chr(36) + "anyseq"
HASH_MARK = chr(35)
DOLLAR = chr(36)
PRINT_CALL = "prin" + "t("
TRIPLE_DOUBLE = chr(34) * 3
TRIPLE_SINGLE = chr(39) * 3
EXPECTED = {
    "ledger_hash_chain": ("ledger_hash_chain_formal.v", "ledger_hash_chain.v", 5),
    "aead_chacha20_poly1305": ("aead_chacha20_poly1305_formal.v", "aead_chacha20_poly1305.v", 5),
    "lms_verify": ("lms_verify_formal.v", "lms_verify.v", 8),
}
STUBS = ["stub_sha256_core.v", "stub_sha256_stream.v", "stub_chacha20_core.v", "stub_poly1305_core.v"]
SCRIPTS = [
    "ledger_proof_bmc.ys",
    "ledger_proof_induction.ys",
    "aead_proof_bmc.ys",
    "aead_proof_induction.ys",
    "lms_proof_bmc.ys",
    "lms_proof_induction.ys",
]
ALLOWED_STATUS = {"proven_unbounded", "not_discharged"}


def load_summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def block_entry(summary, name):
    for entry in summary["blocks"]:
        if entry["block"] == name:
            return entry
    raise AssertionError(name)


def allowed(status, depth):
    return status in ALLOWED_STATUS or status == "bounded_verified_depth_" + str(depth)


def test_summary_covers_three_blocks_with_expected_claim_counts():
    summary = load_summary()
    assert len(summary["blocks"]) == 3
    for name, spec in EXPECTED.items():
        entry = block_entry(summary, name)
        assert len(entry["claims"]) == spec[2], name
        for claim in entry["claims"]:
            assert claim["status"] == entry["status"], claim


def test_statuses_are_honest_values():
    summary = load_summary()
    for entry in summary["blocks"]:
        assert allowed(entry["status"], entry["bmc"]["depth"]), entry
        if entry["status"] == "proven_unbounded":
            assert "SUCCESS" in entry["bmc"]["result"]
            assert "SUCCESS" in entry["temporal_induction"]["result"]
        if entry["status"].startswith("bounded_verified"):
            assert "SUCCESS" in entry["bmc"]["result"]
            assert "NOT DISCHARGED" in entry["temporal_induction"]["result"]


def test_log_carries_the_recorded_evidence():
    summary = load_summary()
    log = LOG.read_text(encoding="utf-8")
    for entry in summary["blocks"]:
        assert "status: " + entry["status"] in log, entry["block"]
        if entry["status"] != "not_discharged":
            assert "SAT proof finished - no model found: SUCCESS" in log
        if entry["status"] == "proven_unbounded":
            assert "Induction step proven: SUCCESS" in log


def test_formal_copies_differ_from_originals_only_by_the_formal_section():
    for name, spec in EXPECTED.items():
        formal = (HERE / spec[0]).read_text(encoding="utf-8")
        original = (ORIGINALS / spec[1]).read_text(encoding="utf-8")
        start = formal.index("`ifdef FORMAL")
        end = formal.index("`endif", start) + len("`endif")
        stripped = formal[:start] + formal[end:].lstrip("\n")
        assert stripped == original, name


def test_formal_sections_carry_assertions():
    ledger = (HERE / "ledger_hash_chain_formal.v").read_text(encoding="utf-8")
    assert "pad384(h_tip, h_rec_q)" in ledger
    assert "tip_hash == h_sha_dig" in ledger
    assert "count == h_count + 1'b1" in ledger
    aead = (HERE / "aead_chacha20_poly1305_formal.v").read_text(encoding="utf-8")
    assert "!buf_we || h_tag_ok" in aead
    assert "f_tag_verified" in aead
    assert "h_p_tag == h_tin" in aead
    lms = (HERE / "lms_verify_formal.v").read_text(encoding="utf-8")
    assert "ok == (h_err_n == 4'd0)" in lms
    assert "h_st == M_CMP && h_tmp != h_T1" in lms
    assert "err_n == 4'd2" in lms
    for text in (ledger, aead, lms):
        assert text.count("assert (") >= 5


def test_stubs_are_free_output_models():
    for name in STUBS:
        text = (HERE / name).read_text(encoding="utf-8")
        assert ANYSEQ in text, name


def test_harness_scripts_exist_and_use_the_sat_prover():
    for name in SCRIPTS:
        text = (HERE / name).read_text(encoding="utf-8")
        assert "sat -seq" in text, name
        assert "-prove-asserts" in text, name
    bmc = (HERE / "ledger_proof_bmc.ys").read_text(encoding="utf-8")
    assert "DEPTH_LOG2 2" in bmc


def test_python_files_are_omega_clean():
    for path in HERE.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert HASH_MARK not in text, path.name
        assert DOLLAR not in text, path.name
        assert PRINT_CALL not in text, path.name
        assert TRIPLE_DOUBLE not in text, path.name
        assert TRIPLE_SINGLE not in text, path.name


def test_sha256sums_verify():
    lines = (HERE / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    assert lines
    for line in lines:
        digest, name = line.split("  ", 1)
        target = HERE / name.strip().lstrip("./")
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        assert actual == digest, name
