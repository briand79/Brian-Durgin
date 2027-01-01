import itertools
import json
import math
from numbers import Integral
import random
import time

import numpy as np

UNITS = 9
STATES = 9
ROWS = 3
COLS = 3
TOLERANCE = 1e-9
REFERENCE_DATA = (0, 1, 2, 3)
ZERO_SYNDROME = ((0, 0, 0), (0, 0, 0))


def _integer(value, name):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Integral):
        raise ValueError(name + " must be an integer")
    return int(value)


def omega():
    return np.exp(2j * np.pi / 9.0)


def fourier_matrix():
    w = omega()
    matrix = np.zeros((9, 9), dtype=np.complex128)
    for k in range(9):
        for v in range(9):
            matrix[k, v] = w ** ((k * v) % 9) / 3.0
    return matrix


def phase_table():
    w = omega()
    return [[w ** ((e * v) % 9) for v in range(9)] for e in range(9)]


def validate_word(word):
    values = tuple(word)
    if len(values) != UNITS:
        raise ValueError("exactly nine units required")
    values = tuple(_integer(v, "unit state") for v in values)
    for value in values:
        if value < 0 or value > 8:
            raise ValueError("unit state outside 0-8")
    return values


def encode(data4):
    data = tuple(data4)
    if len(data) != 4:
        raise ValueError("exactly four data symbols required")
    data = tuple(_integer(v, "data symbol") for v in data)
    for value in data:
        if value < 0 or value > 8:
            raise ValueError("data symbol outside 0-8")
    grid = [[0] * COLS for _ in range(ROWS)]
    grid[0][0], grid[0][1] = data[0], data[1]
    grid[1][0], grid[1][1] = data[2], data[3]
    for r in range(2):
        grid[r][2] = (-grid[r][0] - grid[r][1]) % 9
    for c in range(COLS):
        grid[2][c] = (-grid[0][c] - grid[1][c]) % 9
    return tuple(grid[r][c] for r in range(ROWS) for c in range(COLS))


def syndrome(word):
    values = validate_word(word)
    grid = [values[r * COLS:(r + 1) * COLS] for r in range(ROWS)]
    row_sums = tuple(sum(grid[r]) % 9 for r in range(ROWS))
    col_sums = tuple(sum(grid[r][c] for r in range(ROWS)) % 9 for c in range(COLS))
    return row_sums, col_sums


def is_codeword(word):
    return syndrome(word) == ZERO_SYNDROME


def correct_shift(word):
    values = list(validate_word(word))
    row_sums, col_sums = syndrome(values)
    bad_rows = [r for r in range(ROWS) if row_sums[r] != 0]
    bad_cols = [c for c in range(COLS) if col_sums[c] != 0]
    if not bad_rows and not bad_cols:
        return tuple(values), "CLEAN"
    if len(bad_rows) == 1 and len(bad_cols) == 1:
        r, c = bad_rows[0], bad_cols[0]
        if row_sums[r] == col_sums[c]:
            values[r * COLS + c] = (values[r * COLS + c] - row_sums[r]) % 9
            if is_codeword(values):
                return tuple(values), "CORRECTED_SINGLE"
    return tuple(values), "DETECTED_UNCORRECTABLE"


def validate_fault(position, exponent):
    position = _integer(position, "position")
    exponent = _integer(exponent, "phase exponent")
    if position < 0 or position > 8:
        raise ValueError("position outside 0-8")
    if exponent % 9 == 0:
        raise ValueError("phase exponent must be nonzero mod 9")


def logical_phase_state(data4):
    codeword = encode(data4)
    f = fourier_matrix()
    units = [np.array(f[:, codeword[p]], dtype=np.complex128) for p in range(UNITS)]
    return units, codeword


def apply_phase_fault(units, position, exponent):
    validate_fault(position, exponent)
    table = phase_table()
    result = [np.array(u, dtype=np.complex128) for u in units]
    multipliers = np.array(table[exponent % 9], dtype=np.complex128)
    result[position] = result[position] * multipliers
    return result


def decode_unit_digit(amplitudes):
    f = fourier_matrix()
    decoded = f.conj().T @ np.asarray(amplitudes, dtype=np.complex128)
    digit = int(np.argmax(np.abs(decoded)))
    target = np.zeros(9, dtype=np.complex128)
    target[digit] = 1.0
    deviation = float(np.max(np.abs(decoded - target)))
    return digit, deviation, decoded


def decode_product_word(units):
    digits = []
    worst = 0.0
    for p in range(UNITS):
        digit, deviation, _ = decode_unit_digit(units[p])
        digits.append(digit)
        worst = max(worst, deviation)
    return tuple(digits), worst


def dual_syndrome_table():
    table = {}
    base_units, codeword = logical_phase_state(REFERENCE_DATA)
    for position in range(UNITS):
        for exponent in range(1, 9):
            faulty = apply_phase_fault(base_units, position, exponent)
            digit, _, _ = decode_unit_digit(faulty[position])
            word = list(codeword)
            word[position] = digit
            key = syndrome(tuple(word))
            table[key] = (position, (codeword[position] - digit) % 9)
    return table


def correct_phase_state(units, table=None):
    if table is None:
        table = dual_syndrome_table()
    f = fourier_matrix()
    word, _ = decode_product_word(units)
    key = syndrome(word)
    if key == ZERO_SYNDROME:
        return [np.array(u, dtype=np.complex128) for u in units], "CLEAN"
    if key not in table:
        return [np.array(u, dtype=np.complex128) for u in units], "DETECTED_UNCORRECTABLE"
    position, correction = table[key]
    _, _, decoded = decode_unit_digit(units[position])
    shifted = np.roll(decoded, correction)
    result = [np.array(u, dtype=np.complex128) for u in units]
    result[position] = f @ shifted
    return result, "CORRECTED_SINGLE_PHASE"


def product_fidelity(first, second):
    total = 1.0 + 0.0j
    for p in range(UNITS):
        total *= np.vdot(first[p], second[p])
    return float(abs(total))


def fourier_shift_mapping():
    f = fourier_matrix()
    fd = f.conj().T
    table = phase_table()
    mapping = {}
    worst = 0.0
    for exponent in range(1, 9):
        z = np.diag(np.array(table[exponent], dtype=np.complex128))
        conjugated = fd @ z @ f
        column = conjugated[:, 0]
        shift = int(np.argmax(np.abs(column)))
        target = np.zeros(9, dtype=np.complex128)
        target[shift] = 1.0
        worst = max(worst, float(np.max(np.abs(column - target))))
        mapping[str(exponent)] = shift
    return {"exponent_to_fourier_shift": mapping,
            "max_deviation_from_pure_shift": worst}


def computational_invisibility_audit():
    table = phase_table()
    total = 0
    unchanged = 0
    for data in itertools.product(range(9), repeat=4):
        codeword = encode(data)
        base_syndrome = syndrome(codeword)
        for position in range(UNITS):
            value = codeword[position]
            for exponent in range(1, 9):
                phase = table[exponent][value]
                probability = float(abs(phase) ** 2)
                total += 1
                if abs(probability - 1.0) < 1e-12 and base_syndrome == ZERO_SYNDROME:
                    unchanged += 1
    return {"codewords": 6561, "positions": UNITS, "exponents": 8,
            "trials": total, "probabilities_and_syndrome_unchanged": unchanged,
            "rate": unchanged / total}


def dual_syndrome_table_audit():
    table = dual_syndrome_table()
    base_units, codeword = logical_phase_state(REFERENCE_DATA)
    seen = {}
    collisions = 0
    for position in range(UNITS):
        for exponent in range(1, 9):
            faulty = apply_phase_fault(base_units, position, exponent)
            digit, _, _ = decode_unit_digit(faulty[position])
            word = list(codeword)
            word[position] = digit
            key = syndrome(tuple(word))
            label = (position, exponent)
            if key in seen and seen[key] != label:
                collisions += 1
            seen[key] = label
    return {"single_phase_faults": 72, "distinct_dual_syndromes": len(seen),
            "collisions": collisions, "table_entries": len(table),
            "all_distinct": len(seen) == 72 and collisions == 0}


def apply_matrix_axis(tensor, matrix, axis):
    moved = np.moveaxis(tensor, axis, 0)
    shape = moved.shape
    flat = moved.reshape(9, -1)
    applied = matrix @ flat
    return np.moveaxis(applied.reshape(shape), 0, axis)


def apply_phase_axis(tensor, axis, exponent):
    axis = _integer(axis, "axis")
    exponent = _integer(exponent, "phase exponent")
    if not 0 <= axis < 3:
        raise ValueError("axis outside 0-2")
    table = phase_table()
    multipliers = np.array(table[exponent % 9], dtype=np.complex128)
    shape = [1, 1, 1]
    shape[axis] = 9
    return tensor * multipliers.reshape(shape)


def three_unit_logical_state(value):
    value = _integer(value, "logical value")
    if value < 0 or value > 8:
        raise ValueError("logical value outside 0-8")
    f = fourier_matrix()
    return np.kron(np.kron(f[:, value], f[:, value]), f[:, value])


def three_unit_correct(state):
    f = fourier_matrix()
    fd = f.conj().T
    tensor = np.array(state, dtype=np.complex128).reshape(9, 9, 9)
    decoded = tensor
    for axis in range(3):
        decoded = apply_matrix_axis(decoded, fd, axis)
    index = int(np.argmax(np.abs(decoded)))
    digits = tuple(int(d) for d in np.unravel_index(index, (9, 9, 9)))
    status = "CLEAN"
    if digits[0] == digits[1] == digits[2]:
        status = "CLEAN"
    elif digits[0] == digits[1]:
        position, shift = 2, (digits[2] - digits[0]) % 9
        decoded = np.roll(decoded, -shift, axis=position)
        status = "CORRECTED_SINGLE_PHASE"
    elif digits[0] == digits[2]:
        position, shift = 1, (digits[1] - digits[0]) % 9
        decoded = np.roll(decoded, -shift, axis=position)
        status = "CORRECTED_SINGLE_PHASE"
    elif digits[1] == digits[2]:
        position, shift = 0, (digits[0] - digits[1]) % 9
        decoded = np.roll(decoded, -shift, axis=position)
        status = "CORRECTED_SINGLE_PHASE"
    else:
        return np.array(state, dtype=np.complex128), "DETECTED_UNCORRECTABLE"
    restored = decoded
    for axis in range(3):
        restored = apply_matrix_axis(restored, f, axis)
    return restored.reshape(729), status


def three_unit_audit():
    total = 0
    corrected = 0
    clean_total = 0
    clean_ok = 0
    worst_error = 0.0
    for value in range(9):
        original = three_unit_logical_state(value)
        restored, status = three_unit_correct(original)
        clean_total += 1
        fidelity = float(abs(np.vdot(original, restored)))
        worst_error = max(worst_error, abs(1.0 - fidelity))
        if status == "CLEAN" and abs(fidelity - 1.0) < TOLERANCE:
            clean_ok += 1
        for position in range(3):
            for exponent in range(1, 9):
                tensor = original.reshape(9, 9, 9)
                faulty = apply_phase_axis(tensor, position, exponent).reshape(729)
                restored, status = three_unit_correct(faulty)
                fidelity = float(abs(np.vdot(original, restored)))
                worst_error = max(worst_error, abs(1.0 - fidelity))
                total += 1
                if status == "CORRECTED_SINGLE_PHASE" and abs(fidelity - 1.0) < TOLERANCE:
                    corrected += 1
    return {"dimension": 729, "logical_values": 9, "positions": 3,
            "exponents": 8, "trials": total, "corrected": corrected,
            "clean_trials": clean_total, "clean_ok": clean_ok,
            "max_fidelity_error": worst_error,
            "rate": corrected / total}


def sparse_product_audit(sample_size=1024, seed=20261219):
    rng = random.Random(seed)
    table = dual_syndrome_table()
    f = fourier_matrix()
    total = 0
    corrected = 0
    failed = 0
    worst_error = 0.0
    for _ in range(sample_size):
        data = tuple(rng.randrange(9) for _ in range(4))
        units, codeword = logical_phase_state(data)
        clean_word, _ = decode_product_word(units)
        for position in range(UNITS):
            for exponent in range(1, 9):
                faulty = apply_phase_fault(units, position, exponent)
                digit, _, decoded_faulty = decode_unit_digit(faulty[position])
                word = list(clean_word)
                word[position] = digit
                key = syndrome(tuple(word))
                total += 1
                if key not in table:
                    failed += 1
                    continue
                target_position, correction = table[key]
                if target_position == position:
                    decoded_target = decoded_faulty
                else:
                    _, _, decoded_target = decode_unit_digit(faulty[target_position])
                fixed_word = list(word)
                fixed_word[target_position] = (fixed_word[target_position] + correction) % 9
                fixed_unit = f @ np.roll(decoded_target, correction)
                overlap = float(abs(np.vdot(units[target_position], fixed_unit)))
                worst_error = max(worst_error, abs(1.0 - overlap))
                if tuple(fixed_word) == codeword and abs(overlap - 1.0) < TOLERANCE:
                    corrected += 1
                else:
                    failed += 1
    return {"sampled_data_states": sample_size, "seed": seed,
            "faults_per_state": 72, "trials": total, "corrected": corrected,
            "failed": failed, "max_unit_fidelity_error": worst_error,
            "rate": corrected / total,
            "sampling_note": "seeded sample of data states, every single phase fault per sampled state"}


def double_phase_audit(sample_size=16, seed=20261219):
    rng = random.Random(seed)
    table = dual_syndrome_table()
    total = 0
    detected = 0
    miscorrected = 0
    returned_original = 0
    undetected_clean = 0
    for _ in range(sample_size):
        data = tuple(rng.randrange(9) for _ in range(4))
        units, codeword = logical_phase_state(data)
        clean_word, _ = decode_product_word(units)
        for first, second in itertools.combinations(range(UNITS), 2):
            for exp_first in range(1, 9):
                for exp_second in range(1, 9):
                    faulty = apply_phase_fault(units, first, exp_first)
                    faulty = apply_phase_fault(faulty, second, exp_second)
                    word = list(clean_word)
                    for position in (first, second):
                        digit, _, _ = decode_unit_digit(faulty[position])
                        word[position] = digit
                    key = syndrome(tuple(word))
                    total += 1
                    if key == ZERO_SYNDROME:
                        undetected_clean += 1
                    elif key in table:
                        target_position, correction = table[key]
                        fixed = list(word)
                        fixed[target_position] = (fixed[target_position] + correction) % 9
                        if tuple(fixed) == codeword:
                            returned_original += 1
                        else:
                            miscorrected += 1
                    else:
                        detected += 1
    return {"sampled_data_states": sample_size, "seed": seed,
            "fault_pairs_per_state": 2304, "trials": total,
            "detected_uncorrectable": detected,
            "miscorrected_to_wrong_codeword": miscorrected,
            "returned_original": returned_original,
            "undetected_clean": undetected_clean,
            "detected_rate": detected / total}


def scaling_note():
    dimension = STATES ** UNITS
    return {"full_state_dimension": dimension,
            "full_state_complex128_bytes": dimension * 16,
            "sparse_product_amplitudes_stored": UNITS * STATES,
            "three_unit_block_dimension": STATES ** 3}


def full_report():
    started = time.time()
    report = {
        "system": "Quantum Nine Prime nine separate nine-state units",
        "layer": "phase fault correction by Fourier dual decoding",
        "status": "paper_and_simulation_only_quantum_simulation_only_no_physical_qubit_or_chip_fabrication_next_not_done",
        "authorship": "designs by Brian Durgin, code written by Muse under his orders",
        "omega": "exp(2 pi i / 9)",
        "fourier_shift_mapping": fourier_shift_mapping(),
        "computational_invisibility": computational_invisibility_audit(),
        "dual_syndrome_table": dual_syndrome_table_audit(),
        "three_unit_state_vector": three_unit_audit(),
        "sparse_product_code": sparse_product_audit(),
        "double_phase_faults": double_phase_audit(),
        "scaling": scaling_note(),
        "limits": [
            "a phase fault on one computational basis codeword is only a global phase, so it can do no harm there and needs no correction there",
            "correction is demonstrated on Fourier encoded superposition states, where a phase fault changes relative phases and does real harm",
            "the nine unit simulation stores product states as nine unit vectors of nine amplitudes, not as a full 9 to the 9 state vector, which is never allocated",
            "the three unit repetition sub-block is simulated with a full 729 dimensional state vector",
            "single phase faults are corrected, double phase faults are detected and not corrected at the measured rates, and no claim is made for triple phase faults",
            "arithmetic is mod 9, a composite ring, and the decoder uses syndrome values directly with no division by 3 or 6",
            "paper and simulation only, quantum simulation only, no physical qubit, chip, QKD or QRNG is claimed, fabrication is next and not done",
        ],
        "elapsed_seconds": round(time.time() - started, 3),
    }
    return report


if __name__ == "__main__":
    full_report()
