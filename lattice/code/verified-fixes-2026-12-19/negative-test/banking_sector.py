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
SECTORS = (
    "electric", "water", "sewer", "trash", "gas",
    "hospitals", "police", "fire", "military", "transport_comms",
    "housing", "plants", "organics", "rocks", "atmosphere",
    "markets", "banking", "chips", "computers",
)
CORROBORATION_ONLY = (15, 16, 17, 18)
WEIGHTS = (
    0.10, 0.10, 0.06, 0.05, 0.06,
    0.08, 0.05, 0.05, 0.05, 0.05,
    0.07, 0.10, 0.09, 0.07, 0.09, 0.08, 0.08, 0.08, 0.08,
)
BANKING_INPUTS = (
    "payment_rails", "deposit_liquidity", "card_network",
    "atm_branch", "credit_losses", "settlement", "cyber_fraud",
)
BANKING_WEIGHTS = (0.20, 0.18, 0.16, 0.10, 0.14, 0.12, 0.10)
CHIP_INPUTS = (
    "rtl_health", "red_team", "board_erc", "u9_bridge",
    "thermal", "power_rail", "tamper",
)
CHIP_WEIGHTS = (0.20, 0.18, 0.14, 0.14, 0.12, 0.12, 0.10)
COMPUTER_INPUTS = (
    "windows", "linux", "android", "apple", "ai_os",
    "malware", "patching",
)
COMPUTER_WEIGHTS = (0.16, 0.16, 0.14, 0.14, 0.16, 0.14, 0.10)
GALACTUS_OS_SURFACES = ("Windows", "Linux", "Android", "Apple", "AI OS")
CHIP_RTL_PASS = 361
CHIP_RTL_FAIL = 0
CHIP_RED_TEAM = 57
EMV_READERS_UNCHANGED = True
NEW_CHIP = False
NEW_READER = False
ADMIN_KEY_HARDWARE = "Nitrokey USB"

def _sanitize(value, fallback, state):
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
    return max(0.0, min(10.0, number))

def intervention_allowed(law0_harm, law1_harm, all_stop, votes):
    if law0_harm or law1_harm or all_stop or isinstance(votes, bool):
        return False
    try:
        count = int(votes)
    except (TypeError, ValueError):
        return False
    return QUORUM_REQUIRED <= count <= QUORUM_SEATS

def _stress_index(inputs, keys, weights, state):
    if inputs is None:
        return 1.0
    for key in inputs:
        if key not in keys:
            state[0] = True
    values = [_sanitize(inputs.get(k, 1.0), 1.0, state) for k in keys]
    weighted = sum(v * w for v, w in zip(values, weights)) / sum(weights)
    return min(10.0, weighted + 0.10 * max(0.0, max(values) - 1.0))

def banking_stress_index(banking_inputs, state=None):
    return _stress_index(banking_inputs, BANKING_INPUTS, BANKING_WEIGHTS, state if state is not None else [False])

def chip_stress_index(chip_inputs, state=None):
    return _stress_index(chip_inputs, CHIP_INPUTS, CHIP_WEIGHTS, state if state is not None else [False])

def computer_stress_index(computer_inputs, state=None):
    return _stress_index(computer_inputs, COMPUTER_INPUTS, COMPUTER_WEIGHTS, state if state is not None else [False])

def _check_cfg(value, name, positive=False, non_negative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if positive and value <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if non_negative and value < 0.0:
        raise ValueError(f"{name} must be >= 0")


def banking_sector(ratios, prev_ratios=None, banking_inputs=None, chip_inputs=None, computer_inputs=None, prev_alert_latch=False, prev_calm_ticks=0, required_calm_ticks=3, trip_limit=1.35, reset_limit=1.15, max_step=0.75, spike_mult=1.80, cascade_boost=0.08):
    _check_cfg(trip_limit, "trip_limit", positive=True)
    _check_cfg(reset_limit, "reset_limit", positive=True)
    if trip_limit < reset_limit:
        raise ValueError("trip_limit must be >= reset_limit")
    _check_cfg(max_step, "max_step", positive=True)
    _check_cfg(spike_mult, "spike_mult", positive=True)
    _check_cfg(cascade_boost, "cascade_boost", non_negative=True)
    state = [False]
    for source in (ratios, prev_ratios or {}):
        for key in source:
            if key not in SECTORS:
                state[0] = True
    spike = False
    financial_spike = False
    raw = []
    for index, key in enumerate(SECTORS):
        value = _sanitize(ratios.get(key, 1.0), 1.0, state)
        raw.append(value)
        if prev_ratios is not None and key in prev_ratios:
            prev_state = [False]
            previous = _sanitize(prev_ratios[key], value, prev_state)
            if prev_state[0]:
                state[0] = True
            elif abs(value - previous) > max_step or (previous > 0.05 and value > previous * spike_mult):
                if index in CORROBORATION_ONLY:
                    financial_spike = True
                else:
                    spike = True
    bank_index = banking_stress_index(banking_inputs, state) if banking_inputs is not None else raw[16]
    if banking_inputs is not None:
        raw[16] = bank_index
    chip_index = chip_stress_index(chip_inputs, state) if chip_inputs is not None else raw[17]
    if chip_inputs is not None:
        raw[17] = chip_index
    computer_index = computer_stress_index(computer_inputs, state) if computer_inputs is not None else raw[18]
    if computer_inputs is not None:
        raw[18] = computer_index
    effective = list(raw)
    electric_excess = max(0.0, raw[0] - 1.0)
    effective[1] = min(10.0, raw[1] + 0.45 * electric_excess)
    effective[5] = min(10.0, raw[5] + 0.40 * electric_excess)
    effective[12] = min(10.0, raw[12] + 0.30 * max(0.0, raw[13] - 1.0))
    effective[11] = min(10.0, raw[11] + 0.35 * max(0.0, effective[12] - 1.0))
    effective[14] = min(10.0, raw[14] + 0.20 * max(0.0, effective[11] - 1.0))
    planet_excess = max(0.0, max(effective[11], effective[12], effective[13], effective[14]) - 1.0)
    effective[10] = min(10.0, raw[10] + 0.25 * planet_excess)
    inbound = 0.20 * max(0.0, effective[10] - 1.0) + 0.15 * max(0.0, max(effective[0], effective[1], effective[4]) - 1.0) + 0.15 * max(0.0, effective[11] - 1.0)
    effective[15] = min(10.0, raw[15] + inbound)
    effective[16] = min(10.0, raw[16] + inbound)
    effective[17] = min(10.0, raw[17] + 0.10 * max(0.0, max(effective[0], effective[9]) - 1.0))
    effective[18] = min(10.0, raw[18] + 0.10 * max(0.0, max(effective[0], effective[9]) - 1.0))
    stressed_others = sum(1 for v in effective[:15] if v > 1.0)
    peak_others = max(effective[:15])
    corroborated = stressed_others >= 2 or peak_others > trip_limit
    financial_excess = max(0.0, max(effective[15], effective[16], effective[17], effective[18]) - 1.0) if corroborated else 0.0
    cascade = {
        "housing": 0.25 * financial_excess,
        "electric": 0.15 * financial_excess,
        "gas": 0.15 * financial_excess,
        "transport_comms": 0.10 * financial_excess,
        "plants": 0.10 * financial_excess,
    }
    for key, delta in cascade.items():
        i = SECTORS.index(key)
        effective[i] = min(10.0, effective[i] + delta)
    composite_values = list(effective)
    if not corroborated:
        composite_values[15] = 1.0
        composite_values[16] = 1.0
        composite_values[17] = 1.0
        composite_values[18] = 1.0
    base = sum(v * w for v, w in zip(composite_values, WEIGHTS)) / sum(WEIGHTS)
    stressed = sum(1 for v in composite_values if v > 1.0)
    composite = base + cascade_boost * max(0, stressed - 1)
    peak = max(effective[:15])
    required = max(1, int(required_calm_ticks)) if not isinstance(required_calm_ticks, bool) else 3
    calm_now = peak <= reset_limit and composite <= reset_limit and not spike and not (financial_spike and corroborated) and not state[0]
    should_trip = peak > trip_limit or composite > trip_limit or spike or (financial_spike and corroborated)
    if should_trip:
        latch, calm_count = True, 0
    elif prev_alert_latch:
        if calm_now:
            calm_count = (max(0, int(prev_calm_ticks)) if not isinstance(prev_calm_ticks, bool) else 0) + 1
            latch = calm_count < required
            if not latch:
                calm_count = 0
        else:
            latch, calm_count = True, 0
    else:
        latch, calm_count = False, 0
    slots = {
        0x30: round(composite, 4), 0x72: round(bank_index, 4), 0x75: round(chip_index, 4), 0x76: round(computer_index, 4),
        0x73: round(inbound, 4), 0x74: round(cascade["housing"], 4),
        0xB0: 1.0 if state[0] else 0.0, 0xB1: 1.0 if spike else 0.0,
        0xB2: 1.0 if latch else 0.0, 0xB3: float(calm_count),
        0xB4: 0.0, 0xB5: 1.0 if corroborated else 0.0,
        0xB6: float(stressed_others), 0xB7: 1.0 if financial_spike else 0.0,
        0xB9: 1.0,
    }
    for index, pair in enumerate(zip(raw, effective)):
        slots[index] = round(pair[0], 4)
        slots[0x20 + index] = round(pair[1], 4)
        slots[0xA0 + index] = 1.0 if pair[1] > 1.0 else 0.0
    return {
        "slots": slots, "register_map": "BK", "composite": round(composite, 4),
        "peak": round(peak, 4), "banking_index": round(bank_index, 4),
        "banking_effective": round(effective[16], 4),
        "markets_effective": round(effective[15], 4),
        "chip_index": round(chip_index, 4), "chips_effective": round(effective[17], 4),
        "computer_index": round(computer_index, 4), "computers_effective": round(effective[18], 4),
        "galactus_os_surfaces": GALACTUS_OS_SURFACES,
        "chip_rtl": "361/0", "chip_red_team": "57/57",
        "data_quality_flag": bool(state[0]), "spike_flag": bool(spike),
        "financial_spike_flag": bool(financial_spike),
        "financial_corroborated": bool(corroborated),
        "stressed_others": int(stressed_others), "peak_others": round(peak_others, 4),
        "alert_latch": bool(latch), "calm_ticks": int(calm_count),
        "all_stop_request": False, "science_node": SCIENCE_NODE,
        "advisory_only": True, "utility_control": False, "trading": False,
        "financial_advice": False, "emv_readers_unchanged": EMV_READERS_UNCHANGED,
        "new_chip": NEW_CHIP, "new_reader": NEW_READER,
        "admin_key_hardware": ADMIN_KEY_HARDWARE,
        "notification_dry_run": True, "contact_attempted": False,
    }
