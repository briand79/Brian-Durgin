from ship_power_ledger import (
    balance,
    closed_ledger,
    drive_sensitivity,
    radiator_areas,
    ship_allocations,
    ship_heat_cases,
    supply_lines,
    thrust_estimate,
    thrust_unit_check,
    waste_allowance_gw,
    DRIVE_ALLOCATION_GW,
    ETA_CASES,
    FAULT_FEED_MJ_PER_MS,
    SEGMENT_EVENT_MJ_RECORD,
)


def close(a, b, tol):
    return abs(a - b) <= tol


def test_supply_total_record():
    s = supply_lines()
    assert close(s["total_gw"], 54.03375, 1e-9)


def test_supply_split_record():
    s = supply_lines()
    assert close(s["core_feed_gw"], 34.7, 1e-9)
    assert close(s["crystal_feeds_gw"], 19.33375, 1e-9)
    assert close(s["per_crystal_gw"], 0.9666875, 1e-9)
    assert close(s["residual_gw"], 0.0, 1e-9)


def test_waste_allowance_record():
    assert close(waste_allowance_gw(), 5.403375, 1e-9)
    assert close(waste_allowance_gw(), 0.10 * supply_lines()["total_gw"], 1e-9)


def test_radiator_areas_r3():
    r = radiator_areas()
    assert close(r["radiating_m2"], 51060.0, 5.0)
    assert close(r["panel_two_face_m2"], r["radiating_m2"] / 2.0, 1e-9)
    assert close(r["panel_two_face_m2"], 25530.0, 2.5)


def test_allocation_sum():
    a = ship_allocations()
    parts = (a["life_support_gw"] + a["plasma_drive_gw"]
             + a["propulsion_adjacent_gw"] + a["controls_computing_gw"])
    assert close(a["ship_total_gw"], parts, 1e-12)
    assert close(a["ship_total_gw"], 5.115, 1e-9)


def test_life_support_basis():
    a = ship_allocations()
    assert close(a["life_support_gw"], 10.0 * 1000 / 1e6, 1e-12)


def test_propulsion_adjacent_basis():
    a = ship_allocations()
    assert close(a["propulsion_adjacent_gw"], 0.02 * a["plasma_drive_gw"], 1e-12)


def test_balance_does_not_close_as_addition():
    b = balance()
    assert close(b["oversubscription_gw"], 5.115, 1e-9)
    assert close(b["demand_if_added_gw"], 59.14875, 1e-9)
    assert b["oversubscription_gw"] > 0.0


def test_balance_carveout_arithmetic():
    b = balance()
    assert close(b["engine_remainder_if_carveout_gw"], 48.91875, 1e-9)
    assert close(b["ship_fraction_of_supply"], 5.115 / 54.03375, 1e-9)
    assert close(b["engine_remainder_if_carveout_gw"] + b["ship_allocations_gw"],
                 b["supply_gw"], 1e-9)


def test_thrust_unit_consistency():
    assert close(thrust_unit_check(), 1.44, 0.01)


def test_thrust_design_point_eta1():
    t = thrust_estimate(DRIVE_ALLOCATION_GW, 1.00)
    assert close(t["thrust_n"], 7200.0, 1e-6)
    assert close(t["dv_per_day_mps"], 4.101, 0.01)


def test_thrust_design_point_eta_half():
    t = thrust_estimate(DRIVE_ALLOCATION_GW, 0.50)
    assert close(t["thrust_n"], 3600.0, 1e-6)
    assert close(t["dv_per_day_mps"], 2.051, 0.01)


def test_thrust_scales_linearly():
    s = drive_sensitivity()
    base = s[0]["thrust_n"]
    for row, p in zip(s, (1.0, 2.5, 5.0, 10.0)):
        assert close(row["thrust_n"], base * p, 1e-6)


def test_propellant_endurance():
    t = thrust_estimate(DRIVE_ALLOCATION_GW, 1.00)
    assert close(t["mdot_kg_day"], 449.5, 1.0)
    assert t["propellant_endurance_years"] > 70.0


def test_ship_heat_inside_allowance():
    h = ship_heat_cases()
    for eta in ETA_CASES:
        assert h["cases_gw"][str(eta)] < h["allowance_gw"]
    assert close(h["cases_gw"]["0.5"], 2.615, 1e-9)
    assert close(h["cases_gw"]["1.0"], 0.115, 1e-9)


def test_carveout_closes_ledger():
    c = closed_ledger()
    assert close(c["supply_gw"], 54.03375, 1e-9)
    assert close(c["ship_carveout_gw"], 5.115, 1e-9)
    assert close(c["engine_lines_combined_gw"], 48.91875, 1e-9)
    assert close(c["demand_gw"], c["supply_gw"], 1e-9)
    assert close(c["closure_residual_gw"], 0.0, 1e-9)


def test_carveout_ship_lines_match_allocations():
    c = closed_ledger()
    a = ship_allocations()
    assert close(sum(c["ship_lines_gw"].values()), a["ship_total_gw"], 1e-12)
    assert close(c["ship_lines_gw"]["plasma_drive_gw"], 5.000, 1e-12)


def test_carveout_bus_total_and_path_b():
    c = closed_ledger()
    assert close(c["bus_total_gw_unchanged"], 54.03375, 1e-9)
    assert c["path_b_adopted"] is False


def test_carveout_split_is_labelled_allocation_choice():
    c = closed_ledger()
    assert c["split_type"] == "proportional_allocation_choice_not_record"
    sp = c["split_proportional"]
    assert close(sp["core_feed_gw"] + sp["crystal_feeds_gw"],
                 c["engine_lines_combined_gw"], 1e-9)
    s = supply_lines()
    assert sp["core_feed_gw"] < s["core_feed_gw"]
    assert sp["crystal_feeds_gw"] < s["crystal_feeds_gw"]
    ratio = sp["core_feed_gw"] / sp["crystal_feeds_gw"]
    assert close(ratio, s["core_feed_gw"] / s["crystal_feeds_gw"], 1e-9)


def test_carveout_thrust_estimate_stays_estimate():
    t1 = thrust_estimate(DRIVE_ALLOCATION_GW, 1.00)
    t05 = thrust_estimate(DRIVE_ALLOCATION_GW, 0.50)
    assert close(t1["thrust_n"], 7200.0, 1e-6)
    assert close(t05["thrust_n"], 3600.0, 1e-6)


def test_bus_fault_crosscheck_unchanged():
    assert SEGMENT_EVENT_MJ_RECORD[0] == 66.34557025
    assert SEGMENT_EVENT_MJ_RECORD[1] == 69.6267155
    assert FAULT_FEED_MJ_PER_MS == 54.03375
    assert round(SEGMENT_EVENT_MJ_RECORD[0], 2) == 66.35
    assert round(SEGMENT_EVENT_MJ_RECORD[1], 2) == 69.63
