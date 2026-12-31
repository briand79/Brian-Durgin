import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = HERE / "formal_node_proof_summary_2026-12-31.json"
HARNESS = HERE / "galactus255_top_formal.v"
ANYSEQ = chr(36) + "anyseq"
STUBS = [
    "stub_galactus_crypto.v",
    "stub_eight_laws_gate.v",
    "stub_qubit_pulse_sequencer.v",
    "stub_redteam_monitor.v",
    "stub_sol_lattice_envelope.v",
    "stub_ledger_hash_chain.v",
    "stub_sync_fifo.v",
    "stub_sol_lattice_aead_rx.v",
]


def load_summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def test_all_claims_proven_unbounded():
    summary = load_summary()
    assert len(summary["claims"]) == 7
    for entry in summary["claims"]:
        assert entry["status"] == "proven_unbounded", entry


def test_induction_result_recorded():
    summary = load_summary()
    assert summary["temporal_induction"]["induction_step"] == "proven"
    assert summary["bmc"]["depth"] == 10


def test_harness_carries_the_assertions():
    text = HARNESS.read_text(encoding="utf-8")
    assert text.count("assert (") >= 7
    assert "node_addr != 8'h00" in text
    assert "node_addr != 8'hFF" in text
    assert "h_we_sol0" in text
    assert "h_we_act256" in text
    assert "h_we_accept" in text


def test_stubs_are_free_output_models():
    for name in STUBS:
        text = (HERE / name).read_text(encoding="utf-8")
        assert ANYSEQ in text, name
