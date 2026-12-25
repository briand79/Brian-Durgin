import json

import numpy as np

import facet_geometry as fg
import facet_tolerance_mc as mc
import facet_mass as fm


def build():
    takeup = fg.takeup_summary()
    axis, gapmap = fg.gap_map(fg.BUBBLE_RADIUS_M)
    results = {
        u"record": {
            u"facet_side_m": fg.FACET_SIDE_M,
            u"facet_area_m2": fg.FACET_AREA_M2,
            u"crystals_total": 20,
            u"crystals_per_ring": fg.CRYSTALS_PER_RING,
            u"flux_w_m2": float(fg.flux_w_m2()),
            u"total_facet_area_m2": float(20 * fg.FACET_AREA_M2),
            u"known_record_mass_t": fm.RECORD_MASS_T,
            u"facet_mass_in_record": False,
        },
        u"fit_margins": {
            u"ring_x": {u"arc_margin_m": float(fg.fit_margins(fg.RING_X_RADIUS_M)[0]), u"chord_margin_m": float(fg.fit_margins(fg.RING_X_RADIUS_M)[1])},
            u"ring_y": {u"arc_margin_m": float(fg.fit_margins(fg.RING_Y_RADIUS_M)[0]), u"chord_margin_m": float(fg.fit_margins(fg.RING_Y_RADIUS_M)[1])},
        },
        u"takeup": takeup,
        u"takeup_range_m": {
            u"min_edge_bubble_m": float(fg.sagitta_chord(fg.BUBBLE_RADIUS_M, fg.FACET_SIDE_M)),
            u"max_corner_bubble_sphere_m": float(fg.sagitta_square_on_sphere(fg.BUBBLE_RADIUS_M)),
            u"max_ring_y_edge_m": float(fg.sagitta_chord(fg.RING_Y_RADIUS_M, fg.FACET_SIDE_M)),
        },
        u"gap_map_bubble": {
            u"axis_m": [float(v) for v in axis],
            u"gap_m": [[float(v) for v in row] for row in gapmap],
            u"max_gap_m": float(np.max(gapmap)),
        },
        u"tolerance_mc": mc.run_all(),
        u"tolerance_analytic": {
            name: {u"gap_std_mm": mc.analytic_gap_std_mm(mc.CLASSES[name]), u"tilt_std_deg": mc.analytic_tilt_std_deg(mc.CLASSES[name])}
            for name in mc.CLASSES
        },
        u"criterion_paper_only": {u"gap_mm": mc.CRITERION_GAP_MM, u"tilt_deg": mc.CRITERION_TILT_DEG, u"quantile": 99.7},
        u"mass_plate_table": fm.plate_table(),
        u"mass_mount_table": fm.mount_table(),
        u"status": {u"source": u"OPEN", u"paper_only": True, u"fabrication": u"next, not done"},
    }
    return results


if __name__ == "__main__":
    data = build()
    with open(u"RESULTS_2026-12-19.json", u"w") as handle:
        json.dump(data, handle, indent=2)
