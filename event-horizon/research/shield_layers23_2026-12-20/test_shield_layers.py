import math

import shield_layers as sl


def close(a, b, tol):
    return abs(a - b) <= tol


def test_record_requirements_held():
    assert sl.RECORD["orders_at_crew_plane"] == 13.07
    assert sl.RECORD["orders_at_100m"] == 12.89
    assert sl.RECORD["orders_at_bridge"] == 12.12
    assert sl.RECORD["ship_mass_t"] == 151696.0


def test_blanket_credit_not_taken():
    assert sl.RECORD["blanket_credit_taken"] is False
    r = sl.main()
    assert r["blanket_credit"]["credit_taken_in_this_study"] is False
    assert r["blanket_credit"]["design_target_orders_unchanged"] == 13.07


def test_disc_area():
    assert close(sl.disc_area_m2(15.0), 706.858, 0.001)


def test_attenuation_orders_formula():
    assert close(sl.attenuation_orders(0.12, 1.0), 5.211, 0.001)
    assert close(sl.transmission(0.12, 1.0), math.exp(-12.0), 1e-9)


def test_thickness_for_orders_inverse():
    t = sl.thickness_for_orders(0.12, 13.07)
    assert close(sl.attenuation_orders(0.12, t), 13.07, 1e-9)


def test_shadow_covers_crew_plane():
    s = sl.shadow_radius_m(15.0, 81.03, 20.0)
    assert close(s, 60.77, 0.01)
    assert s >= sl.RECORD["hull_corner_radius_m"]


def test_shadow_covers_bridge():
    s = sl.shadow_radius_m(15.0, 243.08, 20.0)
    assert close(s, 182.31, 0.01)
    assert s >= sl.RECORD["hull_corner_radius_m"]


def test_required_disc_radius_matches_integration_record():
    r = sl.required_disc_radius_m(56.27, 81.03, 20.0)
    assert close(r, 13.89, 0.01)
    assert r <= sl.RECORD["disc_radius_m"]


def test_stack_geometry():
    g = sl.stack_geometry()
    assert g["layer2_start_m_from_core"] == 20.0
    assert close(g["layer2_end_m_from_core"], 23.0, 1e-9)
    assert close(g["layer3_end_m_from_core"], 23.4, 1e-9)
    assert close(g["clearance_from_blanket_outer_m"], 14.2, 1e-9)
    assert g["distance_from_stack_back_to_crew_plane_m"] > 50.0


def test_layer2_orders_design():
    assert close(sl.layer2_orders("sigma_removal_per_cm_design"), 15.635, 0.001)


def test_layer3_neutron_orders_design():
    assert close(sl.layer3_neutron_orders("sigma_removal_per_cm_design"), 0.626, 0.001)


def test_total_orders_design():
    d = sl.design_point()
    assert close(d["total_neutron_orders_design"], 16.260, 0.002)


def test_margins_all_positive():
    d = sl.design_point()
    for v in d["margins_orders"].values():
        assert v > 0.0
    assert close(d["margins_orders"]["crew_plane"], 3.190, 0.002)
    assert close(d["margins_orders"]["reference_100m"], 3.370, 0.002)
    assert close(d["margins_orders"]["bridge"], 4.140, 0.002)


def test_low_sigma_case_still_passes_crew():
    c = sl.sigma_cases()["low"]
    assert c["passes_crew_plane"] is True
    assert c["total_orders"] > 13.07


def test_high_sigma_case():
    c = sl.sigma_cases()["high"]
    assert c["total_orders"] > sl.sigma_cases()["design"]["total_orders"]


def test_gamma_orders_design_and_low():
    d = sl.design_point()
    assert close(d["layer3"]["gamma_orders_design"], 8.668, 0.002)
    assert d["layer3"]["gamma_orders_design"] > sl.GAMMA_TARGET_ORDERS
    assert d["layer3"]["gamma_orders_low"] > sl.GAMMA_TARGET_ORDERS


def test_layer_masses():
    d = sl.design_point()
    assert close(d["layer2"]["mass_t"], 2014.6, 0.5)
    assert close(d["layer3"]["mass_t"], 3206.3, 0.5)
    assert close(d["mass_material_t"], 5220.9, 1.0)


def test_system_mass_and_beside_total():
    d = sl.design_point()
    assert close(d["mass_system_t"], 5743.0, 1.0)
    assert d["ship_record_total_t_UNCHANGED"] == 151696.0
    assert close(d["beside_total_system_t"], 157439.0, 1.0)
    assert close(d["pct_increase_system_if_added"], 3.786, 0.01)


def test_transmission_consistency():
    d = sl.design_point()
    expect = 10.0 ** (-d["total_neutron_orders_design"])
    got = d["total_transmission_design"]
    assert abs(got - expect) / expect < 0.01


def test_thickness_sweep_monotonic():
    rows = sl.thickness_sweep()
    vals = [rows[k]["total_orders_with_design_layer3"] for k in ("2.0", "2.5", "3.0", "3.5")]
    assert vals == sorted(vals)
    assert rows["2.0"]["total_orders_with_design_layer3"] < 13.07
    assert rows["2.5"]["total_orders_with_design_layer3"] > 13.07


def test_layer2_alone_covers_crew_requirement():
    assert sl.layer2_orders("sigma_removal_per_cm_design") > sl.RECORD["orders_at_crew_plane"]
