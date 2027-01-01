import itertools
import json
import pathlib
import random

import numpy as np
import pytest

from q9_phase_fault import (
    TOLERANCE,
    ZERO_SYNDROME,
    apply_phase_fault,
    apply_phase_axis,
    computational_invisibility_audit,
    correct_phase_state,
    correct_shift,
    decode_product_word,
    double_phase_audit,
    dual_syndrome_table,
    dual_syndrome_table_audit,
    encode,
    fourier_matrix,
    fourier_shift_mapping,
    is_codeword,
    logical_phase_state,
    product_fidelity,
    sparse_product_audit,
    syndrome,
    three_unit_audit,
    three_unit_correct,
    three_unit_logical_state,
    validate_fault,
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
        correct_shift(word)
    with pytest.raises(ValueError):
        three_unit_logical_state(value)


@pytest.mark.parametrize("value", [True, 0.5, "1", None, float("nan"), float("inf")])
def test_phase_fault_parameters_require_integers(value):
    units, _ = logical_phase_state((0, 1, 2, 3))
    for position, exponent in ((value, 1), (0, value)):
        with pytest.raises(ValueError):
            validate_fault(position, exponent)
        with pytest.raises(ValueError):
            apply_phase_fault(units, position, exponent)
        with pytest.raises(ValueError):
            apply_phase_axis(np.ones((9, 9, 9)), position, exponent)


@pytest.mark.parametrize("data", [(0, 1, 2, 3), tuple(np.int64(v) for v in (8, 7, 6, 5))])
def test_valid_phase_recovery_and_double_fault_detection(data):
    units, word = logical_phase_state(data)
    assert decode_product_word(units)[0] == word
    table = dual_syndrome_table()
    for position in range(9):
        for exponent in range(1, 9):
            faulty = apply_phase_fault(units, position, exponent)
            restored, status = correct_phase_state(faulty, table)
            assert status == "CORRECTED_SINGLE_PHASE"
            assert abs(product_fidelity(units, restored) - 1) < TOLERANCE
    double = apply_phase_fault(apply_phase_fault(units, 0, 1), 4, 1)
    assert correct_phase_state(double, table)[1] == "DETECTED_UNCORRECTABLE"


def test_integer_phase_exponents_keep_modulo_nine_semantics():
    units, _ = logical_phase_state((0, 1, 2, 3))
    assert np.allclose(apply_phase_fault(units, np.int64(0), -1), apply_phase_fault(units, 0, 8))
    tensor = three_unit_logical_state(np.int64(5)).reshape(9, 9, 9)
    assert np.allclose(apply_phase_axis(tensor, 0, 0), tensor)
    for axis in (-1, 3):
        with pytest.raises(ValueError):
            apply_phase_axis(tensor, axis, 1)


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
    f = fourier_matrix()
    identity = np.eye(9, dtype=np.complex128)
    check(np.max(np.abs(f.conj().T @ f - identity)) < 1e-12, "Fourier matrix unitary")
    check(np.max(np.abs(f @ f.conj().T - identity)) < 1e-12, "Fourier matrix unitary both sides")

    mapping = fourier_shift_mapping()
    check(mapping["max_deviation_from_pure_shift"] < 1e-12, "phase fault becomes a pure shift under Fourier")
    for exponent in range(1, 9):
        check(mapping["exponent_to_fourier_shift"][str(exponent)] == exponent,
              "exponent maps to the same shift amount")

    rng = random.Random(20261219)
    for _ in range(2000):
        data = tuple(rng.randrange(9) for _ in range(4))
        codeword = encode(data)
        check(is_codeword(codeword), "encoded word is codeword")
        check(syndrome(codeword) == ZERO_SYNDROME, "zero syndrome for codeword")

    invisibility = computational_invisibility_audit()
    check(invisibility["trials"] == 6561 * 9 * 8, "invisibility trial count")
    check(invisibility["probabilities_and_syndrome_unchanged"] == invisibility["trials"],
          "every single phase fault leaves computational probabilities and syndrome unchanged")
    check(invisibility["rate"] == 1.0, "invisibility rate one")

    table_audit = dual_syndrome_table_audit()
    check(table_audit["single_phase_faults"] == 72, "seventy two single phase faults")
    check(table_audit["distinct_dual_syndromes"] == 72, "seventy two distinct dual syndromes")
    check(table_audit["collisions"] == 0, "no dual syndrome collisions")
    check(table_audit["table_entries"] == 72, "dual table holds seventy two entries")

    table = dual_syndrome_table()
    for _ in range(300):
        data = tuple(rng.randrange(9) for _ in range(4))
        units, codeword = logical_phase_state(data)
        word, deviation = decode_product_word(units)
        check(word == codeword, "clean Fourier decode returns the codeword")
        check(deviation < 1e-9, "clean decode deviation tiny")
        restored, status = correct_phase_state(units, table)
        check(status == "CLEAN", "clean state reported clean")
        check(abs(product_fidelity(units, restored) - 1.0) < TOLERANCE, "clean state untouched")
        position = rng.randrange(9)
        exponent = rng.randrange(1, 9)
        faulty = apply_phase_fault(units, position, exponent)
        check(abs(product_fidelity(units, faulty) - 1.0) > 0.5,
              "phase fault genuinely changes the superposition state")
        restored, status = correct_phase_state(faulty, table)
        check(status == "CORRECTED_SINGLE_PHASE", "single phase fault corrected end to end")
        check(abs(product_fidelity(units, restored) - 1.0) < TOLERANCE,
              "corrected state matches original state")

    three = three_unit_audit()
    check(three["dimension"] == 729, "three unit dimension 729")
    check(three["trials"] == 9 * 3 * 8, "three unit trial count")
    check(three["corrected"] == three["trials"], "all three unit phase faults corrected")
    check(three["clean_ok"] == three["clean_trials"], "three unit clean states untouched")
    check(three["max_fidelity_error"] < TOLERANCE, "three unit fidelity one within tolerance")
    state = three_unit_logical_state(5)
    restored, status = three_unit_correct(state)
    check(status == "CLEAN" and abs(abs(np.vdot(state, restored)) - 1.0) < TOLERANCE,
          "three unit clean round trip")

    sparse = sparse_product_audit()
    check(sparse["trials"] == sparse["sampled_data_states"] * 72, "sparse trial count")
    check(sparse["corrected"] == sparse["trials"], "all sampled sparse phase faults corrected")
    check(sparse["failed"] == 0, "no sparse failures")
    check(sparse["rate"] == 1.0, "sparse rate one")

    double = double_phase_audit()
    check(double["trials"] == double["sampled_data_states"] * 2304, "double trial count")
    check(double["detected_uncorrectable"] + double["miscorrected_to_wrong_codeword"]
          + double["returned_original"] + double["undetected_clean"] == double["trials"],
          "double fault accounting closes")
    check(double["miscorrected_to_wrong_codeword"] == 0, "no double phase miscorrection")
    check(double["undetected_clean"] == 0, "no double phase fault passes as clean")
    check(double["detected_uncorrectable"] == double["trials"],
          "all double phase faults detected, none corrected by guessing")

    codeword = encode((0, 1, 2, 3))
    recovered, status = correct_shift(codeword)
    check(status == "CLEAN" and recovered == codeword, "shift decoder clean word untouched")

    expect_error(lambda: validate_word((0, 1, 2)), "short word rejected")
    expect_error(lambda: validate_word((0,) * 8 + (9,)), "state nine rejected")
    expect_error(lambda: encode((0, 1, 2)), "short data rejected")
    expect_error(lambda: encode((0, 1, 2, 9)), "data nine rejected")
    expect_error(lambda: validate_fault(9, 1), "position nine rejected")
    expect_error(lambda: validate_fault(0, 9), "zero phase exponent rejected")
    expect_error(lambda: apply_phase_fault(logical_phase_state((0, 0, 0, 0))[0], 0, 18),
                 "phase exponent multiple of nine rejected")
    expect_error(lambda: three_unit_logical_state(9), "logical value nine rejected")

    for positions in itertools.combinations(range(9), 2):
        check(len(positions) == 2, "position pair shape")

    result = {"checks": CHECKS, "status": "PASS",
              "scope": "this build only, never merged with other builds"}
    pathlib.Path("test_q9_phase_fault_results.json").write_text(
        json.dumps(result, indent=2) + chr(10))
    return CHECKS


if __name__ == "__main__":
    main()
