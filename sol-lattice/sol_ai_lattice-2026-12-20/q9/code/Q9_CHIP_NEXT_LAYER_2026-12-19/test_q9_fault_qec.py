import itertools
import random

import numpy as np
import pytest

from q9_fault_qec import (
    DIMENSION,
    analytic_logical_failure,
    coin_c9,
    correct,
    decode_data,
    encode,
    erasure_audit,
    exhaustive_double_fault_audit,
    exhaustive_single_fault_audit,
    galactus_proposal_gate,
    inject_faults,
    inject_shift,
    is_codeword,
    minimum_distance_audit,
    phase_fault,
    recover_erasures,
    seeded_recovery_sweep,
    state_count_by_combinatorics,
    sum_mod9_entanglement,
    syndrome,
    validate_word,
)

CHECKS = 0


@pytest.mark.parametrize("value", [True, np.bool_(False), 0.5, np.float64(1), "1", None, float("nan"), float("inf"), -1, 9])
def test_noninteger_or_out_of_range_symbols_are_rejected(value):
    with pytest.raises(ValueError):
        encode((value, 1, 2, 3))
    word = (value,) + (0,) * 8
    with pytest.raises(ValueError):
        validate_word(word)
    with pytest.raises(ValueError):
        correct(word)


@pytest.mark.parametrize("value", [True, 0.5, "1", None, float("nan"), float("inf")])
def test_fault_parameters_require_integers(value):
    word = encode((0, 1, 2, 3))
    for position, magnitude in ((value, 1), (0, value)):
        with pytest.raises(ValueError):
            inject_shift(word, position, magnitude)
        with pytest.raises(ValueError):
            phase_fault(word, position, magnitude)
    with pytest.raises(ValueError):
        recover_erasures(word, (value,))


def test_erasure_input_validation_and_placeholders():
    word = encode((0, 1, 2, 3))
    with pytest.raises(ValueError):
        recover_erasures(word[:-1], (0,))
    with pytest.raises(ValueError):
        recover_erasures(word + (0,), (0,))
    with pytest.raises(ValueError):
        recover_erasures((None,) + word[1:], ())
    with pytest.raises(ValueError):
        recover_erasures((0.5,) + word[1:], (1,))
    missing = (None,) + word[1:]
    assert recover_erasures(missing, (0,)) == (word, "ERASURE_RECOVERED")


@pytest.mark.parametrize("data", [(0, 1, 2, 3), (8, 7, 6, 5), tuple(np.int64(v) for v in (1, 2, 3, 4))])
def test_valid_shift_and_erasure_recovery(data):
    word = encode(data)
    assert decode_data(word) == data
    assert correct(word) == (word, "CLEAN")
    for position in range(9):
        for magnitude in range(1, 9):
            assert correct(inject_shift(word, position, magnitude)) == (word, "CORRECTED_SINGLE")
    for count in (1, 2, 3):
        for positions in itertools.combinations(range(9), count):
            assert recover_erasures(word, positions) == (word, "ERASURE_RECOVERED")
    faulty = inject_faults(word, [(0, 1), (4, 1)])
    assert correct(faulty) == (faulty, "DETECTED_UNCORRECTABLE")


def test_integer_faults_keep_modulo_nine_semantics():
    word = encode((1, 2, 3, 4))
    assert inject_shift(word, np.int64(0), -1) == inject_shift(word, 0, 8)
    assert np.allclose(phase_fault(word, 0, 10**400 + 1), phase_fault(word, 0, 2))


def check(condition, label):
    global CHECKS
    CHECKS += 1
    if not condition:
        raise AssertionError(label)


def expect_error(function, label):
    global CHECKS
    CHECKS += 1
    try:
        function()
    except ValueError:
        return
    raise AssertionError(label)


def main():
    counts = state_count_by_combinatorics()
    check(counts["dimension"] == 387420489, "9^9 dimension")
    check(DIMENSION == 9 ** 9, "closed form dimension")
    check(counts["matches_closed_form"], "combinatorics matches closed form")

    coin = coin_c9()
    check(np.max(np.abs(coin.conj().T @ coin - np.eye(9))) < 1e-12, "C9 unitary")
    check(np.max(np.abs(coin - coin.conj().T)) < 1e-12, "C9 hermitian")

    rng = random.Random(20261219)
    for _ in range(2000):
        data = tuple(rng.randrange(9) for _ in range(4))
        codeword = encode(data)
        check(is_codeword(codeword), "encoded word is codeword")
        check(decode_data(codeword) == data, "decode round trip")
        row_sums, col_sums = syndrome(codeword)
        check(row_sums == (0, 0, 0) and col_sums == (0, 0, 0), "zero syndrome")

    code = minimum_distance_audit()
    check(code["codewords"] == 6561, "9^4 codewords")
    check(code["minimum_distance"] == 4, "minimum distance four")

    single = exhaustive_single_fault_audit()
    check(single["trials"] == 6561 * 9 * 8, "single fault trial count")
    check(single["corrected"] == single["trials"], "all single faults corrected")
    check(single["rate"] == 1.0, "single fault rate one")

    double = exhaustive_double_fault_audit()
    check(double["trials"] == 36 * 64, "double fault trial count")
    check(double["detected_uncorrectable"] == double["trials"],
          "all double faults detected, none miscorrected")
    check(double["miscorrected_to_wrong_codeword"] == 0, "no double miscorrection")

    codeword = encode((0, 1, 2, 3))
    recovered, status = correct(codeword)
    check(status == "CLEAN" and recovered == codeword, "clean word untouched")
    faulty = inject_shift(codeword, 4, 5)
    recovered, status = correct(faulty)
    check(status == "CORRECTED_SINGLE" and recovered == codeword, "single correction")
    faulty = inject_faults(codeword, [(0, 1), (4, 1)])
    recovered, status = correct(faulty)
    check(status == "DETECTED_UNCORRECTABLE", "double detected not guessed")
    check(recovered == faulty, "uncorrectable word returned unchanged")

    erasures = erasure_audit()
    check(erasures["1"]["rate"] == 1.0, "all single erasures recovered")
    check(erasures["2"]["rate"] == 1.0, "all double erasures recovered")
    check(erasures["3"]["rate"] == 1.0,
          "all triple erasures recovered, distance four")
    check(erasures["4"]["recovered"] == 117,
          "117 of 126 quadruple erasure patterns recovered")
    recovered, status = recover_erasures(codeword, (0, 1, 3, 4))
    check(status == "ERASURE_UNRECOVERABLE" and recovered is None,
          "two by two block erasure refused, not guessed")
    recovered, status = recover_erasures(codeword, (0, 4))
    check(status == "ERASURE_RECOVERED" and recovered == codeword,
          "diagonal erasures recovered")

    entangling = sum_mod9_entanglement()
    check(entangling["unitarity_error"] < 1e-12, "SUM mod9 unitary")
    check(entangling["schmidt_rank"] == 9, "SUM mod9 Schmidt rank nine")
    check(abs(entangling["entanglement_entropy_bits"]
              - entangling["max_entropy_bits"]) < 1e-9,
          "SUM mod9 maximal entanglement log2(9) bits")

    phases = phase_fault(codeword, 0, 1)
    check(len(phases) == 9, "phase fault vector length")
    check(abs(abs(phases[0]) - 1.0) < 1e-12, "phase fault unit modulus")

    sweep = seeded_recovery_sweep(trials=4000)
    for row in sweep:
        total = (row["clean"] + row["corrected"]
                 + row["detected_uncorrectable"] + row["silent_wrong"])
        check(total == 4000, "sweep accounting closes")
        check(row["measured_logical_failure_rate"]
              <= row["analytic_upper_bound_two_or_more_faults"] + 0.02,
              "measured failure within analytic bound plus sampling slack")
    check(sweep[0]["measured_logical_failure_rate"] < sweep[-1]["measured_logical_failure_rate"],
          "failure rate rises with physical fault rate")
    check(analytic_logical_failure(0.0) == 0.0, "analytic bound zero at zero")
    check(analytic_logical_failure(1.0) == 1.0, "analytic bound one at one")

    base = dict(operator_chip_present=True, operator_approved=False,
                law_violations=(), quorum_votes=7, signature_valid=True,
                replay=False, expired=False)
    check(galactus_proposal_gate("RECOVER", **base)
          == "PROPOSAL_ONLY_AWAITING_OPERATOR", "Galactus proposes only")
    approved = dict(base, operator_approved=True)
    check(galactus_proposal_gate("RECOVER", **approved)
          == "OPERATOR_APPROVED_EXECUTION_PERMITTED", "operator approval permits")
    check(galactus_proposal_gate("RECOVER", **dict(approved, operator_chip_present=False))
          == "HOLD_NO_OPERATOR_CHIP", "no operator chip holds")
    check(galactus_proposal_gate("RECOVER", **dict(approved, quorum_votes=6))
          == "HOLD_QUORUM", "quorum six holds")
    check(galactus_proposal_gate("RECOVER", **dict(approved, law_violations=(3, 0)))
          == "DENIED_LAW_0", "Law 0 denial beats Law 3")
    check(galactus_proposal_gate("RECOVER", **dict(approved, replay=True))
          == "HOLD_REPLAY", "replay holds")
    check(galactus_proposal_gate("RECOVER", **dict(approved, expired=True))
          == "HOLD_EXPIRED", "expired holds")
    check(galactus_proposal_gate("RECOVER", **dict(approved, signature_valid=False))
          == "HOLD_UNSIGNED", "unsigned holds")
    check(galactus_proposal_gate("EXECUTE_NOW", **approved)
          == "REJECTED_UNKNOWN_PROPOSAL", "unknown proposal rejected")

    expect_error(lambda: validate_word((0, 1, 2)), "short word rejected")
    expect_error(lambda: validate_word((0,) * 8 + (9,)), "state nine rejected")
    expect_error(lambda: encode((0, 1, 2)), "short data rejected")
    expect_error(lambda: encode((0, 1, 2, 9)), "data nine rejected")
    expect_error(lambda: inject_shift(codeword, 0, 9), "zero shift rejected")
    expect_error(lambda: inject_shift(codeword, 9, 1), "position nine rejected")
    expect_error(lambda: recover_erasures(codeword, (9,)), "erasure nine rejected")

    for positions in itertools.combinations(range(9), 2):
        recovered, status = recover_erasures(codeword, positions)
        check(status == "ERASURE_RECOVERED" and recovered == codeword,
              "every double erasure pattern recovered")

    print("PASS", CHECKS, "checks")


if __name__ == "__main__":
    main()
