import math
import integration_calc as ic


def approx(a, b, tol):
    return abs(a - b) <= tol


def test_ledger_gap_is_one_mw():
    assert approx(ic.ledger_gap_mw(), 1.0, 1e-6)


def test_bus_total_current():
    bus = ic.bus_currents_ka()
    assert approx(bus["total_ka"], 5403.375, 0.01)
    assert approx(bus["sum_check_ka"], bus["total_ka"], 1e-6)


def test_bus_core_current():
    assert approx(ic.bus_currents_ka()["core_ka"], 3470.0, 0.01)


def test_bus_per_crystal_and_ring():
    bus = ic.bus_currents_ka()
    assert approx(bus["per_crystal_ka"], 96.669, 0.01)
    assert approx(bus["per_ring_ka"], 966.688, 0.01)


def test_cone_full_angle_patch_matches_record():
    cone = ic.cone_patch()
    assert approx(cone["patch_full_m2"], 415.3, 0.5)


def test_cone_half_angle_reading_fails_record():
    cone = ic.cone_patch()
    assert cone["patch_if_half_angle_m2"] > 3.0 * cone["patch_full_m2"]


def test_cone_solid_angle_fraction():
    assert approx(ic.cone_patch()["frac_full"], 0.0625, 0.0005)


def test_bubble_volume_and_surface():
    bub = ic.bubble_geometry()
    assert approx(bub["volume_m3"], 50965.0, 1.0)
    assert approx(bub["surface_m2"], 6647.6, 0.5)


def test_ring_clearances():
    bub = ic.bubble_geometry()
    assert approx(bub["ring_x_radial_margin_m"], 1.57, 0.005)
    assert approx(bub["ring_y_radial_margin_m"], 4.70, 0.01)


def test_ship_diagonal():
    assert approx(ic.ship_diagonal_m(), 343.1, 0.05)


def test_bubble_does_not_enclose_ship():
    bub = ic.bubble_geometry()
    assert bub["d_frac_length"] < 0.15
    assert bub["vol_frac_of_box"] < 0.03
    assert ic.RECORD["bubble_d_m"] < ic.RECORD["ship_b_m"]
    assert ic.RECORD["bubble_d_m"] < ic.RECORD["ship_h_m"]


def test_engine_station():
    st = ic.engine_station()
    assert approx(st["core_from_bow_m"], 243.075, 0.01)
    assert approx(st["core_from_stern_m"], 81.025, 0.01)
    assert st["bubble_aft_extent_from_bow_m"] < ic.RECORD["ship_l_m"]


def test_shadow_covers_amidships():
    st = ic.engine_station()
    shadow = ic.shadow_radius(15.0, 20.0, st["core_to_amidships_m"])
    assert shadow >= ic.hull_corner_radius_m()


def test_required_disc_radius():
    st = ic.engine_station()
    assert approx(ic.required_disc_radius(20.0, st["core_to_amidships_m"]), 13.89, 0.05)


def test_attenuation_orders():
    assert approx(ic.attenuation_orders(100.0), 12.89, 0.01)
    assert approx(ic.attenuation_orders(81.025), 13.07, 0.02)
    assert approx(ic.attenuation_orders(243.075), 12.12, 0.02)


def test_radiator_area_reproduces():
    chk = ic.radiator_check()
    assert approx(chk["area_m2"], 51060.0, 1.0)
    assert ic.radiator_facets() == 511


def test_mass_totals_kept_separate():
    assert ic.RECORD["engine_t"] == 3504.3
    assert ic.RECORD["ship_t"] == 151696.0
