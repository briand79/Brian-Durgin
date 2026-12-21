import math

import breeding_blanket as bb


def test_burn_reproduces_record_tritium():
    b = bb.burn_rates(34.7)
    assert abs(b["T_kg_day"] - 5.325) < 0.001


def test_burn_reproduces_record_deuterium():
    b = bb.burn_rates(34.7)
    assert abs(b["D_kg_day"] - 3.556) < 0.001


def test_neutron_power_reproduces_record():
    b = bb.burn_rates(34.7)
    assert abs(b["neutron_GW"] - 27.799) < 0.001


def test_prior_package_shell_volume_r5_t05():
    g = bb.blanket_geometry(5.0, 0.5)
    assert abs(g["volume_m3"] - 173.311) < 0.01


def test_prior_package_pbli_mass_r5_t05():
    g = bb.blanket_geometry(5.0, 0.5)
    assert abs(g["PbLi_mass_t"] - 1646.5) < 0.1


def test_prior_package_pbli_mass_r23_t05():
    g = bb.blanket_geometry(23.0, 0.5)
    assert abs(g["PbLi_mass_t"] - 32267.6) < 0.5


def test_design_blanket_mass_and_lithium():
    g = bb.blanket_geometry(bb.DESIGN["r_inner_m"], bb.DESIGN["thickness_m"])
    assert abs(g["PbLi_mass_t"] - 2790.0) < 0.5
    assert abs(g["Li_inventory_t"] - 16.74) < 0.01


def test_blanket_mass_monotonic_in_thickness():
    m = [bb.blanket_geometry(5.0, t)["PbLi_mass_t"] for t in (0.2, 0.5, 0.8, 1.0)]
    assert all(m[i] < m[i + 1] for i in range(len(m) - 1))


def test_tbr_local_formula():
    r = bb.tbr_model(1.0, 0.30, 0.08, 0.85)
    assert abs(r["TBR_local"] - (0.08 + 1.30 * 0.85)) < 1e-12
    assert abs(r["TBR_effective"] - r["TBR_local"]) < 1e-12


def test_design_tbr_estimate_above_one_below_local():
    r = bb.tbr_model(**bb.CASES["design"])
    assert 1.0 < r["TBR_effective"] < r["TBR_local"]
    assert abs(r["TBR_effective"] - 1.0665) < 1e-9


def test_tbr_cases_ordering():
    lo = bb.tbr_model(**bb.CASES["low"])["TBR_effective"]
    de = bb.tbr_model(**bb.CASES["design"])["TBR_effective"]
    hi = bb.tbr_model(**bb.CASES["high"])["TBR_effective"]
    assert lo < 1.0 < de < hi


def test_enrichment_sweep_ordering():
    vals = [bb.tbr_model(coverage=0.90, pb_mult_extra=0.30, f_Li7=e["f_Li7"],
                         p_Li6_capture=e["p_Li6_capture"])["TBR_effective"]
            for e in bb.ENRICHMENT_CASES.values()]
    assert vals[0] < vals[1] < vals[2]
    assert vals[0] < 1.0


def test_neutron_budget_closes():
    bud = bb.neutron_budget(**bb.CASES["design"])
    assert abs(bud["balance_residual"]) < 1e-9


def test_bred_total_equals_tbr_effective():
    bud = bb.neutron_budget(**bb.CASES["design"])
    tbr = bb.tbr_model(**bb.CASES["design"])["TBR_effective"]
    assert abs(bud["bred_total_per_source_n"] - tbr) < 1e-9


def test_escaping_fraction_design():
    bud = bb.neutron_budget(**bb.CASES["design"])
    esc = bud["total_escaping_blanket_zone_per_source_n"]
    assert 0.0 < esc < 1.0
    assert abs(esc - 0.2755) < 1e-9


def test_shielding_count_credit_under_one_order():
    bud = bb.neutron_budget(**bb.CASES["design"])
    orders = -math.log10(bud["total_escaping_blanket_zone_per_source_n"])
    assert 0.0 < orders < 1.0


def test_startup_inventory_ninety_days():
    burn = bb.burn_rates(34.7)["T_kg_day"]
    assert abs(90.0 * burn - 479.24) < 0.05


def test_breakeven_tbr_between_one_and_design():
    be = bb.breakeven_tbr(479.24, 0.01)
    de = bb.tbr_model(**bb.CASES["design"])["TBR_effective"]
    assert 1.0 < be < de


def test_economics_design_positive_surplus_and_doubling():
    burn = bb.burn_rates(34.7)["T_kg_day"]
    startup = 90.0 * burn
    e = bb.economics(bb.tbr_model(**bb.CASES["design"])["TBR_effective"], startup, 0.01)
    assert e["net_surplus_kg_day"] > 0
    assert e["doubling_time_years"] > 1.0


def test_economics_at_tbr_one_declines():
    burn = bb.burn_rates(34.7)["T_kg_day"]
    startup = 90.0 * burn
    e = bb.economics(1.00, startup, 0.01)
    assert e["net_surplus_kg_day"] < 0
    assert e["doubling_time_years"] is None


def test_decay_fraction_per_year():
    assert abs(bb.decay_fraction_per_year() - 0.0547) < 0.0005


def test_li6_endurance_design():
    g = bb.blanket_geometry(bb.DESIGN["r_inner_m"], bb.DESIGN["thickness_m"])
    tbr = bb.tbr_model(**bb.CASES["design"])["TBR_effective"]
    e = bb.li6_endurance(g, tbr, 0.90)
    assert abs(e["Li6_inventory_kg"] - 15066.0) < 5.0
    assert e["endurance_years_upper_bound"] > 1.0


def test_ship_record_total_unchanged_variable():
    assert bb.RECORD["ship_mass_t"] == 151696.0
