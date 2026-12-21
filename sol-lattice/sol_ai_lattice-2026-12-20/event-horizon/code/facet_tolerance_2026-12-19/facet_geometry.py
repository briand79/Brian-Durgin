import numpy as np

FACET_SIDE_M = 10.0
FACET_AREA_M2 = 100.0
CRYSTALS_PER_RING = 10
RING_X_RADIUS_M = 42.86 / 2.0
RING_Y_RADIUS_M = 36.61 / 2.0
BUBBLE_RADIUS_M = 46.0 / 2.0
POWER_PER_CRYSTAL_GW = 19.33375 / 20.0


def flux_w_m2():
    return POWER_PER_CRYSTAL_GW * 1.0e9 / FACET_AREA_M2


def spacing(radius_m):
    arc = 2.0 * np.pi * radius_m / CRYSTALS_PER_RING
    chord = 2.0 * radius_m * np.sin(np.pi / CRYSTALS_PER_RING)
    return arc, chord


def fit_margins(radius_m):
    arc, chord = spacing(radius_m)
    return arc - FACET_SIDE_M, chord - FACET_SIDE_M


def sagitta_chord(radius_m, chord_m):
    half = chord_m / 2.0
    return radius_m - np.sqrt(radius_m ** 2 - half ** 2)


def sagitta_square_on_sphere(radius_m):
    half_diag = FACET_SIDE_M / np.sqrt(2.0)
    return radius_m - np.sqrt(radius_m ** 2 - half_diag ** 2)


def gap_sphere(radius_m, x_m, y_m):
    x = np.asarray(x_m, dtype=float)
    y = np.asarray(y_m, dtype=float)
    return radius_m - np.sqrt(radius_m ** 2 - x ** 2 - y ** 2)


def gap_ring_cylinder(radius_m, x_m):
    x = np.asarray(x_m, dtype=float)
    return radius_m - np.sqrt(radius_m ** 2 - x ** 2)


def gap_map(radius_m, n=41):
    axis = np.linspace(-FACET_SIDE_M / 2.0, FACET_SIDE_M / 2.0, n)
    xx, yy = np.meshgrid(axis, axis)
    return axis, gap_sphere(radius_m, xx, yy)


def takeup_summary():
    rows = {}
    for name, radius in ((u"ring_x", RING_X_RADIUS_M), (u"ring_y", RING_Y_RADIUS_M), (u"bubble", BUBBLE_RADIUS_M)):
        rows[name] = {
            u"radius_m": float(radius),
            u"edge_sagitta_m": float(sagitta_chord(radius, FACET_SIDE_M)),
            u"corner_sagitta_sphere_m": float(sagitta_square_on_sphere(radius)),
        }
    rows[u"ring_x"][u"corner_sagitta_cylinder_m"] = rows[u"ring_x"][u"edge_sagitta_m"]
    rows[u"ring_y"][u"corner_sagitta_cylinder_m"] = rows[u"ring_y"][u"edge_sagitta_m"]
    return rows
