import math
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

if __name__ == "__main__":
    test_nine_states()
    test_h9()
    test_coupling_finite()
    print("PASS")
