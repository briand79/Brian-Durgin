import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "EVENT_HORIZON_FACET_TOLERANCE_2026-12-19"))

import facet_mass as fm

RULED_MATERIAL = "carbon_composite"
RULED_DENSITY_KG_M3 = fm.DENSITIES_KG_M3[RULED_MATERIAL]
RULED_THICKNESS_M = 0.01
RULED_MOUNTS_PER_FACET = 8
PARAMETRIC_UNIT_MASS_KG = (5.0, 10.0, 25.0, 50.0)
RECORD_MASS_T = fm.RECORD_MASS_T

EARLIER_PROSE_MOUNT_RANGE_T = (8.0, 160.0)


def ruled_mass():
    plate_per_facet = fm.plate_mass_t(RULED_DENSITY_KG_M3, RULED_THICKNESS_M)
    plate_fleet = fm.N_FACETS * plate_per_facet
    mount_rows = []
    for unit in PARAMETRIC_UNIT_MASS_KG:
        per_facet = fm.mount_mass_t(RULED_MOUNTS_PER_FACET, unit)
        mount_rows.append({
            "unit_mass_kg": float(unit),
            "mount_t_per_facet": float(per_facet),
            "mount_t_all_20": float(fm.N_FACETS * per_facet),
        })
    mount_fleet_low = mount_rows[0]["mount_t_all_20"]
    mount_fleet_high = mount_rows[-1]["mount_t_all_20"]
    system_low = plate_fleet + mount_fleet_low
    system_high = plate_fleet + mount_fleet_high
    return {
        "material": RULED_MATERIAL,
        "density_kg_m3": float(RULED_DENSITY_KG_M3),
        "thickness_m": float(RULED_THICKNESS_M),
        "plate_t_per_facet": float(plate_per_facet),
        "plate_t_all_20": float(plate_fleet),
        "mounts_per_facet": RULED_MOUNTS_PER_FACET,
        "mounts_fleet_total": int(RULED_MOUNTS_PER_FACET * fm.N_FACETS),
        "mount_rows": mount_rows,
        "mount_t_all_20_range": [float(mount_fleet_low), float(mount_fleet_high)],
        "facet_system_t_all_20_range": [float(system_low), float(system_high)],
        "record_mass_t_unchanged": float(RECORD_MASS_T),
        "beside_record_range_t": [float(RECORD_MASS_T + system_low), float(RECORD_MASS_T + system_high)],
        "earlier_prose_mount_range_t": [float(EARLIER_PROSE_MOUNT_RANGE_T[0]), float(EARLIER_PROSE_MOUNT_RANGE_T[1])],
        "prose_range_matches_code": bool(
            abs(mount_fleet_low - EARLIER_PROSE_MOUNT_RANGE_T[0]) < 1e-9
            and abs(mount_fleet_high - EARLIER_PROSE_MOUNT_RANGE_T[1]) < 1e-9
        ),
    }
