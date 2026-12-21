import math

SIGMA = 5.670374419e-8

RECORD = {
    "core_gw": 34.7,
    "crystal_total_gw": 19.334,
    "crystal_total_gw_precise": 19.33375,
    "total_gw": 54.033,
    "total_gw_precise": 54.03375,
    "crystals": 20,
    "per_crystal_gw": 0.9666875,
    "bus_kv": 10.0,
    "waste_frac": 0.10,
    "radiator_m2": 51060.0,
    "radiator_k": 1200.0,
    "emissivity": 0.90,
    "bubble_d_m": 46.0,
    "cone_deg": 57.9,
    "ring_x_d_m": 42.86,
    "ring_y_d_m": 36.61,
    "ship_l_m": 324.1,
    "ship_b_m": 94.5,
    "ship_h_m": 61.1,
    "ship_t": 151696.0,
    "engine_t": 3504.3,
    "d_kg_day": 3.556,
    "t_kg_day": 5.325,
    "he_kg_day": 7.067,
    "neutron_gw": 27.799,
    "atten_100m_factor": 7.7205e12,
    "facet_m2": 100.0,
    "engine_station_frac": 0.75,
}


def ledger_gap_mw():
    return (RECORD["core_gw"] + RECORD["crystal_total_gw"] - RECORD["total_gw"]) * 1000.0


def bus_currents_ka():
    v = RECORD["bus_kv"] * 1000.0
    total = RECORD["total_gw_precise"] * 1e9 / v / 1000.0
    core = RECORD["core_gw"] * 1e9 / v / 1000.0
    crystals = RECORD["crystal_total_gw_precise"] * 1e9 / v / 1000.0
    per_crystal = RECORD["per_crystal_gw"] * 1e9 / v / 1000.0
    per_ring = per_crystal * 10.0
    return {
        "total_ka": total,
        "core_ka": core,
        "crystals_ka": crystals,
        "per_crystal_ka": per_crystal,
        "per_ring_ka": per_ring,
        "sum_check_ka": core + crystals,
    }


def cone_patch():
    r = RECORD["bubble_d_m"] / 2.0
    surface = 4.0 * math.pi * r * r
    half = math.radians(RECORD["cone_deg"] / 2.0)
    omega_full = 2.0 * math.pi * (1.0 - math.cos(half))
    frac_full = omega_full / (4.0 * math.pi)
    patch_full = frac_full * surface
    omega_half = 2.0 * math.pi * (1.0 - math.cos(math.radians(RECORD["cone_deg"])))
    patch_half = omega_half / (4.0 * math.pi) * surface
    return {
        "surface_m2": surface,
        "omega_full_sr": omega_full,
        "frac_full": frac_full,
        "patch_full_m2": patch_full,
        "patch_if_half_angle_m2": patch_half,
        "coverage_pct": frac_full * 100.0 * RECORD["crystals"],
    }


def bubble_geometry():
    r = RECORD["bubble_d_m"] / 2.0
    vol = 4.0 / 3.0 * math.pi * r ** 3
    surf = 4.0 * math.pi * r * r
    cross = math.pi * r * r
    ship_box = RECORD["ship_l_m"] * RECORD["ship_b_m"] * RECORD["ship_h_m"]
    frontal = RECORD["ship_b_m"] * RECORD["ship_h_m"]
    return {
        "volume_m3": vol,
        "surface_m2": surf,
        "cross_m2": cross,
        "ship_box_m3": ship_box,
        "vol_frac_of_box": vol / ship_box,
        "cross_frac_of_frontal": cross / frontal,
        "d_frac_length": RECORD["bubble_d_m"] / RECORD["ship_l_m"],
        "d_frac_beam": RECORD["bubble_d_m"] / RECORD["ship_b_m"],
        "d_frac_height": RECORD["bubble_d_m"] / RECORD["ship_h_m"],
        "ring_x_radial_margin_m": (RECORD["bubble_d_m"] - RECORD["ring_x_d_m"]) / 2.0,
        "ring_y_radial_margin_m": (RECORD["bubble_d_m"] - RECORD["ring_y_d_m"]) / 2.0,
    }


def ship_diagonal_m():
    return math.sqrt(RECORD["ship_l_m"] ** 2 + RECORD["ship_b_m"] ** 2 + RECORD["ship_h_m"] ** 2)


def engine_station():
    from_bow = RECORD["engine_station_frac"] * RECORD["ship_l_m"]
    from_stern = RECORD["ship_l_m"] - from_bow
    r = RECORD["bubble_d_m"] / 2.0
    return {
        "core_from_bow_m": from_bow,
        "core_from_stern_m": from_stern,
        "bubble_fwd_extent_from_bow_m": from_bow - r,
        "bubble_aft_extent_from_bow_m": from_bow + r,
        "amidships_from_bow_m": RECORD["ship_l_m"] / 2.0,
        "core_to_amidships_m": from_bow - RECORD["ship_l_m"] / 2.0,
        "core_to_bow_m": from_bow,
    }


def hull_corner_radius_m():
    return math.sqrt((RECORD["ship_b_m"] / 2.0) ** 2 + (RECORD["ship_h_m"] / 2.0) ** 2)


def shadow_radius(disc_radius_m, shield_dist_m, plane_dist_m):
    return disc_radius_m * plane_dist_m / shield_dist_m


def required_disc_radius(shield_dist_m, plane_dist_m):
    return hull_corner_radius_m() * shield_dist_m / plane_dist_m


def attenuation_orders(distance_m):
    factor = RECORD["atten_100m_factor"] * (100.0 / distance_m) ** 2
    return math.log10(factor)


def radiator_facets():
    return math.ceil(RECORD["radiator_m2"] / RECORD["facet_m2"])


def radiator_check():
    flux = SIGMA * RECORD["radiator_k"] ** 4
    area = RECORD["waste_frac"] * RECORD["total_gw"] * 1e9 / (RECORD["emissivity"] * flux)
    return {"flux_w_m2": flux, "area_m2": area}


def main():
    print("LEDGER gap MW:", round(ledger_gap_mw(), 3))
    print("BUS kA:", {k: round(v, 3) for k, v in bus_currents_ka().items()})
    print("CONE:", {k: round(v, 4) for k, v in cone_patch().items()})
    print("BUBBLE:", {k: round(v, 4) for k, v in bubble_geometry().items()})
    print("DIAGONAL m:", round(ship_diagonal_m(), 2))
    print("STATION:", {k: round(v, 3) for k, v in engine_station().items()})
    print("HULL CORNER RADIUS m:", round(hull_corner_radius_m(), 2))
    st = engine_station()
    for a in (10.0, 15.0, 20.0, 30.0):
        print("shield at", a, "m: disc radius to cover amidships crew plane:",
              round(required_disc_radius(a, st["core_to_amidships_m"]), 2), "m")
    print("shadow radius, 15 m disc at 20 m, amidships plane:",
          round(shadow_radius(15.0, 20.0, st["core_to_amidships_m"]), 2), "m")
    print("shadow radius, 15 m disc at 20 m, bow plane:",
          round(shadow_radius(15.0, 20.0, st["core_to_bow_m"]), 2), "m")
    print("attenuation orders at amidships 81.025 m:", round(attenuation_orders(st["core_to_amidships_m"]), 2))
    print("attenuation orders at bow 243.075 m:", round(attenuation_orders(st["core_to_bow_m"]), 2))
    print("attenuation orders at 100 m:", round(attenuation_orders(100.0), 2))
    print("RADIATOR facets:", radiator_facets())
    print("RADIATOR check:", {k: round(v, 2) for k, v in radiator_check().items()})


if __name__ == "__main__":
    main()
