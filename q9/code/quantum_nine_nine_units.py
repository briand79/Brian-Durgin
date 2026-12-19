import numpy as np

UNITS = 9
STATES_PER_UNIT = 9
DIMENSION = STATES_PER_UNIT ** UNITS
DWAVE_QUBITS = 17
DWAVE_DIMENSION = 2 ** DWAVE_QUBITS
LAW_ORDER = (0, 1, 2, 4, 5, 6, 7, 8, 3)
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11

def coin_c9():
    j9 = np.ones((9, 9), dtype=np.complex128)
    i9 = np.eye(9, dtype=np.complex128)
    return (2.0 / 9.0) * j9 - i9

def basis_state(index):
    if index < 0 or index > 8:
        raise ValueError("index outside q0-q8")
    state = np.zeros(9, dtype=np.complex128)
    state[index] = 1.0
    return state

def normalize(state):
    vector = np.asarray(state, dtype=np.complex128)
    norm = np.linalg.norm(vector)
    if norm == 0.0 or not np.isfinite(norm):
        raise ValueError("state norm must be finite and nonzero")
    return vector / norm

def random_unit_state(rng):
    return normalize(rng.normal(size=9) + 1j * rng.normal(size=9))

def apply_coin_unit(state):
    return coin_c9() @ normalize(state)

def product_state_norm(unit_states):
    norm = 1.0
    for state in unit_states:
        norm *= float(np.linalg.norm(state))
    return norm

def apply_coin_all_units(unit_states):
    if len(unit_states) != UNITS:
        raise ValueError("exactly nine units required")
    return [apply_coin_unit(state) for state in unit_states]

def explicit_tensor_coin(units):
    if units < 1 or units > 3:
        raise ValueError("explicit tensor coin limited to one through three units")
    result = coin_c9()
    for _ in range(units - 1):
        result = np.kron(result, coin_c9())
    return result

def explicit_product_vector(unit_states):
    result = normalize(unit_states[0])
    for state in unit_states[1:]:
        result = np.kron(result, normalize(state))
    return result

def apply_coin_tensor(state_tensor):
    tensor = np.asarray(state_tensor, dtype=np.complex128)
    if tensor.shape != (9,) * UNITS:
        raise ValueError("state tensor shape must be nine axes of nine")
    coin = coin_c9()
    result = tensor
    for axis in range(UNITS):
        result = np.tensordot(coin, result, axes=([1], [axis]))
        result = np.moveaxis(result, 0, axis)
    return result

def low_rank_state_tensor(unit_states):
    if len(unit_states) != UNITS:
        raise ValueError("exactly nine units required")
    tensor = normalize(unit_states[0]).reshape((9,) + (1,) * 8)
    for axis in range(1, UNITS):
        shape = [1] * UNITS
        shape[axis] = 9
        tensor = tensor * normalize(unit_states[axis]).reshape(shape)
    return tensor

def measurement_probabilities(unit_state):
    probabilities = np.abs(normalize(unit_state)) ** 2
    return probabilities / probabilities.sum()

def sample_all_units(unit_states, rng):
    outcome = []
    for state in unit_states:
        probabilities = measurement_probabilities(state)
        outcome.append(int(rng.choice(9, p=probabilities)))
    return tuple(outcome)

def basis_outcome_count():
    count = 1
    for _ in range(UNITS):
        count *= STATES_PER_UNIT
    return count

def eight_laws_gate(law_violations, quorum_votes, signature_valid, replay, expired):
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
    }
