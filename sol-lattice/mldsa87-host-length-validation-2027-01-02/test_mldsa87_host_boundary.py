"""Checks for the host-side ML-DSA-87 length boundary.

Every expectation in this file comes from the filed record, read as
data -- nothing here re-runs, imports, or modifies the design RTL
or the filed sweep tooling:

- ``../galactus255-mldsa87-vectorsweep-2026-12-31/vectorsweep_full_results_2027-01-01.log``
  -- per-case published lengths and core verdicts for all 301 cases
  of the full sweep (2027-01-01 completion run).
- ``../galactus255-mldsa87-vectorsweep-2026-12-31/vectorsweep_results_2026-12-31.log``
  -- the original 230-case sweep record the full run re-checked.
- ``../galactus255-mldsa87-verify-2026-12-31/vectors/wycheproof_tc1_pk.hex``
  and ``..._sig.hex`` -- the one published valid pair filed as bytes.
- Both filed packages' ``SHA256SUMS.txt`` -- the before/after proof
  that the design RTL and the sweep tooling are byte-identical.

The boundary is a pure length pre-filter: it passes admitted bytes
through unchanged, so for any admitted pair the core's verdict is
by construction the filed verdict. The sweep checks below therefore
feed each filed case's published lengths through the boundary with
a stub core returning the filed verdict, and compare the end-to-end
outcome against the filed record case by case.

Runnable under pytest, or directly
(``python3 test_mldsa87_host_boundary.py``), which also writes the
results log and summary JSON next to this file.
"""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import mldsa87_host_boundary as boundary  # noqa: E402

SWEEP_PKG = HERE.parent / "galactus255-mldsa87-vectorsweep-2026-12-31"
C1_PKG = HERE.parent / "galactus255-mldsa87-verify-2026-12-31"
FULL_LOG = SWEEP_PKG / "vectorsweep_full_results_2027-01-01.log"
STANDARD_LOG = SWEEP_PKG / "vectorsweep_results_2026-12-31.log"

PK_LEN = boundary.MLDSA87_PUBLIC_KEY_LENGTH
SIG_LEN = boundary.MLDSA87_SIGNATURE_LENGTH

RESULTS = {}

_STATUSES = ("OK", "FINDING", "NON_VERDICT_X", "NOT_PRESENTABLE")


def _parse_case_line(line):
    tokens = line.split()
    rec = {"case": tokens[1]}
    for tok in tokens[2:]:
        if "=" in tok:
            key, value = tok.split("=", 1)
            rec[key] = value
        elif tok in _STATUSES:
            rec["status"] = tok
    for key in ("expect", "plen", "slen"):
        if key in rec:
            rec[key] = int(rec[key])
    if "got" in rec:
        rec["got"] = None if rec["got"] == "None" else int(rec["got"])
    return rec


def _parse_log(path):
    cases = {}
    for line in path.read_text().splitlines():
        if line.startswith("CASE "):
            rec = _parse_case_line(line)
            cases[rec["case"]] = rec
    return cases


def _never_called(pk, sig):  # pragma: no cover - sentinel
    raise AssertionError("core must not be called for a refused pair")


def test_finding_cases_refused_at_host():
    """(a) tc63, tc7, tc170: refused at the host boundary, by length."""
    full = _parse_log(FULL_LOG)
    # case -> (plen, slen, field named in the refusal, exact reason)
    expected = {
        "wycheproof_tc63": (2593, 4627, "public key length 2593 != 2592"),
        "wycheproof_tc7": (2592, 4628, "signature length 4628 != 4627"),
        "wycheproof_tc170": (2592, 4628, "signature length 4628 != 4627"),
    }
    for case, (plen, slen, reason) in expected.items():
        rec = full[case]
        # The filed record: published lengths, expected reject, core accepted.
        assert (rec["plen"], rec["slen"]) == (plen, slen), case
        assert rec["expect"] == 0 and rec["got"] == 1, case
        assert rec["status"] == "FINDING", case
        outcome = boundary.guarded_verify(
            bytes(plen), bytes(slen), _never_called
        )
        assert outcome.status == "REFUSED_AT_HOST", case
        assert str(outcome.refusal) == reason, case
        # End-to-end verdict is now the published expectation: reject.
        assert outcome.verdict == rec["expect"] == 0, case
    RESULTS["findings_refused_at_host"] = len(expected)


def test_standard_sweep_verdicts_identical():
    """(b) The original 230: admitted, verdicts identical, 0 changes."""
    full = _parse_log(FULL_LOG)
    standard_old = {
        case: rec
        for case, rec in _parse_log(STANDARD_LOG).items()
        if "got" in rec
    }
    standard = {
        case: rec for case, rec in full.items() if rec.get("class") == "standard"
    }
    assert len(standard) == 230
    assert len(standard_old) == 230
    changes = 0
    for case, rec in standard.items():
        # The full run's re-check of the original record, case by case:
        old = standard_old[case]
        assert (old["expect"], old["got"]) == (rec["expect"], rec["got"]), case
        # Standard-bench cases carry no plen/slen in the log: the
        # standard bench presented only exact-length inputs (every
        # wrong-length published case is in the ext_length class, and
        # the 2026-12-31 runner marked wrong lengths NOT_RUNNABLE).
        filed_got = rec["got"]
        outcome = boundary.guarded_verify(
            bytes(PK_LEN), bytes(SIG_LEN), lambda pk, sig: filed_got
        )
        assert outcome.status == "CORE_VERDICT", case
        if outcome.verdict != filed_got:
            changes += 1
    assert changes == 0
    RESULTS["standard_cases_checked"] = len(standard)
    RESULTS["standard_verdict_changes"] = changes


def test_full_sweep_outcomes_preserved():
    """All 301 filed cases: only wrong-length pairs change layer.

    Wrong-length pairs (the 7 ext_length cases) are refused at the
    host; all 7 are expected-reject, so their end verdict is
    unchanged and now comes from the host. Every other presented
    case is admitted with its filed outcome untouched, and the 15
    not-presentable mu cases are not presented at all.
    """
    full = _parse_log(FULL_LOG)
    assert len(full) == 301
    refused = admitted = not_presentable = 0
    for case, rec in full.items():
        if rec["status"] == "NOT_PRESENTABLE":
            not_presentable += 1
            continue
        plen = rec.get("plen", PK_LEN)
        slen = rec.get("slen", SIG_LEN)
        if (plen, slen) != (PK_LEN, SIG_LEN):
            outcome = boundary.guarded_verify(
                bytes(plen), bytes(slen), _never_called
            )
            assert outcome.status == "REFUSED_AT_HOST", case
            assert rec["class"] == "ext_length", case
            assert rec["expect"] == 0 and outcome.verdict == 0, case
            refused += 1
            continue
        filed_got = rec["got"] if rec["got"] is not None else 0
        outcome = boundary.guarded_verify(
            bytes(plen), bytes(slen), lambda pk, sig: filed_got
        )
        assert outcome.status == "CORE_VERDICT", case
        if rec["status"] in ("OK", "FINDING"):
            assert outcome.verdict == rec["got"], case
        admitted += 1
    assert refused == 7
    assert admitted == 279
    assert not_presentable == 15
    RESULTS["full_cases_checked"] = len(full)
    RESULTS["refused_at_host_wrong_length"] = refused
    RESULTS["admitted_outcome_unchanged"] = admitted
    RESULTS["not_presentable_mu"] = not_presentable


def test_malformed_lengths_refused():
    """(c) Short/long/zero lengths on key and signature: all refused."""
    pk = bytes.fromhex((C1_PKG / "vectors" / "wycheproof_tc1_pk.hex").read_text().strip())
    sig = bytes.fromhex((C1_PKG / "vectors" / "wycheproof_tc1_sig.hex").read_text().strip())
    assert len(pk) == PK_LEN and len(sig) == SIG_LEN
    # The exact published pair is admitted and reaches the core.
    calls = []
    outcome = boundary.guarded_verify(pk, sig, lambda p, s: calls.append(1) or 1)
    assert outcome.status == "CORE_VERDICT" and outcome.verdict == 1
    assert calls == [1]

    bad_pks = [b"", pk[:-1], pk + b"\x00", pk + b"\x00" * 100]
    bad_sigs = [b"", sig[:-1], sig + b"\x00", sig + b"\xff" * 100]
    refused = 0
    for bad in bad_pks:
        outcome = boundary.guarded_verify(bad, sig, _never_called)
        assert outcome.status == "REFUSED_AT_HOST"
        assert outcome.refusal.field == "public key"
        assert outcome.refusal.actual == len(bad)
        refused += 1
    for bad in bad_sigs:
        outcome = boundary.guarded_verify(pk, bad, _never_called)
        assert outcome.status == "REFUSED_AT_HOST"
        assert outcome.refusal.field == "signature"
        assert outcome.refusal.actual == len(bad)
        refused += 1
    # Both wrong: still refused (public key reported first).
    outcome = boundary.guarded_verify(b"", b"", _never_called)
    assert outcome.status == "REFUSED_AT_HOST"
    assert outcome.refusal.field == "public key"
    refused += 1
    RESULTS["malformed_length_refusals"] = refused


def test_filed_record_byte_identical():
    """(d) Both filed packages match their filed SHA256SUMS.txt."""
    checked = matched = 0
    for pkg in (SWEEP_PKG, C1_PKG):
        for line in (pkg / "SHA256SUMS.txt").read_text().splitlines():
            if not line.strip():
                continue
            digest, rel = line.split(None, 1)
            target = pkg / rel.strip().lstrip("./")
            actual = hashlib.sha256(target.read_bytes()).hexdigest()
            checked += 1
            if actual == digest:
                matched += 1
    assert checked == matched and checked > 0
    RESULTS["filed_record_files_checked"] = checked
    RESULTS["filed_record_files_matching"] = matched


_TESTS = (
    test_finding_cases_refused_at_host,
    test_standard_sweep_verdicts_identical,
    test_full_sweep_outcomes_preserved,
    test_malformed_lengths_refused,
    test_filed_record_byte_identical,
)


def main():
    for test in _TESTS:
        test()
        print(f"PASS {test.__name__}")
    summary = {
        "public_key_length": PK_LEN,
        "signature_length": SIG_LEN,
        **RESULTS,
    }
    lines = [
        "ML-DSA-87 host length validation -- results -- 2027-01-02",
        f"host contract: public key exactly {PK_LEN} bytes, "
        f"signature exactly {SIG_LEN} bytes",
        f"findings refused at host (tc63, tc7, tc170): "
        f"{RESULTS['findings_refused_at_host']}/3",
        f"standard sweep cases checked: {RESULTS['standard_cases_checked']}, "
        f"verdict changes: {RESULTS['standard_verdict_changes']}",
        f"full sweep cases checked: {RESULTS['full_cases_checked']}, "
        f"refused at host (wrong length): "
        f"{RESULTS['refused_at_host_wrong_length']}, "
        f"admitted with filed outcome unchanged: "
        f"{RESULTS['admitted_outcome_unchanged']}, "
        f"not presentable (mu): {RESULTS['not_presentable_mu']}",
        f"malformed-length refusals: {RESULTS['malformed_length_refusals']}",
        f"filed record files hash-checked: "
        f"{RESULTS['filed_record_files_matching']}/"
        f"{RESULTS['filed_record_files_checked']} match filed SHA256SUMS.txt",
        "ALL CHECKS PASS",
    ]
    (HERE / "host_length_validation_results_2027-01-02.log").write_text(
        "\n".join(lines) + "\n"
    )
    (HERE / "host_length_validation_summary_2027-01-02.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )
    print("\n".join(lines))


if __name__ == "__main__":
    main()
