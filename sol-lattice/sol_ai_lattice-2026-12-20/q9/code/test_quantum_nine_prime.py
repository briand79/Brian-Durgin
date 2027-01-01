import math
import pytest
from quantum_nine_prime import advisory, h9, normalize, q9_coupling

def test_nine_states():
    result = advisory([1.0] * 9)
    assert result["states"] == 9
    assert abs(sum(result["probabilities"]) - 1.0) < 1e-12
    assert result["advisory_only"] is True
    assert result["physical_chip"] is False

def test_h9():
    q = normalize([1.0] + [0.0] * 8)
    out = h9(q)
    assert len(out) == 9

def test_coupling_finite():
    value = q9_coupling(1000.0, 0.0, 1.0, 1.0, 0.0, 0.0)
    assert math.isfinite(value)

def test_extreme_amplitudes_produce_normalized_probabilities():
    for amplitude in (1e308, 1e-300, 5e-324):
        state = [amplitude, -amplitude] + [0.0] * 7
        normalized = normalize(state)
        assert math.isclose(normalized[0], 1.0 / math.sqrt(2.0), rel_tol=1e-14)
        assert math.isclose(normalized[1], -normalized[0], rel_tol=1e-14)
        result = advisory(state)
        assert all(math.isfinite(value) for value in result["probabilities"])
        assert math.isclose(sum(result["probabilities"]), 1.0, rel_tol=1e-14)

def test_invalid_amplitudes_are_rejected():
    for state in ([0.0] * 9, [float("nan")] * 9, [float("inf")] * 9,
                  [True] * 9, [10**1000] * 9):
        try:
            advisory(state)
        except ValueError:
            continue
        raise AssertionError("invalid state was accepted")


def test_unrepresentable_coupling_input_is_reported():
    with pytest.raises(ValueError, match="finite coupling"):
        q9_coupling(10**1000, 0, 1, 1, 0, 0)

if __name__ == "__main__":
    test_nine_states()
    test_h9()
    test_coupling_finite()
    test_extreme_amplitudes_produce_normalized_probabilities()
    test_invalid_amplitudes_are_rejected()
    print("PASS")
