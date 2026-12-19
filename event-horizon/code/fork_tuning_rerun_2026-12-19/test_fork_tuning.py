import math
from fork_tuning import (WB001, WB4, WB5, WB5_STALE, coupling, delta_for_coupling,
                         fork_linewidth_hz, freq_hz, gamma_hz, mass_for_freq,
                         quality, ratio_wb5_wb4, tau_s, tine_length_mm)


def close(a, b, tol):
    return abs(a - b) < tol


def test_spec_design_point():
    assert close(freq_hz(WB001[0.0], 1.0), 15629.0, 30.0)
    assert close(mass_for_freq(WB001[0.0], 440.0), 35.48, 0.05)
    assert close(gamma_hz(WB001[0.0], 35.516), 88.1, 0.3)
    assert close(tau_s(WB001[0.0], 35.516) * 1000.0, 1.81, 0.02)
    assert close(quality(WB001[0.0]), 2.50, 0.01)


def test_tine():
    assert close(tine_length_mm(440.0), 320.0, 1.0)
    assert close(tine_length_mm(187.0), 491.0, 2.0)


def test_440_selects_mass_by_mode_and_spin():
    assert mass_for_freq(WB4[0.0], 440.0) < mass_for_freq(WB5[0.0], 440.0)
    assert mass_for_freq(WB5[0.0], 440.0) < mass_for_freq(WB001[0.0], 440.0)
    for modes in (WB4, WB5):
        masses = [mass_for_freq(modes[a], 440.0) for a in sorted(modes)]
        assert masses == sorted(masses)


def test_mass_spin_degeneracy_and_ratio_breaks_it():
    for spin in WB4:
        ratio = freq_hz(WB5[spin], 10.0) / freq_hz(WB4[spin], 10.0)
        assert close(ratio, ratio_wb5_wb4(spin), 1e-12)
        ratio2 = freq_hz(WB5[spin], 77.0) / freq_hz(WB4[spin], 77.0)
        assert close(ratio, ratio2, 1e-12)
    ratios = [ratio_wb5_wb4(a) for a in sorted(WB4)]
    assert ratios == sorted(ratios)
    assert ratios[-1] - ratios[0] > 0.4


def test_coupling_budget():
    gamma = 88.1
    assert close(coupling(0.0, gamma), 1.0, 1e-12)
    assert close(coupling(gamma, gamma), 0.5, 1e-12)
    assert close(delta_for_coupling(0.99, gamma), 8.9, 0.2)
    assert close(coupling(5.0, gamma), 0.9968, 0.0005)


def test_fork_never_precision_limit():
    for modes in (WB001, WB4, WB5):
        for omega in modes.values():
            mass = mass_for_freq(omega, 440.0)
            assert fork_linewidth_hz(440.0) < gamma_hz(omega, mass) / 50.0


def test_q_rises_with_spin():
    for modes in (WB4, WB5):
        qs = [quality(modes[a]) for a in sorted(modes)]
        assert qs == sorted(qs)


def test_roundtrip():
    for modes in (WB001, WB4, WB5):
        for omega in modes.values():
            mass = mass_for_freq(omega, 440.0)
            assert close(freq_hz(omega, mass), 440.0, 1e-9)




def test_wb5_fixed_values_supersede_stale():
    assert close(WB5[0.9].real, 0.6716142721, 1e-10)
    assert close(WB5[0.99].real, 0.8708926587, 1e-10)
    assert close(mass_for_freq(WB5[0.9], 440.0), 49.319, 0.002)
    assert close(mass_for_freq(WB5[0.99], 440.0), 63.953, 0.002)
    assert close(ratio_wb5_wb4(0.9), 1.5361, 0.0002)
    assert close(ratio_wb5_wb4(0.99), 1.7650, 0.0002)
    for spin in WB5:
        if spin:
            assert mass_for_freq(WB5[spin], 440.0) < mass_for_freq(WB5_STALE[spin], 440.0)

if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
    print(len(tests), "PASS")
