import numpy as np

import facet_geometry as fg

N_FACETS = 20
RECORD_MASS_T = 3504.3

DENSITIES_KG_M3 = {
    u"carbon_composite": 1600.0,
    u"aluminium": 2700.0,
    u"sapphire": 3980.0,
    u"titanium": 4430.0,
    u"steel": 7850.0,
    u"copper": 8960.0,
}

THICKNESSES_M = (0.005, 0.01, 0.02, 0.05, 0.10)
MOUNT_COUNTS = (4, 6, 8)


def plate_mass_t(density_kg_m3, thickness_m):
    return density_kg_m3 * thickness_m * fg.FACET_AREA_M2 / 1000.0


def mount_mass_t(mount_count, unit_mass_kg):
    return mount_count * unit_mass_kg / 1000.0


def facet_total_t(density_kg_m3, thickness_m, mount_count, unit_mass_kg):
    return plate_mass_t(density_kg_m3, thickness_m) + mount_mass_t(mount_count, unit_mass_kg)


def fleet_total_t(density_kg_m3, thickness_m, mount_count, unit_mass_kg):
    return N_FACETS * facet_total_t(density_kg_m3, thickness_m, mount_count, unit_mass_kg)


def plate_table():
    rows = []
    for material, density in sorted(DENSITIES_KG_M3.items()):
        for thickness in THICKNESSES_M:
            per = plate_mass_t(density, thickness)
            rows.append({
                u"material": material,
                u"density_kg_m3": float(density),
                u"thickness_m": float(thickness),
                u"plate_t_per_facet": float(per),
                u"plate_t_all_20": float(N_FACETS * per),
            })
    return rows


def mount_table(unit_masses_kg=(5.0, 10.0, 25.0, 50.0)):
    rows = []
    for count in MOUNT_COUNTS:
        for unit in unit_masses_kg:
            per = mount_mass_t(count, unit)
            rows.append({
                u"mounts_per_facet": int(count),
                u"unit_mass_kg": float(unit),
                u"mount_t_per_facet": float(per),
                u"mount_t_all_20": float(N_FACETS * per),
            })
    return rows
