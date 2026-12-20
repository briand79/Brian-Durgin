import numpy as np
import kerr_superradiance as ks
import kerr_tails as kt
import bus_fault_dump as bus

CACHE = {}


def amp(s, l, a, omegas, **kwargs):
    key = (s, l, a, tuple(np.atleast_1d(omegas)), tuple(sorted(kwargs.items())))
    if key not in CACHE:
        CACHE[key] = ks.amplification(s, l, a, np.atleast_1d(omegas), **kwargs)
    return CACHE[key]


def peak(s, l, a):
    key = ("peak", s, l, a)
    if key not in CACHE:
        CACHE[key] = ks.peak_amplification(s, l, a)
    return CACHE[key]


def test_band_edges():
    assert abs(ks.band_edge(-1, 1, 0.99) - 0.433804) < 1e-5
    assert abs(ks.band_edge(-2, 2, 0.99) - 0.867609) < 1e-5
    assert abs(ks.band_edge(-1, 1, 0.5) - 0.133975) < 1e-5
    assert ks.band_edge(-1, 1, 0.0) == 0.0


def test_schwarzschild_z_is_negative_absorption():
    for s, l in ks.MODES:
        result = amp(s, l, 0.0, [0.2, 0.3, 0.5])
        assert np.all(result["z_reflection"] < 0.0)
        assert np.all(result["z_reflection"] > -1.0001)


def test_schwarzschild_z_matches_greybody_limit():
    for s, l in ks.MODES:
        result = amp(s, l, 0.0, [0.2, 0.3, 0.5])
        gamma = result["gamma_reflection"]
        assert np.all((gamma >= 0.0) & (gamma <= 1.0001))
        assert np.max(np.abs(result["z_reflection"] + gamma)) < 1e-12
        assert np.max(np.abs(result["gamma"] - gamma)) < 2e-3


def test_sign_rule_em():
    inside = amp(-1, 1, 0.9, [0.27])
    outside = amp(-1, 1, 0.9, [0.45])
    assert inside["z_reflection"][0] > 0.0
    assert outside["z_reflection"][0] < 0.0


def test_sign_rule_grav():
    inside = amp(-2, 2, 0.9, [0.58])
    outside = amp(-2, 2, 0.9, [0.95])
    assert inside["z_reflection"][0] > 0.0
    assert outside["z_reflection"][0] < 0.0


def test_peak_em_099():
    result = peak(-1, 1, 0.99)
    assert 0.035 < result["z_peak"] < 0.046
    assert 0.36 < result["omega_peak"] < 0.4338


def test_peak_grav_099():
    result = peak(-2, 2, 0.99)
    assert 0.45 < result["z_peak"] < 0.65
    assert 0.75 < result["omega_peak"] < 0.8676


def test_peak_em_09():
    result = peak(-1, 1, 0.9)
    assert 0.011 < result["z_peak"] < 0.018


def test_peak_grav_09():
    result = peak(-2, 2, 0.9)
    assert 0.05 < result["z_peak"] < 0.08


def test_peak_grows_with_spin():
    assert peak(-1, 1, 0.5)["z_peak"] < peak(-1, 1, 0.9)["z_peak"]
    assert peak(-1, 1, 0.9)["z_peak"] < peak(-1, 1, 0.99)["z_peak"]
    assert peak(-2, 2, 0.5)["z_peak"] < peak(-2, 2, 0.9)["z_peak"]
    assert peak(-2, 2, 0.9)["z_peak"] < peak(-2, 2, 0.99)["z_peak"]


def test_two_flux_definitions_agree_at_peaks():
    for s, l in ks.MODES:
        result = peak(s, l, 0.99)
        assert abs(result["z_peak"] - result["z_peak_flux"]) < 0.035


def test_step_convergence_grav_point():
    base = amp(-2, 2, 0.99, [0.8])
    fine = amp(-2, 2, 0.99, [0.8], step_scale=0.5)
    assert abs(base["z_reflection"][0] - fine["z_reflection"][0]) < 0.03


def test_price_exponent_values():
    assert kt.price_exponent_schwarzschild(1) == -5
    assert kt.price_exponent_schwarzschild(0) == -3
    assert kt.price_exponent_schwarzschild(2) == -7


def test_tortoise_roundtrip_kerr():
    for spin in (0.0, 0.5, 0.9, 0.99):
        x = np.array([-20.0, -10.0, 0.0, 10.0, 40.0])
        r = kt.radius_from_tortoise(x, spin)
        assert np.max(np.abs(kt.tortoise(r, spin) - x)) < 1e-6


def test_tail_schwarzschild_recovers_price():
    t, y = kt.tail_evolve(0.0, dx=0.1, duration=320.0)
    centres, values = kt.envelope(t, y)
    slope = kt.window_slope(centres, values, 200.0, 310.0)
    assert -6.2 < slope < -4.2


def test_tail_kerr_05_shallower_than_schwarzschild_late():
    t, y = kt.tail_evolve(0.5, dx=0.05, duration=460.0)
    centres, values = kt.envelope(t, y)
    slope = kt.window_slope(centres, values, 300.0, 420.0)
    assert -5.2 < slope < -3.6


def test_tail_signal_finite_and_decays():
    t, y = kt.tail_evolve(0.99, dx=0.1, duration=200.0)
    assert np.all(np.isfinite(y))
    early = np.max(np.abs(y[(t > 40.0) & (t < 80.0)]))
    late = np.max(np.abs(y[(t > 160.0) & (t < 200.0)]))
    assert late < 0.05 * early


def test_bus_current_and_power():
    assert abs(bus.bus_current_a() - 5403375.0) < 1.0
    assert abs(bus.BUS_VOLTAGE_V * bus.bus_current_a() / 1e9 - 54.03375) < 1e-9


def test_bus_inductance_from_stored_energy():
    low, high = bus.bus_inductance_h()
    assert 16.0e-6 < low < 17.5e-6
    assert 20.5e-6 < high < 22.0e-6


def test_bus_dump_tau_and_resistance():
    taus = bus.dump_tau_s()
    assert 8.5e-3 < taus[0] < 9.8e-3
    assert 10.8e-3 < taus[1] < 12.3e-3
    assert 1.7e-3 < bus.dump_resistance_ohm() < 2.0e-3


def test_bus_dump_energy_decay():
    taus = bus.dump_tau_s()
    for tau, stored in zip(taus, bus.STORED_MJ):
        remaining = bus.dump_energy_remaining(tau)
        assert min(remaining) > 0.0
    at_tau = bus.dump_energy_remaining(taus[0])[0]
    assert abs(at_tau - bus.STORED_MJ[0] * np.exp(-2.0)) < 1e-6


def test_bus_fault_feed_and_dump_time():
    assert abs(bus.fault_feed_mj_per_ms() - 54.03375) < 1e-9
    low, high = bus.stored_dump_time_at_full_feed_ms()
    assert 4.4 < low < 4.7
    assert 5.6 < high < 5.9


def test_bus_release_scenarios():
    rows = bus.release_scenarios()
    assert len(rows) == 5
    for row in rows:
        expect = row["peak_power_gw_low"] * row["release_time_ms"]
        assert abs(expect - bus.STORED_MJ[0]) < 1e-6
        assert row["total_energy_mj_high"] > row["total_energy_mj_low"]
