V_BUS = 10000.0
I_TOTAL_KA = 5403.375
I_CORE_KA = 3470.0
I_CRYSTAL_KA = 1933.375
N_CRYSTALS = 20
P_PER_CRYSTAL_GW = 0.9666875
WASTE_FRACTION = 0.10
SIGMA = 5.670374419e-8
RADIATOR_EPS = 0.90
RADIATOR_T_K = 1200.0

CREW = 1000
LIFE_SUPPORT_KW_PER_CREW = 10.0
DRIVE_ALLOCATION_GW = 5.000
PROP_ADJACENT_FRACTION_OF_DRIVE = 0.02
CONTROLS_ALLOCATION_GW = 0.005

EXHAUST_VE_MPS = 1.384e6
THRUST_PER_MW_RECORD = 1.44
SHIP_MASS_T = 151696.0
PROPELLANT_T = 12000.0
ETA_CASES = (1.00, 0.50)
DRIVE_SENSITIVITY_GW = (1.0, 2.5, 5.0, 10.0)

SEGMENTS_RULED = 20
SEGMENT_EVENT_MJ_RECORD = (66.34557025, 69.6267155)
FAULT_FEED_MJ_PER_MS = 54.03375


def gw_from_ka(ka):
    return V_BUS * ka * 1000.0 / 1e9


def supply_lines():
    total = gw_from_ka(I_TOTAL_KA)
    core = gw_from_ka(I_CORE_KA)
    crystals = gw_from_ka(I_CRYSTAL_KA)
    return {
        "total_gw": total,
        "core_feed_gw": core,
        "crystal_feeds_gw": crystals,
        "per_crystal_gw": crystals / N_CRYSTALS,
        "residual_gw": total - core - crystals,
    }


def waste_allowance_gw():
    return WASTE_FRACTION * gw_from_ka(I_TOTAL_KA)


def radiator_areas():
    flux = RADIATOR_EPS * SIGMA * RADIATOR_T_K ** 4
    radiating = waste_allowance_gw() * 1e9 / flux
    return {"radiating_m2": radiating, "panel_two_face_m2": radiating / 2.0}


def ship_allocations():
    life = LIFE_SUPPORT_KW_PER_CREW * CREW / 1e6
    drive = DRIVE_ALLOCATION_GW
    prop_adj = PROP_ADJACENT_FRACTION_OF_DRIVE * drive
    controls = CONTROLS_ALLOCATION_GW
    total = life + drive + prop_adj + controls
    return {
        "life_support_gw": life,
        "plasma_drive_gw": drive,
        "propulsion_adjacent_gw": prop_adj,
        "controls_computing_gw": controls,
        "ship_total_gw": total,
    }


def balance():
    supply = supply_lines()
    ship = ship_allocations()
    engine = supply["core_feed_gw"] + supply["crystal_feeds_gw"]
    demand_if_added = engine + ship["ship_total_gw"]
    return {
        "supply_gw": supply["total_gw"],
        "engine_lines_gw": engine,
        "ship_allocations_gw": ship["ship_total_gw"],
        "demand_if_added_gw": demand_if_added,
        "oversubscription_gw": demand_if_added - supply["total_gw"],
        "ship_fraction_of_supply": ship["ship_total_gw"] / supply["total_gw"],
        "engine_remainder_if_carveout_gw": supply["total_gw"] - ship["ship_total_gw"],
    }


CARVEOUT_RULING = "Path A carve-out (Brian, 2026-12-19 20:27 CST)"


def closed_ledger():
    supply = supply_lines()
    ship = ship_allocations()
    engine_combined = supply["total_gw"] - ship["ship_total_gw"]
    engine_record = supply["core_feed_gw"] + supply["crystal_feeds_gw"]
    core_share = engine_combined * supply["core_feed_gw"] / engine_record
    crystal_share = engine_combined * supply["crystal_feeds_gw"] / engine_record
    return {
        "ruling": CARVEOUT_RULING,
        "path_b_adopted": False,
        "supply_gw": supply["total_gw"],
        "ship_carveout_gw": ship["ship_total_gw"],
        "ship_lines_gw": {
            "life_support_gw": ship["life_support_gw"],
            "plasma_drive_gw": ship["plasma_drive_gw"],
            "propulsion_adjacent_gw": ship["propulsion_adjacent_gw"],
            "controls_computing_gw": ship["controls_computing_gw"],
        },
        "engine_lines_combined_gw": engine_combined,
        "demand_gw": engine_combined + ship["ship_total_gw"],
        "closure_residual_gw": supply["total_gw"] - engine_combined - ship["ship_total_gw"],
        "bus_total_gw_unchanged": supply["total_gw"],
        "split_type": "proportional_allocation_choice_not_record",
        "split_proportional": {
            "core_feed_gw": core_share,
            "crystal_feeds_gw": crystal_share,
            "per_crystal_gw": crystal_share / N_CRYSTALS,
        },
    }


def thrust_estimate(drive_gw, eta):
    exhaust_mw = drive_gw * 1000.0 * eta
    force_n = THRUST_PER_MW_RECORD * exhaust_mw
    accel = force_n / (SHIP_MASS_T * 1000.0)
    mdot_kg_s = force_n / EXHAUST_VE_MPS
    mdot_kg_day = mdot_kg_s * 86400.0
    endurance_days = PROPELLANT_T * 1000.0 / mdot_kg_day
    return {
        "drive_gw": drive_gw,
        "eta": eta,
        "exhaust_mw": exhaust_mw,
        "thrust_n": force_n,
        "accel_mps2": accel,
        "dv_per_day_mps": accel * 86400.0,
        "mdot_kg_day": mdot_kg_day,
        "propellant_endurance_days": endurance_days,
        "propellant_endurance_years": endurance_days / 365.25,
    }


def thrust_unit_check():
    return 2.0 / EXHAUST_VE_MPS * 1e6


def drive_sensitivity():
    return [thrust_estimate(p, 1.00) for p in DRIVE_SENSITIVITY_GW]


def ship_heat_cases():
    ship = ship_allocations()
    non_drive = ship["ship_total_gw"] - ship["plasma_drive_gw"]
    cases = {}
    for eta in ETA_CASES:
        drive_loss = ship["plasma_drive_gw"] * (1.0 - eta)
        cases[str(eta)] = non_drive + drive_loss
    return {"cases_gw": cases, "allowance_gw": waste_allowance_gw()}


def build_results():
    return {
        "supply": supply_lines(),
        "waste_allowance_gw": waste_allowance_gw(),
        "radiator": radiator_areas(),
        "ship_allocations": ship_allocations(),
        "balance": balance(),
        "carveout_ruling": closed_ledger(),
        "thrust_unit_n_per_mw_from_ve": thrust_unit_check(),
        "thrust_design_point": [thrust_estimate(DRIVE_ALLOCATION_GW, e) for e in ETA_CASES],
        "drive_sensitivity_eta1": drive_sensitivity(),
        "ship_heat": ship_heat_cases(),
        "bus_fault_crosscheck": {
            "segments": SEGMENTS_RULED,
            "segment_event_mj": list(SEGMENT_EVENT_MJ_RECORD),
            "fault_feed_mj_per_ms": FAULT_FEED_MJ_PER_MS,
        },
    }

