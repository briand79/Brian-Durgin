import math
from numbers import Integral

import numpy as np

UNITS = 9
STATES_PER_UNIT = 9
DIMENSION = STATES_PER_UNIT ** UNITS
DWAVE_QUBITS = 17
DWAVE_DIMENSION = 2 ** DWAVE_QUBITS
LAW_ORDER = (0, 1, 2, 4, 5, 6, 7, 8, 3)
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11
MAX_DENSE_BYTES = 64 * 1024 * 1024


def _integer(value, name, minimum, maximum):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Integral):
        raise ValueError(name + " must be an integer")
    if not minimum <= value <= maximum:
        raise ValueError(name + " out of range")
    return int(value)


def _dense_budget(elements, buffers=1):
    required = elements * np.dtype(np.complex128).itemsize * buffers
    if required > MAX_DENSE_BYTES:
        raise ValueError("dense operation exceeds 64 MiB budget; use factorized unit states")


def _unit_states(unit_states):
    states = list(unit_states)
    if len(states) != UNITS:
        raise ValueError("exactly nine units required")
    return [normalize(state) for state in states]

def coin_c9():
    j9 = np.ones((9, 9), dtype=np.complex128)
    i9 = np.eye(9, dtype=np.complex128)
    return (2.0 / 9.0) * j9 - i9

def basis_state(index):
    index = _integer(index, "basis index", 0, 8)
    state = np.zeros(9, dtype=np.complex128)
    state[index] = 1.0
    return state

def _scaled_state(state):
    vector = np.asarray(state)
    if vector.shape != (STATES_PER_UNIT,):
        raise ValueError("unit state must have exactly nine amplitudes")
    if vector.dtype.kind not in "iufc" or not np.all(np.isfinite(vector)):
        raise ValueError("unit amplitudes must be finite numeric values")
    try:
        with np.errstate(over="raise", invalid="raise"):
            vector = vector.astype(np.complex128)
    except FloatingPointError as exc:
        raise ValueError("unit amplitudes must be representable as complex128") from exc
    scale = max(np.max(np.abs(vector.real)), np.max(np.abs(vector.imag)))
    if scale == 0.0:
        raise ValueError("state norm must be nonzero")
    scaled = vector.real / scale + 1j * (vector.imag / scale)
    return scaled, float(scale)

def normalize(state):
    scaled, _ = _scaled_state(state)
    return scaled / np.linalg.norm(scaled)

def random_unit_state(rng):
    return normalize(rng.normal(size=9) + 1j * rng.normal(size=9))

def apply_coin_unit(state):
    return coin_c9() @ normalize(state)

def product_state_norm(unit_states):
    states = list(unit_states)
    if len(states) != UNITS:
        raise ValueError("exactly nine units required")
    log_norms = []
    for state in states:
        scaled, scale = _scaled_state(state)
        log_norms.append(math.log(scale) + math.log(float(np.linalg.norm(scaled))))
    try:
        norm = math.exp(math.fsum(log_norms))
    except OverflowError as exc:
        raise ValueError("product state norm is not representable") from exc
    if norm == 0.0:
        raise ValueError("product state norm is not representable")
    return norm

def apply_coin_all_units(unit_states):
    return [coin_c9() @ state for state in _unit_states(unit_states)]

def explicit_tensor_coin(units):
    units = _integer(units, "explicit tensor units", 1, 3)
    _dense_budget((STATES_PER_UNIT ** units) ** 2, buffers=2)
    result = coin_c9()
    for _ in range(units - 1):
        result = np.kron(result, coin_c9())
    return result

def explicit_product_vector(unit_states):
    states = list(unit_states)
    if not 1 <= len(states) <= UNITS:
        raise ValueError("one through nine unit states required")
    _dense_budget(STATES_PER_UNIT ** len(states), buffers=2)
    states = [normalize(state) for state in states]
    result = states[0]
    for state in states[1:]:
        result = np.kron(result, state)
    return result

def apply_coin_tensor(state_tensor):
    shape = np.shape(state_tensor)
    if not 1 <= len(shape) <= UNITS or shape != (STATES_PER_UNIT,) * len(shape):
        raise ValueError("state tensor must have one through nine axes of nine")
    _dense_budget(STATES_PER_UNIT ** len(shape), buffers=3)
    tensor = np.asarray(state_tensor)
    if tensor.dtype.kind not in "iufc" or not np.all(np.isfinite(tensor)):
        raise ValueError("tensor amplitudes must be finite numeric values")
    try:
        with np.errstate(over="raise", invalid="raise"):
            tensor = tensor.astype(np.complex128)
    except FloatingPointError as exc:
        raise ValueError("tensor amplitudes must be representable as complex128") from exc
    if not np.any(tensor):
        raise ValueError("state tensor must be nonzero")
    coin = coin_c9()
    result = tensor
    for axis in range(len(shape)):
        result = np.tensordot(coin, result, axes=([1], [axis]))
        result = np.moveaxis(result, 0, axis)
        if not np.all(np.isfinite(result)):
            raise ValueError("coin tensor result is not finite; scale the input amplitudes")
    return result

def low_rank_state_tensor(unit_states):
    states = _unit_states(unit_states)
    _dense_budget(DIMENSION, buffers=2)
    return explicit_product_vector(states).reshape((STATES_PER_UNIT,) * UNITS)

def measurement_probabilities(unit_state):
    probabilities = np.abs(normalize(unit_state)) ** 2
    return probabilities / probabilities.sum()

def sample_all_units(unit_states, rng):
    outcome = []
    for state in _unit_states(unit_states):
        probabilities = measurement_probabilities(state)
        outcome.append(int(rng.choice(9, p=probabilities)))
    return tuple(outcome)

def basis_outcome_count():
    count = 1
    for _ in range(UNITS):
        count *= STATES_PER_UNIT
    return count

def eight_laws_gate(law_violations, quorum_votes, signature_valid, replay, expired):
    quorum_votes = _integer(quorum_votes, "quorum votes", 0, QUORUM_TOTAL)
    if any(not isinstance(flag, (bool, np.bool_)) for flag in (signature_valid, replay, expired)):
        raise ValueError("signature, replay and expired flags must be boolean")
    laws = {_integer(law, "law", 0, 8) for law in law_violations}
    if not signature_valid:
        return "HOLD_UNSIGNED"
    if replay:
        return "HOLD_REPLAY"
    if expired:
        return "HOLD_EXPIRED"
    if quorum_votes < QUORUM_REQUIRED or quorum_votes > QUORUM_TOTAL:
        return "HOLD_QUORUM"
    for law in LAW_ORDER:
        if law in laws:
            return "DENIED_LAW_" + str(law)
    return "ALLOWED"

def comparison():
    return {
        "brian_units": UNITS,
        "brian_states_per_unit": STATES_PER_UNIT,
        "brian_dimension": DIMENSION,
        "dwave_qubits": DWAVE_QUBITS,
        "dwave_states_per_qubit": 2,
        "dwave_dimension": DWAVE_DIMENSION,
        "dimension_ratio": DIMENSION / DWAVE_DIMENSION,
        "status": "simulation_only_fabrication_next",
        "comparison_scope": "mathematical basis counts only, not a hardware benchmark",
        "hardware_advantage_demonstrated": False,
        "representation": "factorized product of nine local states; no general entangled state",
    }
