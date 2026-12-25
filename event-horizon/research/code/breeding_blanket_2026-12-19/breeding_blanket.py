import json
import math
import os

EV_J = 1.602176634e-19
N_A = 6.02214076e23
DAY_S = 86400.0
YEAR_D = 365.0

RECORD = {
    "fusion_GW": 34.7,
    "neutron_GW_record": 27.799,
    "T_burn_kg_day_record": 5.325,
    "D_burn_kg_day_record": 3.556,
    "ship_mass_t": 151696.0,
    "bubble_radius_m": 23.0,
    "attenuation_orders_at_100m": 12.89,
}

E_DT_MEV = 17.6
E_N_MEV = 14.1
PBLI_RHO_KG_M3 = 9500.0
PBLI_LI_WT_FRac = 0.006
STRUCTURE_FRACTION = 0.15
T_HALF_YR = 12.32

DESIGN = {
    "r_inner_m": 5.0,
    "thickness_m": 0.8,
    "coverage": 0.90,
    "pb_mult_extra": 0.30,
    "enrichment_Li6": 0.90,
    "f_Li7": 0.08,
    "p_Li6_capture": 0.85,
    "extraction_loss_fraction": 0.01,
    "startup_days_of_burn": 90.0,
}

CASES = {
    "low": {"coverage": 0.80, "pb_mult_extra": 0.15, "f_Li7": 0.04, "p_Li6_capture": 0.70},
    "design": {"coverage": DESIGN["coverage"], "pb_mult_extra": DESIGN["pb_mult_extra"],
               "f_Li7": DESIGN["f_Li7"], "p_Li6_capture": DESIGN["p_Li6_capture"]},
    "high": {"coverage": 0.95, "pb_mult_extra": 0.40, "f_Li7": 0.12, "p_Li6_capture": 0.92},
}

ENRICHMENT_CASES = {
    "0.30": {"enrichment_Li6": 0.30, "f_Li7": 0.22, "p_Li6_capture": 0.60},
    "0.60": {"enrichment_Li6": 0.60, "f_Li7": 0.15, "p_Li6_capture": 0.75},
    "0.90": {"enrichment_Li6": 0.90, "f_Li7": 0.08, "p_Li6_capture": 0.85},
}


def burn_rates(fusion_GW):
    e_reaction_J = E_DT_MEV * 1.0e6 * EV_J
    reactions_per_s = fusion_GW * 1.0e9 / e_reaction_J
    per_day = reactions_per_s * DAY_S
    return {
        "reactions_per_s": reactions_per_s,
        "neutrons_per_s": reactions_per_s,
        "neutron_GW": fusion_GW * E_N_MEV / E_DT_MEV,
        "D_kg_day": per_day * (2.01410177812e-3 / N_A),
        "T_kg_day": per_day * (3.0160492779e-3 / N_A),
        "He4_kg_day": per_day * (4.00260325413e-3 / N_A),
    }


def shell_volume_m3(r_inner_m, thickness_m):
    return (4.0 / 3.0) * math.pi * ((r_inner_m + thickness_m) ** 3 - r_inner_m ** 3)


def blanket_geometry(r_inner_m, thickness_m):
    vol = shell_volume_m3(r_inner_m, thickness_m)
    pbli_t = vol * PBLI_RHO_KG_M3 / 1000.0
    li_t = pbli_t * PBLI_LI_WT_FRac
    return {
        "r_inner_m": r_inner_m,
        "thickness_m": thickness_m,
        "volume_m3": vol,
        "PbLi_mass_t": pbli_t,
        "structure_allowance_t": pbli_t * STRUCTURE_FRACTION,
        "blanket_system_mass_t": pbli_t * (1.0 + STRUCTURE_FRACTION),
        "Li_inventory_t": li_t,
        "pct_ship_mass_PbLi": 100.0 * pbli_t / RECORD["ship_mass_t"],
        "pct_ship_mass_system": 100.0 * pbli_t * (1.0 + STRUCTURE_FRACTION) / RECORD["ship_mass_t"],
    }


def tbr_model(coverage, pb_mult_extra, f_Li7, p_Li6_capture):
    local = f_Li7 + (1.0 + pb_mult_extra) * p_Li6_capture
    return {"TBR_local": local, "TBR_effective": coverage * local}


def neutron_budget(coverage, pb_mult_extra, f_Li7, p_Li6_capture):
    gap_stream = 1.0 - coverage
    created = coverage * pb_mult_extra
    bred_Li7 = coverage * f_Li7
    bred_Li6 = coverage * (1.0 + pb_mult_extra) * p_Li6_capture
    li6_captures = bred_Li6
    escape = coverage * (1.0 + pb_mult_extra) * (1.0 - p_Li6_capture)
    total_in = coverage + created
    total_out = li6_captures + escape
    return {
        "gap_stream_per_source_n": gap_stream,
        "entering_blanket_per_source_n": coverage,
        "created_by_Pb_n2n_per_source_n": created,
        "bred_via_Li7_per_source_n": bred_Li7,
        "bred_via_Li6_per_source_n": bred_Li6,
        "bred_total_per_source_n": bred_Li7 + bred_Li6,
        "neutrons_consumed_by_Li6_capture": li6_captures,
        "escape_from_blanket_per_source_n": escape,
        "total_escaping_blanket_zone_per_source_n": gap_stream + escape,
        "balance_in": total_in,
        "balance_consumed_plus_escape": total_out,
        "balance_residual": total_in - total_out,
    }


def decay_fraction_per_year():
    return 1.0 - 0.5 ** (1.0 / T_HALF_YR)


def economics(tbr_effective, startup_kg, extraction_loss_fraction):
    burn = burn_rates(RECORD["fusion_GW"])["T_kg_day"]
    bred = tbr_effective * burn
    extraction_loss = extraction_loss_fraction * bred
    decay = startup_kg * decay_fraction_per_year() / YEAR_D
    net = bred - burn - extraction_loss - decay
    out = {
        "TBR_effective": tbr_effective,
        "bred_kg_day": bred,
        "burn_kg_day": burn,
        "extraction_loss_kg_day": extraction_loss,
        "decay_loss_kg_day_at_startup_inventory": decay,
        "net_surplus_kg_day": net,
    }
    if net > 0:
        out["doubling_time_days"] = startup_kg / net
        out["doubling_time_years"] = startup_kg / net / YEAR_D
    else:
        out["doubling_time_days"] = None
        out["doubling_time_years"] = None
        out["inventory_endurance_days"] = startup_kg / abs(net) if net != 0 else None
        out["inventory_endurance_years"] = (startup_kg / abs(net) / YEAR_D) if net != 0 else None
    return out


def breakeven_tbr(startup_kg, extraction_loss_fraction):
    burn = burn_rates(RECORD["fusion_GW"])["T_kg_day"]
    decay = startup_kg * decay_fraction_per_year() / YEAR_D
    return (burn + decay) / (burn * (1.0 - extraction_loss_fraction))


def li6_endurance(blanket, tbr_effective, enrichment):
    burn = burn_rates(RECORD["fusion_GW"])
    case = CASES["design"]
    budget = neutron_budget(case["coverage"], case["pb_mult_extra"], case["f_Li7"], case["p_Li6_capture"])
    li6_share_of_breeding = budget["bred_via_Li6_per_source_n"] / budget["bred_total_per_source_n"]
    bred_atoms_day = tbr_effective * burn["reactions_per_s"] * DAY_S
    li6_atoms_day = li6_share_of_breeding * bred_atoms_day
    li6_kg_day = li6_atoms_day * (6.0151228874e-3 / N_A)
    li6_inventory_kg = blanket["Li_inventory_t"] * 1000.0 * enrichment
    return {
        "Li6_inventory_kg": li6_inventory_kg,
        "Li6_consumption_kg_day": li6_kg_day,
        "Li6_share_of_breeding": li6_share_of_breeding,
        "endurance_days_upper_bound": li6_inventory_kg / li6_kg_day,
        "endurance_years_upper_bound": li6_inventory_kg / li6_kg_day / YEAR_D,
    }


def sensitivity():
    base = dict(CASES["design"])
    rows = {}
    for key, lo, hi in [("coverage", 0.80, 0.95), ("pb_mult_extra", 0.15, 0.40),
                        ("f_Li7", 0.04, 0.12), ("p_Li6_capture", 0.70, 0.92)]:
        for tag, val in [("low", lo), ("high", hi)]:
            p = dict(base)
            p[key] = val
            rows[key + "_" + tag] = tbr_model(**p)["TBR_effective"]
    return rows


def main():
    burn = burn_rates(RECORD["fusion_GW"])
    results = {"record": RECORD, "design_assumptions": DESIGN, "burn_check": burn}

    results["prior_package_reproduction"] = {
        "R5_t0p5": blanket_geometry(5.0, 0.5),
        "R23_t0p5": blanket_geometry(23.0, 0.5),
        "R5_t0p2": blanket_geometry(5.0, 0.2),
        "R5_t1p0": blanket_geometry(5.0, 1.0),
    }

    design_geo = blanket_geometry(DESIGN["r_inner_m"], DESIGN["thickness_m"])
    results["design_blanket"] = design_geo
    results["thickness_sweep_R5"] = {str(t): blanket_geometry(5.0, t) for t in (0.5, 0.8, 1.0)}
    results["radius_sweep_t0p8"] = {str(r): blanket_geometry(r, 0.8) for r in (3.0, 5.0, 10.0)}

    results["tbr_cases"] = {name: tbr_model(**p) for name, p in CASES.items()}
    results["tbr_by_enrichment"] = {}
    for name, e in ENRICHMENT_CASES.items():
        p = {"coverage": DESIGN["coverage"], "pb_mult_extra": DESIGN["pb_mult_extra"],
             "f_Li7": e["f_Li7"], "p_Li6_capture": e["p_Li6_capture"]}
        row = tbr_model(**p)
        row["enrichment_Li6"] = e["enrichment_Li6"]
        results["tbr_by_enrichment"][name] = row
    results["tbr_sensitivity"] = sensitivity()

    d = CASES["design"]
    results["neutron_budget_design"] = neutron_budget(d["coverage"], d["pb_mult_extra"], d["f_Li7"], d["p_Li6_capture"])
    esc = results["neutron_budget_design"]["total_escaping_blanket_zone_per_source_n"]
    results["shielding_interaction"] = {
        "escaping_neutron_fraction_of_source": esc,
        "orders_reduction_neutron_count_basis": -math.log10(esc),
        "orders_required_at_100m_no_blanket_credit": RECORD["attenuation_orders_at_100m"],
        "orders_remaining_if_count_credit_taken": RECORD["attenuation_orders_at_100m"] + math.log10(esc),
        "note": "Shield study takes no blanket credit; the 12.89 orders stands as the requirement and blanket attenuation is unclaimed margin.",
    }

    startup_kg = DESIGN["startup_days_of_burn"] * burn["T_kg_day"]
    results["startup_inventory"] = {
        "days_of_burn_assumed": DESIGN["startup_days_of_burn"],
        "startup_tritium_kg": startup_kg,
        "startup_tritium_t": startup_kg / 1000.0,
    }
    results["breakeven_TBR"] = breakeven_tbr(startup_kg, DESIGN["extraction_loss_fraction"])
    results["economics_by_TBR"] = {}
    for tbr in (0.90, 1.00, results["breakeven_TBR"], 1.05, results["tbr_cases"]["design"]["TBR_effective"], 1.15):
        results["economics_by_TBR"][f"{tbr:.4f}"] = economics(tbr, startup_kg, DESIGN["extraction_loss_fraction"])
    results["economics_cases"] = {name: economics(results["tbr_cases"][name]["TBR_effective"], startup_kg,
                                                   DESIGN["extraction_loss_fraction"]) for name in CASES}
    results["Li6_endurance_design"] = li6_endurance(design_geo, results["tbr_cases"]["design"]["TBR_effective"],
                                                    DESIGN["enrichment_Li6"])
    results["ship_mass_beside"] = {
        "ship_record_total_t_UNCHANGED": RECORD["ship_mass_t"],
        "blanket_system_mass_t": design_geo["blanket_system_mass_t"],
        "beside_total_if_added_t": RECORD["ship_mass_t"] + design_geo["blanket_system_mass_t"],
        "pct_increase_if_added": 100.0 * design_geo["blanket_system_mass_t"] / RECORD["ship_mass_t"],
    }
    results["decay_fraction_per_year"] = decay_fraction_per_year()

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))
    return results


if __name__ == "__main__":
    main()
