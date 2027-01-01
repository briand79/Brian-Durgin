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
DIMENSION = STATES ** UNITS
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11
LAW_ORDER = (0, 1, 2, 4, 5, 6, 7, 8, 3)


def _integer(value, name):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Integral):
        raise ValueError(name + " must be an integer")
    return int(value)


def coin_c9():
    j9 = np.ones((9, 9), dtype=np.complex128)
    i9 = np.eye(9, dtype=np.complex128)
    return (2.0 / 9.0) * j9 - i9


def state_count_by_combinatorics():
    count = 1
    for _ in range(UNITS):
        count *= STATES
    log10_count = UNITS * math.log10(STATES)
    return {"units": UNITS, "states_per_unit": STATES, "dimension": count,
            "log10_dimension": log10_count,
            "matches_closed_form": count == DIMENSION}


def validate_word(word):
    values = tuple(word)
    if len(values) != UNITS:
        raise ValueError("exactly nine units required")
    values = tuple(_integer(v, "unit state") for v in values)
    for value in values:
        if value < 0 or value > 8:
            raise ValueError("unit state outside q0-q8")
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


def decode_data(word):
    values = validate_word(word)
    return (values[0], values[1], values[3], values[4])


def syndrome(word):
    values = validate_word(word)
    grid = [values[r * COLS:(r + 1) * COLS] for r in range(ROWS)]
    row_sums = tuple(sum(grid[r]) % 9 for r in range(ROWS))
    col_sums = tuple(sum(grid[r][c] for r in range(ROWS)) % 9 for c in range(COLS))
    return row_sums, col_sums


def is_codeword(word):
    row_sums, col_sums = syndrome(word)
    return all(s == 0 for s in row_sums) and all(s == 0 for s in col_sums)


def correct(word):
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


def inject_shift(word, position, magnitude):
    values = list(validate_word(word))
    position = _integer(position, "position")
    magnitude = _integer(magnitude, "shift magnitude")
    if position < 0 or position > 8:
        raise ValueError("position outside 0-8")
    if magnitude % 9 == 0:
        raise ValueError("shift magnitude must be nonzero mod 9")
    values[position] = (values[position] + magnitude) % 9
    return tuple(values)


def inject_faults(word, faults):
    result = validate_word(word)
    for position, magnitude in faults:
        result = inject_shift(result, position, magnitude)
    return result


def recover_erasures(word, erased_positions):
    values = list(word)
    if len(values) != UNITS:
        raise ValueError("exactly nine units required")
    erased = set()
    for position in erased_positions:
        position = _integer(position, "position")
        if position < 0 or position > 8:
            raise ValueError("position outside 0-8")
        erased.add(position)
    for position in range(UNITS):
        if position in erased:
            values[position] = None
        else:
            values[position] = _integer(values[position], "unit state")
            if not 0 <= values[position] < STATES:
                raise ValueError("unit state outside q0-q8")
    progress = True
    while progress and erased:
        progress = False
        for r in range(ROWS):
            cells = [r * COLS + c for c in range(COLS)]
            missing = [p for p in cells if values[p] is None]
            if len(missing) == 1:
                known = sum(values[p] for p in cells if values[p] is not None)
                values[missing[0]] = (-known) % 9
                erased.discard(missing[0])
                progress = True
        for c in range(COLS):
            cells = [r * COLS + c for r in range(ROWS)]
            missing = [p for p in cells if values[p] is None]
            if len(missing) == 1:
                known = sum(values[p] for p in cells if values[p] is not None)
                values[missing[0]] = (-known) % 9
                erased.discard(missing[0])
                progress = True
    if erased:
        return None, "ERASURE_UNRECOVERABLE"
    recovered = tuple(values)
    if not is_codeword(recovered):
        return None, "ERASURE_INCONSISTENT"
    return recovered, "ERASURE_RECOVERED"


def sum_mod9_gate():
    gate = np.zeros((81, 81), dtype=np.complex128)
    for a in range(9):
        for b in range(9):
            gate[a * 9 + (a + b) % 9, a * 9 + b] = 1.0
    return gate


def sum_mod9_entanglement():
    gate = sum_mod9_gate()
    identity = np.eye(81, dtype=np.complex128)
    unitarity_error = float(np.max(np.abs(gate.conj().T @ gate - identity)))
    uniform = np.ones(9, dtype=np.complex128) / 3.0
    zero = np.zeros(9, dtype=np.complex128)
    zero[0] = 1.0
    product = np.kron(uniform, zero)
    entangled = gate @ product
    matrix = entangled.reshape(9, 9)
    singular = np.linalg.svd(matrix, compute_uv=False)
    schmidt = sorted((float(s) for s in singular if s > 1e-12), reverse=True)
    probabilities = np.array([s * s for s in schmidt])
    entropy = float(-np.sum(probabilities * np.log2(probabilities)))
    return {"unitarity_error": unitarity_error,
            "schmidt_rank": len(schmidt),
            "schmidt_coefficients": schmidt,
            "entanglement_entropy_bits": entropy,
            "max_entropy_bits": math.log2(9)}


def phase_fault(word, position, exponent):
    values = validate_word(word)
    position = _integer(position, "position")
    exponent = _integer(exponent, "phase exponent") % STATES
    if position < 0 or position > 8:
        raise ValueError("position outside 0-8")
    omega = np.exp(2j * np.pi / 9.0)
    phases = [1.0 + 0j] * UNITS
    phases[position] = omega ** (exponent * values[position])
    return tuple(phases)


def exhaustive_single_fault_audit():
    total = 0
    corrected = 0
    for data in itertools.product(range(9), repeat=4):
        codeword = encode(data)
        for position in range(UNITS):
            for magnitude in range(1, 9):
                faulty = inject_shift(codeword, position, magnitude)
                recovered, status = correct(faulty)
                total += 1
                if status == "CORRECTED_SINGLE" and recovered == codeword:
                    corrected += 1
    return {"trials": total, "corrected": corrected,
            "rate": corrected / total}


def exhaustive_double_fault_audit(sample_data=(0, 1, 2, 3)):
    codeword = encode(sample_data)
    total = 0
    detected = 0
    miscorrected = 0
    undetected = 0
    for first, second in itertools.combinations(range(UNITS), 2):
        for mag_first in range(1, 9):
            for mag_second in range(1, 9):
                faulty = inject_faults(codeword, [(first, mag_first), (second, mag_second)])
                recovered, status = correct(faulty)
                total += 1
                if status == "DETECTED_UNCORRECTABLE":
                    detected += 1
                elif recovered == codeword:
                    undetected += 1
                else:
                    miscorrected += 1
    return {"trials": total, "detected_uncorrectable": detected,
            "miscorrected_to_wrong_codeword": miscorrected,
            "returned_original": undetected,
            "detected_rate": detected / total}


def exhaustive_triple_fault_audit(sample_data=(0, 1, 2, 3)):
    codeword = encode(sample_data)
    total = 0
    detected = 0
    silent_wrong = 0
    for positions in itertools.combinations(range(UNITS), 3):
        for magnitudes in itertools.product(range(1, 9), repeat=3):
            faulty = inject_faults(codeword, list(zip(positions, magnitudes)))
            recovered, status = correct(faulty)
            total += 1
            if status == "DETECTED_UNCORRECTABLE":
                detected += 1
            elif recovered != codeword:
                silent_wrong += 1
    return {"trials": total, "detected_uncorrectable": detected,
            "silent_wrong": silent_wrong,
            "detected_rate": detected / total}


def erasure_audit():
    rng = random.Random(20261219)
    results = {}
    for count in range(0, 10):
        total = 0
        recovered_count = 0
        for positions in itertools.combinations(range(UNITS), count):
            data = tuple(rng.randrange(9) for _ in range(4))
            codeword = encode(data)
            recovered, status = recover_erasures(codeword, positions)
            total += 1
            if status == "ERASURE_RECOVERED" and recovered == codeword:
                recovered_count += 1
        results[str(count)] = {"patterns": total, "recovered": recovered_count,
                               "rate": recovered_count / total}
    return results


def minimum_distance_audit():
    smallest = UNITS + 1
    codewords = 0
    for data in itertools.product(range(9), repeat=4):
        codeword = encode(data)
        codewords += 1
        weight = sum(1 for v in codeword if v != 0)
        if weight > 0 and weight < smallest:
            smallest = weight
    return {"codewords": codewords, "minimum_distance": smallest,
            "data_symbols": 4, "check_symbols": 5,
            "rate": 4.0 / 9.0}


def analytic_logical_failure(probability):
    p = probability
    clean = (1.0 - p) ** 9
    single = 9 * p * (1.0 - p) ** 8
    return 1.0 - clean - single


def seeded_recovery_sweep(trials=20000, seed=20261219):
    rng = random.Random(seed)
    sweep = []
    for probability in (0.001, 0.003, 0.01, 0.03, 0.1, 0.2):
        clean = 0
        corrected = 0
        detected = 0
        silent_wrong = 0
        for _ in range(trials):
            data = tuple(rng.randrange(9) for _ in range(4))
            codeword = encode(data)
            faulty = list(codeword)
            for position in range(UNITS):
                if rng.random() < probability:
                    faulty[position] = (faulty[position] + rng.randrange(1, 9)) % 9
            recovered, status = correct(tuple(faulty))
            if status == "CLEAN" and recovered == codeword:
                clean += 1
            elif status == "CORRECTED_SINGLE" and recovered == codeword:
                corrected += 1
            elif status == "DETECTED_UNCORRECTABLE":
                detected += 1
            else:
                silent_wrong += 1
        measured_failure = (detected + silent_wrong) / trials
        sweep.append({"physical_shift_probability_per_unit": probability,
                      "trials": trials, "clean": clean, "corrected": corrected,
                      "detected_uncorrectable": detected,
                      "silent_wrong": silent_wrong,
                      "measured_logical_failure_rate": measured_failure,
                      "analytic_upper_bound_two_or_more_faults":
                          analytic_logical_failure(probability)})
    return sweep


def correlated_burst_audit():
    rng = random.Random(20261219)
    outcomes = {}
    for name, positions in (("one_row", (0, 1, 2)), ("one_column", (0, 3, 6)),
                            ("diagonal", (0, 4, 8)), ("two_rows", (0, 1, 2, 3, 4, 5))):
        detected = 0
        silent_wrong = 0
        trials = 5000
        for _ in range(trials):
            data = tuple(rng.randrange(9) for _ in range(4))
            codeword = encode(data)
            faults = [(p, rng.randrange(1, 9)) for p in positions]
            faulty = inject_faults(codeword, faults)
            recovered, status = correct(faulty)
            if status == "DETECTED_UNCORRECTABLE":
                detected += 1
            elif recovered != codeword:
                silent_wrong += 1
        outcomes[name] = {"trials": trials, "detected": detected,
                          "silent_wrong": silent_wrong}
    return outcomes


def stuck_at_audit():
    total = 0
    corrected = 0
    detected = 0
    for data in itertools.product(range(9), repeat=4):
        codeword = encode(data)
        for position in range(UNITS):
            for stuck_value in range(9):
                faulty = list(codeword)
                faulty[position] = stuck_value
                recovered, status = correct(tuple(faulty))
                total += 1
                if recovered == codeword and status in ("CLEAN", "CORRECTED_SINGLE"):
                    corrected += 1
                elif status == "DETECTED_UNCORRECTABLE":
                    detected += 1
    return {"trials": total, "recovered_original": corrected,
            "detected_uncorrectable": detected}


def galactus_proposal_gate(proposal, operator_chip_present, operator_approved,
                           law_violations, quorum_votes, signature_valid,
                           replay, expired):
    if proposal not in ("RECOVER", "HOLD", "ZEROIZE_REQUEST"):
        return "REJECTED_UNKNOWN_PROPOSAL"
    if not operator_chip_present:
        return "HOLD_NO_OPERATOR_CHIP"
    if not signature_valid:
        return "HOLD_UNSIGNED"
    if replay:
        return "HOLD_REPLAY"
    if expired:
        return "HOLD_EXPIRED"
    if quorum_votes < QUORUM_REQUIRED or quorum_votes > QUORUM_TOTAL:
        return "HOLD_QUORUM"
    for law in LAW_ORDER:
        if law in law_violations:
            return "DENIED_LAW_" + str(law)
    if not operator_approved:
        return "PROPOSAL_ONLY_AWAITING_OPERATOR"
    return "OPERATOR_APPROVED_EXECUTION_PERMITTED"


def scaling_table():
    rows = []
    for units in (1, 2, 3, 6, 9):
        dimension = STATES ** units
        rows.append({"units": units, "dimension": dimension,
                     "complex128_state_vector_bytes": dimension * 16})
    return rows


def full_report():
    started = time.time()
    report = {
        "system": "Quantum Nine Prime nine separate nine-state units",
        "layer": "fault injection and QEC recovery across nine units",
        "status": "simulation_and_paper_only_fabrication_next",
        "coin": "C9=(2/9)J9-I9",
        "state_count": state_count_by_combinatorics(),
        "code": minimum_distance_audit(),
        "single_fault_exhaustive": exhaustive_single_fault_audit(),
        "double_fault_exhaustive": exhaustive_double_fault_audit(),
        "triple_fault_exhaustive": exhaustive_triple_fault_audit(),
        "erasure_patterns": erasure_audit(),
        "stuck_at_exhaustive": stuck_at_audit(),
        "sum_mod9_entangling": sum_mod9_entanglement(),
        "seeded_recovery_sweep": seeded_recovery_sweep(),
        "correlated_bursts": correlated_burst_audit(),
        "scaling": scaling_table(),
        "phase_fault_limit": "computational-basis product code corrects shift faults; phase faults are not corrected by this layer and remain an open next layer",
        "elapsed_seconds": round(time.time() - started, 3),
    }
    return report


if __name__ == "__main__":
    print(json.dumps(full_report(), indent=2))
