import sys
import numpy as np
from quantum_nine_nine_units import DIMENSION, DWAVE_DIMENSION, apply_coin_all_units, basis_outcome_count, basis_state, coin_c9, comparison, eight_laws_gate, explicit_product_vector, explicit_tensor_coin, measurement_probabilities, product_state_norm, random_unit_state, sample_all_units

def close(a, b, tol=1e-10):
    return bool(np.max(np.abs(np.asarray(a) - np.asarray(b))) < tol)

def run_tests():
    checks = 0
    coin = coin_c9()
    assert coin.shape == (9, 9)
    checks += 1
    assert close(coin.conj().T @ coin, np.eye(9))
    checks += 1
    assert close(coin @ coin.conj().T, np.eye(9))
    checks += 1
    eigenvalues = np.sort(np.linalg.eigvalsh(coin))
    assert close(eigenvalues, np.array([-1.0] * 8 + [1.0]))
    checks += 1
    assert DIMENSION == 387420489
    checks += 1
    assert basis_outcome_count() == 387420489
    checks += 1
    assert DWAVE_DIMENSION == 131072
    checks += 1
    assert DIMENSION > DWAVE_DIMENSION
    checks += 1
    rng = np.random.default_rng(20261219)
    for units in range(1, 4):
        states = [random_unit_state(rng) for _ in range(units)]
        vector = explicit_product_vector(states)
        tensor_coin = explicit_tensor_coin(units)
        assert tensor_coin.shape == (9 ** units, 9 ** units)
        checks += 1
        assert close(tensor_coin.conj().T @ tensor_coin, np.eye(9 ** units), 1e-9)
        checks += 1
        evolved = tensor_coin @ vector
        assert abs(np.linalg.norm(evolved) - 1.0) < 1e-10
        checks += 1
        assert abs(float(np.sum(np.abs(evolved) ** 2)) - 1.0) < 1e-10
        checks += 1
        local = explicit_product_vector([coin @ state for state in states])
        assert close(evolved, local, 1e-10)
        checks += 1
    for trial in range(200):
        states = [random_unit_state(rng) for _ in range(9)]
        assert abs(product_state_norm(states) - 1.0) < 1e-12
        checks += 1
        evolved = apply_coin_all_units(states)
        assert abs(product_state_norm(evolved) - 1.0) < 1e-12
        checks += 1
        for state in evolved:
            probabilities = measurement_probabilities(state)
            assert abs(float(probabilities.sum()) - 1.0) < 1e-12
            assert bool(np.all(probabilities >= 0.0))
            checks += 2
    shape = (9,) * 9
    size = 1
    for axis_size in shape:
        size *= axis_size
    assert size == DIMENSION
    checks += 1
    states = [random_unit_state(rng) for _ in range(9)]
    for index in range(9):
        probabilities = measurement_probabilities(coin @ basis_state(index))
        assert close(np.sort(probabilities), np.array([4.0 / 81.0] * 8 + [49.0 / 81.0]))
        checks += 1
    for _ in range(1000):
        outcome = sample_all_units(states, rng)
        assert len(outcome) == 9
        assert all(0 <= value <= 8 for value in outcome)
        checks += 2
    assert eight_laws_gate(set(), 7, True, False, False) == "ALLOWED"
    checks += 1
    assert eight_laws_gate({3, 0}, 11, True, False, False) == "DENIED_LAW_0"
    checks += 1
    assert eight_laws_gate({3}, 11, True, False, False) == "DENIED_LAW_3"
    checks += 1
    assert eight_laws_gate(set(), 6, True, False, False) == "HOLD_QUORUM"
    checks += 1
    assert eight_laws_gate(set(), 11, False, False, False) == "HOLD_UNSIGNED"
    checks += 1
    assert eight_laws_gate(set(), 11, True, True, False) == "HOLD_REPLAY"
    checks += 1
    assert eight_laws_gate(set(), 11, True, False, True) == "HOLD_EXPIRED"
    checks += 1
    result = comparison()
    assert result["brian_dimension"] == 387420489
    assert result["dwave_dimension"] == 131072
    assert abs(result["dimension_ratio"] - 387420489 / 131072) < 1e-12
    checks += 3
    return checks

if __name__ == "__main__":
    total = run_tests()
    sys.stdout.write("Q9_NINE_UNITS_PASS checks=" + str(total) + "\n")
