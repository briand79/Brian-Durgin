import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = HERE / "formal_proof_followthrough_summary_2026-12-31.json"
LOG = HERE / "formal_proof_followthrough_results_2026-12-31.log"
SUMS = HERE / "SHA256SUMS.txt"

EXPECTED = {
    "ledger_hash_chain": ("bounded_verified_depth_12", 5),
    "aead_chacha20_poly1305": ("bounded_verified_depth_24", 5),
    "galactus_crypto_zeroize": ("bounded_verified_depth_4", 3),
    "qubit_pulse_sequencer_zeroize": ("not_discharged", 2),
    "sol_lattice_envelope": ("bounded_verified_depth_30", 4),
}
ALLOWED_STATUS = {"proven_unbounded", "not_discharged"}


def load_summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def block_entry(summary, name):
    for entry in summary["blocks"]:
        if entry["block"] == name:
            return entry
    raise AssertionError(name)


def allowed(status, bounded_status):
    return status in ALLOWED_STATUS or status == bounded_status


def test_summary_covers_five_blocks_with_expected_claim_counts():
    summary = load_summary()
    assert len(summary["blocks"]) == 5
    total = 0
    for name, spec in EXPECTED.items():
        entry = block_entry(summary, name)
        assert len(entry["claims"]) == spec[1], name
        total += spec[1]
        for claim in entry["claims"]:
            assert claim["status"] == entry["status"], claim
    assert total == 19


def test_statuses_are_honest_values():
    summary = load_summary()
    for name, spec in EXPECTED.items():
        entry = block_entry(summary, name)
        assert allowed(entry["status"], spec[0]), entry


def test_strengthened_files_exist():
    for name in [
        "ledger_hash_chain_strengthened_formal.v",
        "aead_chacha20_poly1305_strengthened_formal.v",
        "galactus_crypto_zeroize_probe_formal.v",
        "qubit_pulse_sequencer_zeroize_strengthened_model.v",
        "sol_lattice_envelope_strengthened_formal.v",
        "run_followthrough.py",
        "README.md",
    ]:
        assert (HERE / name).is_file(), name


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
