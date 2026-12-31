import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = json.loads(
    (HERE / "formal_envelope_proof_summary_2026-12-31.json").read_text(encoding="utf-8")
)
LOG = (HERE / "formal_envelope_proof_results_2026-12-31.log").read_text(encoding="utf-8")
HARNESS = (HERE / "sol_lattice_envelope_formal.v").read_text(encoding="utf-8")


def test_bmc_depth_30_succeeded():
    assert SUMMARY["bmc"]["deepest_completed_depth"] == 30
    assert "SUCCESS" in SUMMARY["bmc"]["result_at_deepest_completed_depth"]
    assert "SAT proof finished - no model found: SUCCESS!" in LOG


def test_induction_not_discharged_and_not_claimed():
    assert SUMMARY["temporal_induction"]["result"].startswith("NOT DISCHARGED")
    assert SUMMARY["temporal_induction"]["induction_step_failed_at_lengths"] == [1, 2, 3]
    assert "not achieved" in SUMMARY["unbounded_proof"]
    for claim in SUMMARY["claims"]:
        assert claim["status"] == "bounded_verified_depth_30"


def test_harness_carries_the_four_claims():
    for marker in (
        "verdict_src != 8'h00",
        "verdict_dst != 8'h00",
        "verdict_dst == my_addr",
        "deliver == 1'b0",
    ):
        assert marker in HARNESS
