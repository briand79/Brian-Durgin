import math

OMEGA_SR = 4.0 * math.pi
PSI0_HZ = 1000.0
GAMMA_SYNC = 0.05
TAU_SYNC_S = 20.0
ELL0_M = 1.0
UDP_PORT = 50255
SOL_NODE = 0
SCIENCE_NODE = 255
QUORUM_REQUIRED = 7
QUORUM_SEATS = 11
CAP_HOUSING = 0.30
CAP_ELECTRIC = 0.03
CAP_WATER = 0.015
CAP_SEWER = 0.015
CAP_TRASH = 0.01
CAP_GAS = 0.015
CAP_NO_GAS = 0.37
CAP_WITH_GAS = 0.385
DEFAULT_WEIGHTS = {
    "electric": 0.15,
    "water": 0.14,
    "sewer": 0.09,
    "trash": 0.06,
    "gas": 0.08,
    "hospitals": 0.11,
    "police": 0.07,
    "fire": 0.07,
    "military": 0.07,
    "transport_comms": 0.06,
    "housing": 0.06,
}
SECTORS = tuple(DEFAULT_WEIGHTS.keys())


def _sanitize(value, fallback, lo, hi, state):
    if isinstance(value, bool):
        state[0] = True
        return fallback
    try:
        number = float(value)
    except (TypeError, ValueError):
        state[0] = True
        return fallback
    if not math.isfinite(number):
        state[0] = True
        return fallback
    if number < 0.0 or number > 100000.0:
        state[0] = True
    return max(lo, min(hi, number))


def intervention_allowed(law0_harm, law1_harm, all_stop, votes):
    if law0_harm or law1_harm or all_stop:
        return False
    if isinstance(votes, bool):
        return False
    try:
        count = int(votes)
    except (TypeError, ValueError):
        return False
    return QUORUM_REQUIRED <= count <= QUORUM_SEATS


def _check_cfg(value, name, positive=False, non_negative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if positive and value <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if non_negative and value < 0.0:
        raise ValueError(f"{name} must be >= 0")


def zero_barrier_burden(raw_inputs, weights=None, include_gas=True, cap_share=None, p2w_gain=0.45, p2h_gain=0.40, w2s_gain=0.30, f2e_gain=0.25, cascade_boost=0.10, alert_limit=1.35, housing_floor=1.05, gas_floor=1.0):
    for name, val in (("p2w_gain", p2w_gain), ("p2h_gain", p2h_gain), ("w2s_gain", w2s_gain), ("f2e_gain", f2e_gain), ("cascade_boost", cascade_boost)):
        _check_cfg(val, name, non_negative=True)
    for name, val in (("alert_limit", alert_limit), ("housing_floor", housing_floor), ("gas_floor", gas_floor)):
        _check_cfg(val, name, positive=True)
    state = [False]
    known = {
        "gross_monthly_income", "housing_cost_mo", "elec_bill_mo", "water_bill_mo",
        "sewer_bill_mo", "trash_bill_mo", "gas_bill_mo", "peak_mw", "firm_cap_mw",
        "grid_target_util", "saidi_hr", "saidi_base_hr", "water_demand_mgd",
        "water_cap_mgd", "water_target_util", "water_loss_pct", "water_loss_base_pct",
        "sewer_flow_mgd", "sewer_cap_mgd", "sewer_target_util", "sewer_overflows",
        "sewer_overflow_base", "trash_tons", "trash_cap_tons", "trash_target_util",
        "trash_delay_days", "trash_delay_base_days", "gas_ratio", "housing_ratio",
        "hospitals_ratio", "police_ratio", "fire_ratio", "military_ratio",
        "transport_comms_ratio",
    }
    for key in raw_inputs:
        if key not in known:
            state[0] = True
    def get(key, fallback, lo=0.0, hi=1000000.0):
        if key not in raw_inputs:
            return fallback
        return _sanitize(raw_inputs[key], fallback, lo, hi, state)
    income = get("gross_monthly_income", 0.0)
    housing = get("housing_cost_mo", 0.0)
    electric_bill = get("elec_bill_mo", 0.0)
    water_bill = get("water_bill_mo", 0.0)
    sewer_bill = get("sewer_bill_mo", 0.0)
    trash_bill = get("trash_bill_mo", 0.0)
    gas_bill = get("gas_bill_mo", 0.0) if include_gas else 0.0
    if cap_share is None:
        cap = CAP_WITH_GAS if include_gas else CAP_NO_GAS
    else:
        cap = _sanitize(cap_share, CAP_WITH_GAS if include_gas else CAP_NO_GAS, 0.05, 0.90, state)
    combined = housing + electric_bill + water_bill + sewer_bill + trash_bill + gas_bill
    if income > 0.0:
        share = min(10.0, combined / income)
        r_electric = min(10.0, electric_bill / (income * CAP_ELECTRIC))
        r_water = min(10.0, water_bill / (income * CAP_WATER))
        r_sewer = min(10.0, sewer_bill / (income * CAP_SEWER))
        r_trash = min(10.0, trash_bill / (income * CAP_TRASH))
        r_gas = min(10.0, gas_bill / (income * CAP_GAS)) if include_gas else 0.0
        r_housing = min(10.0, housing / (income * CAP_HOUSING))
    else:
        state[0] = True
        share = 0.0
        r_electric = r_water = r_sewer = r_trash = r_gas = r_housing = 0.0
    burden = min(10.0, share / cap)
    peak_mw = get("peak_mw", 800.0)
    firm_cap = get("firm_cap_mw", 1000.0, 1.0)
    grid_util = get("grid_target_util", 0.85, 0.1, 1.0)
    saidi = get("saidi_hr", 2.0)
    saidi_base = get("saidi_base_hr", 2.5, 0.1)
    z_electric = min(10.0, max(peak_mw / (firm_cap * grid_util), saidi / saidi_base, r_electric))
    water_dem = get("water_demand_mgd", 80.0)
    water_cap = get("water_cap_mgd", 110.0, 1.0)
    water_util = get("water_target_util", 0.80, 0.1, 1.0)
    water_loss = get("water_loss_pct", 12.0)
    water_loss_base = get("water_loss_base_pct", 15.0, 1.0)
    z_water = min(10.0, max(water_dem / (water_cap * water_util), water_loss / water_loss_base, r_water))
    sewer_flow = get("sewer_flow_mgd", 65.0)
    sewer_cap = get("sewer_cap_mgd", 100.0, 1.0)
    sewer_util = get("sewer_target_util", 0.80, 0.1, 1.0)
    overflows = get("sewer_overflows", 0.0)
    overflow_base = get("sewer_overflow_base", 1.0, 0.5)
    z_sewer = min(10.0, max(sewer_flow / (sewer_cap * sewer_util), (overflows + 0.1) / (overflow_base + 0.1), r_sewer))
    trash_tons = get("trash_tons", 900.0)
    trash_cap = get("trash_cap_tons", 1200.0, 1.0)
    trash_util = get("trash_target_util", 0.85, 0.1, 1.0)
    trash_delay = get("trash_delay_days", 0.0)
    trash_delay_base = get("trash_delay_base_days", 1.0, 0.5)
    z_trash = min(10.0, max(trash_tons / (trash_cap * trash_util), (trash_delay + 0.1) / (trash_delay_base + 0.1), r_trash))
    z_gas = min(10.0, max(get("gas_ratio", gas_floor, 0.0, 10.0), r_gas))
    z_housing = min(10.0, max(get("housing_ratio", housing_floor, 0.0, 10.0), r_housing))
    raw = [
        z_electric, z_water, z_sewer, z_trash, z_gas,
        min(10.0, get("hospitals_ratio", 0.95, 0.0, 10.0)),
        min(10.0, get("police_ratio", 0.90, 0.0, 10.0)),
        min(10.0, get("fire_ratio", 0.90, 0.0, 10.0)),
        min(10.0, get("military_ratio", 0.85, 0.0, 10.0)),
        min(10.0, get("transport_comms_ratio", 0.92, 0.0, 10.0)),
        z_housing,
    ]
    electric_excess = max(0.0, raw[0] - 1.0)
    p2w = p2w_gain * electric_excess
    p2h = p2h_gain * electric_excess
    effective = list(raw)
    effective[1] = min(10.0, raw[1] + p2w)
    effective[5] = min(10.0, raw[5] + p2h)
    w2s = w2s_gain * max(0.0, effective[1] - 1.0)
    effective[2] = min(10.0, raw[2] + w2s)
    f2e = f2e_gain * max(0.0, raw[4] - 1.0)
    effective[6] = min(10.0, raw[6] + f2e)
    effective[7] = min(10.0, raw[7] + f2e)
    chosen = weights or DEFAULT_WEIGHTS
    weight_values = []
    for sector in SECTORS:
        value = chosen.get(sector, 0.0)
        weight_values.append(max(0.0, _sanitize(value, 0.0, 0.0, 10.0, state)))
    weight_sum = sum(weight_values) or 1.0
    normalized = [value / weight_sum for value in weight_values]
    base = sum(value * weight for value, weight in zip(effective, normalized))
    stressed = sum(1 for value in effective if value > 1.0)
    composite = base + cascade_boost * max(0, stressed - 1)
    peak = max(effective)
    alert = peak > alert_limit or composite > alert_limit or burden > alert_limit
    slots = {
        0x2B: round(composite, 4),
        0x40: round(r_electric, 4),
        0x41: round(r_water, 4),
        0x42: round(r_sewer, 4),
        0x43: round(r_trash, 4),
        0x44: round(r_gas, 4),
        0x45: round(r_housing, 4),
        0x60: round(share, 4),
        0x61: round(burden, 4),
        0x62: round(p2w, 4),
        0x63: round(p2h, 4),
        0x64: round(w2s, 4),
        0x65: round(f2e, 4),
        0xAB: 1.0 if state[0] else 0.0,
        0xAC: 1.0 if burden > 1.0 else 0.0,
        0xAD: 1.0 if alert else 0.0,
        0xAE: 0.0,
    }
    for index, pair in enumerate(zip(raw, effective)):
        slots[0x00 + index] = round(pair[0], 4)
        slots[0x20 + index] = round(pair[1], 4)
        slots[0xA0 + index] = 1.0 if pair[1] > 1.0 else 0.0
    return {
        "slots": slots,
        "register_map": "ZB",
        "cap_share": cap,
        "include_gas": bool(include_gas),
        "data_quality_flag": bool(state[0]),
        "burden_over_cap": burden > 1.0,
        "alert": bool(alert),
        "all_stop_request": False,
        "science_node": SCIENCE_NODE,
        "advisory_only": True,
        "utility_control": False,
    }
