import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = HERE / "envelope_proof_attack_summary_2026-12-31.json"
LOG = HERE / "envelope_proof_attack_results_2026-12-31.log"
SUMS = HERE / "SHA256SUMS.txt"

FILED_STATUS = "bounded_verified_depth_30"
CLAIM_NAMES = [
    "a_sol0_source_never_delivered",
    "a_sol0_destination_never_delivered",
    "a_deliver_only_for_routable_addresses",
    "a_reset_clears_delivery",
]


def load_summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def block(summary):
    assert len(summary["blocks"]) == 1
    return summary["blocks"][0]


def test_summary_covers_four_claims():
    entry = block(load_summary())
    assert entry["filed_status"] == FILED_STATUS
    assert len(entry["claims"]) == 4
    for claim, name in zip(entry["claims"], CLAIM_NAMES):
        assert claim["claim"].startswith(name), claim
        assert claim["filed_status"] == FILED_STATUS, claim
        assert claim["status"] == entry["status"], claim


def test_statuses_are_honest_values():
    entry = block(load_summary())
    assert entry["status"] in {"proven_unbounded", FILED_STATUS}, entry


def test_proven_status_matches_prove_jobs():
    summary = load_summary()
    entry = block(summary)
    jobs = summary["jobs"]
    if entry["status"] == "proven_unbounded":
        assert entry["combined_prove"] == {"z3": "PASS", "boolector": "PASS", "abc_pdr": "PASS"}
        assert jobs["envelope_attack_z3"]["success"]
        assert jobs["envelope_attack_boolector"]["success"]
        assert jobs["envelope_attack_pdr"]["success"]
        for idx in range(1, 5):
            assert jobs["claim_%d_z3" % idx]["success"]
            assert jobs["claim_%d_boolector" % idx]["success"]
        assert entry["nonvacuity_cover"]["status"] == "PASS"
        assert jobs["envelope_attack_cover"]["success"]


def test_regressions_recorded_and_passing():
    summary = load_summary()
    assert len(summary["regressions"]) == 2
    for entry in summary["regressions"]:
        assert entry["status"] == "pass", entry


def test_attack_files_exist():
    for name in [
        "sol_lattice_envelope_attack_formal.v",
        "sol_lattice_envelope_attack_cover_formal.v",
        "envelope_attack_z3.sby",
        "envelope_attack_boolector.sby",
        "envelope_attack_pdr.sby",
        "envelope_attack_cover.sby",
        "envelope_sat_filed_flow.ys",
        "run_envelope_attack.py",
        "README.md",
    ]:
        assert (HERE / name).is_file(), name


def test_harness_matches_strengthened_original_below_header():
    src = (HERE.parent / "galactus255-formal-proof-followthrough-2026-12-31"
           / "sol_lattice_envelope_strengthened_formal.v").read_text(encoding="utf-8")
    atk = (HERE / "sol_lattice_envelope_attack_formal.v").read_text(encoding="utf-8")
    marker = "// Galactus-255 FPGA prototype"
    assert src[src.index(marker):] == atk[atk.index(marker):]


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
