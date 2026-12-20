import numpy as np

import facet_geometry as fg
import facet_tolerance_mc as mc
import facet_mass as fm

MC_CACHE = {}


def mc_all():
    if u"all" not in MC_CACHE:
        MC_CACHE[u"all"] = mc.run_all(n=60000)
    return MC_CACHE[u"all"]


def test_flux_matches_record():
    assert abs(fg.flux_w_m2() - 9.666875e6) < 1.0


def test_fit_margins_y_ring():
    arc_m, chord_m = fg.fit_margins(fg.RING_Y_RADIUS_M)
    assert abs(arc_m - 1.501) < 0.01
    assert abs(chord_m - 1.313) < 0.01


def test_fit_margins_x_ring_wider():
    arc_x, chord_x = fg.fit_margins(fg.RING_X_RADIUS_M)
    arc_y, chord_y = fg.fit_margins(fg.RING_Y_RADIUS_M)
    assert arc_x > arc_y and chord_x > chord_y
    assert abs(arc_x - 3.465) < 0.01
    assert abs(chord_x - 3.244) < 0.01


def test_sagitta_known_values():
    assert abs(fg.sagitta_chord(fg.RING_X_RADIUS_M, 10.0) - 0.594) < 0.005
    assert abs(fg.sagitta_chord(fg.RING_Y_RADIUS_M, 10.0) - 0.696) < 0.005
    assert abs(fg.sagitta_chord(fg.BUBBLE_RADIUS_M, 10.0) - 0.550) < 0.005


def test_sagitta_grows_with_chord_and_shrinks_with_radius():
    vals = [fg.sagitta_chord(20.0, c) for c in (2.0, 5.0, 10.0)]
    assert vals[0] < vals[1] < vals[2]
    assert fg.sagitta_chord(30.0, 10.0) < fg.sagitta_chord(20.0, 10.0)
    assert fg.sagitta_chord(20.0, 0.0) == 0.0


def test_corner_sagitta_exceeds_edge_on_sphere():
    corner = fg.sagitta_square_on_sphere(fg.BUBBLE_RADIUS_M)
    edge = fg.sagitta_chord(fg.BUBBLE_RADIUS_M, 10.0)
    assert abs(corner - 1.114) < 0.01
    assert corner > edge


def test_gap_map_centre_zero_corner_max():
    axis, gapmap = fg.gap_map(fg.BUBBLE_RADIUS_M, n=21)
    centre = gapmap[10, 10]
    assert abs(centre) < 1e-12
    assert abs(np.max(gapmap) - fg.sagitta_square_on_sphere(fg.BUBBLE_RADIUS_M)) < 1e-9
    assert np.all(gapmap >= 0.0)


def test_ring_cylinder_gap_matches_edge_sagitta():
    gap = fg.gap_ring_cylinder(fg.RING_Y_RADIUS_M, 5.0)
    assert abs(float(gap) - fg.sagitta_chord(fg.RING_Y_RADIUS_M, 10.0)) < 1e-12


def test_mc_seeded_reproducible():
    a = mc.run_class(u"standard", n=5000, seed=42)
    b = mc.run_class(u"standard", n=5000, seed=42)
    assert a[u"gap_std_mm"] == b[u"gap_std_mm"]
    assert a[u"tilt_p997_deg"] == b[u"tilt_p997_deg"]


def test_mc_std_matches_analytic_rss():
    results = mc_all()
    for name in mc.CLASSES:
        analytic = mc.analytic_gap_std_mm(mc.CLASSES[name])
        assert abs(results[name][u"gap_std_mm"] - analytic) / analytic < 0.02
        analytic_tilt = mc.analytic_tilt_std_deg(mc.CLASSES[name])
        assert abs(results[name][u"tilt_std_deg"] - analytic_tilt) / analytic_tilt < 0.02


def test_mc_class_ordering():
    results = mc_all()
    assert results[u"precision"][u"gap_p997_mm"] < results[u"standard"][u"gap_p997_mm"] < results[u"coarse"][u"gap_p997_mm"]
    assert results[u"precision"][u"tilt_p997_deg"] < results[u"coarse"][u"tilt_p997_deg"]


def test_mc_worst_case_is_tolerance_sum():
    results = mc_all()
    for name in mc.CLASSES:
        total = sum(mc.CLASSES[name][k] for k in mc.SOURCES)
        assert abs(results[name][u"gap_worst_case_mm"] - total) < 1e-9
        assert results[name][u"gap_max_mm"] <= total + 1e-9


def test_criterion_verdicts():
    results = mc_all()
    assert results[u"precision"][u"meets_criterion"]
    assert results[u"standard"][u"meets_criterion"]
    assert not results[u"coarse"][u"meets_criterion"]


def test_mass_linear_and_fleet_scaling():
    one = fm.plate_mass_t(3980.0, 0.01)
    assert abs(one - 3.98) < 1e-9
    assert abs(fm.plate_mass_t(3980.0, 0.02) - 2.0 * one) < 1e-9
    assert abs(fm.plate_mass_t(7960.0, 0.01) - 2.0 * one) < 1e-9
    fleet = fm.fleet_total_t(3980.0, 0.01, 4, 10.0)
    assert abs(fleet - 20.0 * fm.facet_total_t(3980.0, 0.01, 4, 10.0)) < 1e-9


def test_mass_tables_complete():
    plates = fm.plate_table()
    assert len(plates) == len(fm.DENSITIES_KG_M3) * len(fm.THICKNESSES_M)
    mounts = fm.mount_table()
    assert len(mounts) == len(fm.MOUNT_COUNTS) * 4
    for row in plates:
        assert abs(row[u"plate_t_all_20"] - 20.0 * row[u"plate_t_per_facet"]) < 1e-9
