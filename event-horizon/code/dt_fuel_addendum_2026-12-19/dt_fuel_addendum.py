import json
import math
import os

FUSION_GW_RECORD = 34.7
LEDGER_GW_RECORD = 54.033
LEDGER_GW_EXACT = 54.03375
CRYSTAL_GW = 19.33375
CRYSTALS = 20
BUS_KV = 10.0
REACTION_MEV = 17.6
NEUTRON_MEV = 14.1
ALPHA_MEV = 3.5
EV_J = 1.602176634e-19
AMU_KG = 1.66053906660e-27
AVOGADRO = 6.02214076e23
MASS_AMU = {"deuterium": 2.014101778, "tritium": 3.016049282, "helium4": 4.002603254, "neutron": 1.008664916}
DAYS_PER_YEAR = 365.0
SECONDS_PER_YEAR = 365.25 * 86400
TRITIUM_HALF_LIFE_YR = 12.32
TRITIUM_MEAN_BETA_KEV = 5.7
TBR_DESIGN = 1.0665
TBR_LOW = 0.676
EXTRACTION_LOSS_FRACTION = 0.01
STARTUP_DAYS_OF_BURN = 90.0
BUBBLE_RADIUS_M = 23.0


def reactions_per_second(power_gw):
    return power_gw * 1e9 / (REACTION_MEV * 1e6 * EV_J)


def kg_per_day(rate, species):
    return rate * MASS_AMU[species] * AMU_KG * 86400


def bus_current_ka(power_gw, bus_kv):
    if bus_kv <= 0:
        raise ValueError("bus voltage must be positive")
    return power_gw * 1e3 / bus_kv


def wall_loading_mw_per_m2(neutron_gw, radius_m):
    return neutron_gw * 1e3 / (4 * math.pi * radius_m ** 2)


def radius_for_loading_m(neutron_gw, loading_mw_per_m2):
    return math.sqrt(neutron_gw * 1e3 / (4 * math.pi * loading_mw_per_m2))


def decay_fraction_per_year():
    return 1 - 2 ** (-1 / TRITIUM_HALF_LIFE_YR)


def tritium_decay_heat_w_per_kg():
    atoms_per_kg = 1000 / MASS_AMU["tritium"] * AVOGADRO
    decay_constant = math.log(2) / (TRITIUM_HALF_LIFE_YR * SECONDS_PER_YEAR)
    return atoms_per_kg * decay_constant * TRITIUM_MEAN_BETA_KEV * 1e3 * EV_J


def blanket_balance(tbr_effective, burn_kg_day, startup_kg):
    bred = tbr_effective * burn_kg_day
    extraction = EXTRACTION_LOSS_FRACTION * bred
    decay = decay_fraction_per_year() * startup_kg / DAYS_PER_YEAR
    net = bred - extraction - burn_kg_day - decay
    return {"bred_kg_day": bred, "extraction_loss_kg_day": extraction, "decay_loss_kg_day": decay, "net_kg_day": net}


def breakeven_tbr(burn_kg_day, startup_kg):
    decay = decay_fraction_per_year() * startup_kg / DAYS_PER_YEAR
    return (burn_kg_day + decay) / ((1 - EXTRACTION_LOSS_FRACTION) * burn_kg_day)


def compute():
    rate = reactions_per_second(FUSION_GW_RECORD)
    burn = {name: kg_per_day(rate, name) for name in MASS_AMU}
    neutron_gw = FUSION_GW_RECORD * NEUTRON_MEV / REACTION_MEV
    alpha_gw = FUSION_GW_RECORD * ALPHA_MEV / REACTION_MEV
    flux_23m = rate / (4 * math.pi * BUBBLE_RADIUS_M ** 2)
    startup_kg = STARTUP_DAYS_OF_BURN * burn["tritium"]
    design = blanket_balance(TBR_DESIGN, burn["tritium"], startup_kg)
    low = blanket_balance(TBR_LOW, burn["tritium"], startup_kg)
    unity = blanket_balance(1.0, burn["tritium"], startup_kg)
    decay_heat = tritium_decay_heat_w_per_kg()
    orig_rate = reactions_per_second(LEDGER_GW_RECORD)
    orig_burn = {name: kg_per_day(orig_rate, name) for name in MASS_AMU}
    orig_neutron_gw = LEDGER_GW_RECORD * NEUTRON_MEV / REACTION_MEV
    result = {
        "fusion_gw_record": FUSION_GW_RECORD,
        "ledger_gw_record": LEDGER_GW_RECORD,
        "ledger_gw_exact": LEDGER_GW_EXACT,
        "crystal_gw": CRYSTAL_GW,
        "crystals": CRYSTALS,
        "reactions_per_second": rate,
        "neutron_power_gw": neutron_gw,
        "alpha_power_gw": alpha_gw,
        "kg_per_day": burn,
        "kg_per_year_365d": {name: burn[name] * DAYS_PER_YEAR for name in MASS_AMU},
        "neutron_flux_at_23m_per_m2_s": flux_23m,
        "wall_loading_mw_per_m2": {str(r): wall_loading_mw_per_m2(neutron_gw, r) for r in (2, 5, 10, 23)},
        "radius_for_1_mw_per_m2_m": radius_for_loading_m(neutron_gw, 1.0),
        "bus_kv_ruled": BUS_KV,
        "bus_total_ka": bus_current_ka(LEDGER_GW_RECORD, BUS_KV),
        "bus_core_ka": bus_current_ka(FUSION_GW_RECORD, BUS_KV),
        "bus_per_crystal_ka": bus_current_ka(0.9666875, BUS_KV),
        "tritium_half_life_yr": TRITIUM_HALF_LIFE_YR,
        "decay_fraction_per_year": decay_fraction_per_year(),
        "decay_heat_w_per_kg": decay_heat,
        "startup_inventory_kg": startup_kg,
        "startup_decay_kg_per_day": decay_fraction_per_year() * startup_kg / DAYS_PER_YEAR,
        "startup_decay_heat_kw": decay_heat * startup_kg / 1000,
        "stored_inventory_kg_after_years": {str(y): startup_kg * 2 ** (-y / TRITIUM_HALF_LIFE_YR) for y in (0, 1, 5, 10)},
        "tbr_design_estimate": TBR_DESIGN,
        "tbr_low_estimate": TBR_LOW,
        "breakeven_tbr": breakeven_tbr(burn["tritium"], startup_kg),
        "blanket_design_case": design,
        "blanket_low_case": low,
        "blanket_unity_case": unity,
        "doubling_time_years_design": startup_kg / design["net_kg_day"] / DAYS_PER_YEAR,
        "endurance_years_low_case": startup_kg / abs(low["net_kg_day"]) / DAYS_PER_YEAR,
        "endurance_years_unity_case": startup_kg / abs(unity["net_kg_day"]) / DAYS_PER_YEAR,
        "original_addendum_premise": {
            "fusion_gw_assumed": LEDGER_GW_RECORD,
            "tritium_kg_day": orig_burn["tritium"],
            "deuterium_kg_day": orig_burn["deuterium"],
            "neutron_power_gw": orig_neutron_gw,
            "alpha_power_gw": LEDGER_GW_RECORD * ALPHA_MEV / REACTION_MEV,
            "radius_for_1_mw_per_m2_m": radius_for_loading_m(orig_neutron_gw, 1.0),
            "scale_factor_to_record": FUSION_GW_RECORD / LEDGER_GW_RECORD,
        },
        "source_open": True,
        "manufacturing_closed": True,
    }
    return result


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), "w") as handle:
        json.dump(compute(), handle, indent=2, sort_keys=True)
