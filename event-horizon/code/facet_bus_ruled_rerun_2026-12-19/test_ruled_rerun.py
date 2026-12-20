import numpy as np

import bus_ruled_timeline as brt
import facet_ruled_mass as frm
import facet_ruled_mc as frmc

CACHE = {}


def ruled():
    if "ruled" not in CACHE:
        CACHE["ruled"] = frmc.run_ruled(n=60000)
    return CACHE["ruled"]


def test_ruled_mc_seeded_reproducible():
    a = frmc.run_ruled(n=5000, seed=42)
    b = frmc.run_ruled(n=5000, seed=42)
    assert a["piston_p997_mm"] == b["piston_p997_mm"]
    assert a["tilt_p997_deg"] == b["tilt_p997_deg"]
    assert a["mount_residual_max_p997_mm"] == b["mount_residual_max_p997_mm"]


def test_ruled_configuration_is_the_ruling():
    result = ruled()
    assert result["class"] == "precision"
    assert result["mounts_per_facet"] == 8
    assert result["tolerances_mm"]["mount_mm"] == 0.5
    assert result["tolerances_mm"]["flatness_mm"] == 0.3
    assert result["tolerances_mm"]["seat_mm"] == 0.5
    assert result["tolerances_mm"]["thermal_mm"] == 0.4
    assert len(frmc.MOUNT_XY_M) == 8


def test_ruled_piston_std_matches_analytic():
    result = ruled()
    analytic = result["analytic_piston_std_mm"]
    assert abs(result["piston_std_mm"] - analytic) / analytic < 0.02


def test_ruled_tilt_rms_matches_analytic():
    result = ruled()
    analytic = result["analytic_tilt_rms_deg"]
    assert abs(result["tilt_rms_deg"] - analytic) / analytic < 0.02


def test_ruled_meets_paper_criterion():
    result = ruled()
    assert result["meets_criterion"]
    assert result["piston_p997_mm"] <= 10.0
    assert result["tilt_p997_deg"] <= 0.10


def test_ruled_piston_tighter_than_single_point_model():
    original = frmc.comparison_original_precision(n=60000)
    assert ruled()["piston_p997_mm"] < original["gap_p997_mm"]


def test_mount_residual_bounded_by_stack():
    result = ruled()
    assert result["mount_residual_max_p997_mm"] < 1.0
    assert result["mount_residual_max_max_mm"] < 1.0


def test_mass_plates_ruled_carbon_composite():
    mass = frm.ruled_mass()
    assert mass["material"] == "carbon_composite"
    assert abs(mass["plate_t_per_facet"] - 1.6) < 1e-9
    assert abs(mass["plate_t_all_20"] - 32.0) < 1e-9


def test_mass_mounts_ruled_count_range():
    mass = frm.ruled_mass()
    assert mass["mounts_per_facet"] == 8
    assert mass["mounts_fleet_total"] == 160
    low, high = mass["mount_t_all_20_range"]
    assert abs(low - 0.8) < 1e-9
    assert abs(high - 8.0) < 1e-9


def test_mass_system_range_and_record_unchanged():
    mass = frm.ruled_mass()
    low, high = mass["facet_system_t_all_20_range"]
    assert abs(low - 32.8) < 1e-9
    assert abs(high - 40.0) < 1e-9
    assert mass["record_mass_t_unchanged"] == 3504.3
    beside_low, beside_high = mass["beside_record_range_t"]
    assert abs(beside_low - 3537.1) < 1e-6
    assert abs(beside_high - 3544.3) < 1e-6


def test_mass_prose_discrepancy_flagged():
    mass = frm.ruled_mass()
    assert mass["earlier_prose_mount_range_t"] == [8.0, 160.0]
    assert mass["prose_range_matches_code"] is False


def test_bus_feed_before_clear():
    assert abs(brt.feed_before_clear_mj() - 54.03375) < 1e-9
    assert brt.CLEAR_MS == 1.0


def test_bus_total_at_clear():
    low, high = brt.total_at_clear_mj()
    assert abs(low - 300.270155) < 1e-6
    assert abs(high - 365.89306) < 1e-6


def test_bus_feed_fraction_at_clear():
    low, high = brt.feed_fraction_at_clear()
    assert 0.17 < low < 0.19
    assert 0.14 < high < 0.16
    assert max(low, high) < 0.5


def test_bus_dump_peak_held_at_bus_voltage():
    assert abs(brt.dump_peak_voltage_v() - 10000.0) < 1.0
    for power in brt.dump_initial_power_gw():
        assert abs(power - 54.03375) < 0.01
    resistance = brt.bus.dump_resistance_ohm()
    assert abs(resistance * 1000.0 - 1.851) < 0.001


def test_bus_dump_tau_range_and_decay():
    taus = brt.bus.dump_tau_s()
    assert abs(taus[0] * 1000.0 - 9.11) < 0.01
    assert abs(taus[1] * 1000.0 - 11.54) < 0.01
    one_pct = brt.dump_one_pct_times_ms()
    assert abs(one_pct[0] - taus[0] * 1000.0 * np.log(100.0) / 2.0) < 1e-9
    assert 20.9 < one_pct[0] < 21.1
    assert 26.5 < one_pct[1] < 26.7
    curve = {row["t_ms"]: row for row in brt.dump_curve([0.0, 30.0, 60.0])}
    assert curve[0.0]["energy_mj_low"] > curve[30.0]["energy_mj_low"] > curve[60.0]["energy_mj_low"]
    assert curve[60.0]["energy_mj_high"] < 1.0


def test_bus_segment_table():
    rows = brt.segment_table()
    assert [r["segments"] for r in rows] == [1, 2, 4, 8, 20]
    totals = brt.total_at_clear_mj()
    assert abs(rows[0]["segment_event_mj_low"] - totals[0]) < 1e-9
    assert abs(rows[0]["segment_event_mj_high"] - totals[1]) < 1e-9
    for first, second in zip(rows, rows[1:]):
        assert second["segment_event_mj_high"] < first["segment_event_mj_high"]
    assert abs(rows[-1]["segment_event_mj_low"] - (246.236405 / 20.0 + 54.03375)) < 1e-6


def test_bus_checks_all_pass():
    result = brt.checks()
    assert result["clear_inside_stored_window"]
    assert result["feed_fraction_below_half"]
    assert result["dump_peak_at_bus_voltage"]
    assert result["containment_within_stored_window_envelope"]
    assert 18.0 < result["reduction_vs_100ms_low"] < 19.5
    assert 15.0 < result["reduction_vs_100ms_high"] < 16.5
