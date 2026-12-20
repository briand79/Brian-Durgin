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
)
WEIGHTS = (
    0.10, 0.10, 0.06, 0.05, 0.06,
    0.08, 0.05, 0.05, 0.05, 0.05,
    0.07, 0.10, 0.09, 0.07, 0.09,
)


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
    if law0_harm or law1_harm or all_stop:
        return False
    if isinstance(votes, bool):
        return False
    try:
        count = int(votes)
    except (TypeError, ValueError):
        return False
    return QUORUM_REQUIRED <= count <= QUORUM_SEATS


def _check_num(value, name, positive=False, non_negative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if positive and value <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if non_negative and value < 0.0:
        raise ValueError(f"{name} must be >= 0")


def planetary_hold_timer(ratios, prev_ratios=None, prev_alert_latch=False, prev_calm_ticks=0, required_calm_ticks=3, trip_limit=1.35, reset_limit=1.15, max_step=0.75, spike_mult=1.80, p2w_gain=0.45, p2h_gain=0.40, org2plant_gain=0.35, rock2org_gain=0.30, plant2atmos_gain=0.20, planet2housing_gain=0.25, cascade_boost=0.08):
    if isinstance(prev_calm_ticks, bool) or not isinstance(prev_calm_ticks, int) or prev_calm_ticks < 0:
        raise ValueError("prev_calm_ticks must be a non-negative int")
    _check_num(trip_limit, "trip_limit", positive=True)
    _check_num(reset_limit, "reset_limit", positive=True)
    if trip_limit < reset_limit:
        raise ValueError("trip_limit must be >= reset_limit")
    _check_num(max_step, "max_step", positive=True)
    _check_num(spike_mult, "spike_mult", positive=True)
    for gname, gval in (
        ("p2w_gain", p2w_gain),
        ("p2h_gain", p2h_gain),
        ("org2plant_gain", org2plant_gain),
        ("rock2org_gain", rock2org_gain),
        ("plant2atmos_gain", plant2atmos_gain),
        ("planet2housing_gain", planet2housing_gain),
        ("cascade_boost", cascade_boost),
    ):
        _check_num(gval, gname, non_negative=True)
    state = [False]
    for key in ratios:
        if key not in SECTORS:
            state[0] = True
    if prev_ratios is not None:
        for key in prev_ratios:
            if key not in SECTORS:
                state[0] = True
    spike = False
    raw = []
    for key in SECTORS:
        value = _sanitize(ratios.get(key, 1.0), 1.0, state)
        raw.append(value)
        if prev_ratios is not None and key in prev_ratios:
            prev_state = [False]
            previous = _sanitize(prev_ratios[key], value, prev_state)
            if prev_state[0]:
                state[0] = True
            elif abs(value - previous) > max_step or (previous > 0.05 and value > previous * spike_mult):
                spike = True
    effective = list(raw)
    electric_excess = max(0.0, raw[0] - 1.0)
    p2w = p2w_gain * electric_excess
    p2h = p2h_gain * electric_excess
    effective[1] = min(10.0, raw[1] + p2w)
    effective[5] = min(10.0, raw[5] + p2h)
    rock2org = rock2org_gain * max(0.0, raw[13] - 1.0)
    effective[12] = min(10.0, raw[12] + rock2org)
    org2plant = org2plant_gain * max(0.0, effective[12] - 1.0)
    effective[11] = min(10.0, raw[11] + org2plant)
    plant2atmos = plant2atmos_gain * max(0.0, effective[11] - 1.0)
    effective[14] = min(10.0, raw[14] + plant2atmos)
    planet_excess = max(0.0, max(effective[11], effective[12], effective[13], effective[14]) - 1.0)
    planet2housing = planet2housing_gain * planet_excess
    effective[10] = min(10.0, raw[10] + planet2housing)
    weight_sum = sum(WEIGHTS) or 1.0
    base = sum(value * weight / weight_sum for value, weight in zip(effective, WEIGHTS))
    stressed = sum(1 for value in effective if value > 1.0)
    composite = base + cascade_boost * max(0, stressed - 1)
    peak = max(effective)
    data_quality = state[0]
    required = max(1, int(required_calm_ticks)) if not isinstance(required_calm_ticks, bool) else 3
    calm_now = peak <= reset_limit and composite <= reset_limit and not spike and not data_quality
    should_trip = peak > trip_limit or composite > trip_limit or spike
    if should_trip:
        latch = True
        calm_count = 0
    elif prev_alert_latch:
        if calm_now:
            prior = max(0, int(prev_calm_ticks)) if not isinstance(prev_calm_ticks, bool) else 0
            calm_count = prior + 1
            if calm_count >= required:
                latch = False
                calm_count = 0
            else:
                latch = True
        else:
            latch = True
            calm_count = 0
    else:
        latch = False
        calm_count = 0
    slots = {
        0x2F: round(composite, 4),
        0x62: round(p2w, 4),
        0x63: round(p2h, 4),
        0x66: round(org2plant, 4),
        0x67: round(rock2org, 4),
        0x68: round(plant2atmos, 4),
        0x69: round(planet2housing, 4),
        0xAF: 1.0 if data_quality else 0.0,
        0xB0: 1.0 if spike else 0.0,
        0xB1: 1.0 if latch else 0.0,
        0xB2: float(calm_count),
        0xB3: 0.0,
    }
    for index, pair in enumerate(zip(raw, effective)):
        slots[0x00 + index] = round(pair[0], 4)
        slots[0x20 + index] = round(pair[1], 4)
        slots[0xA0 + index] = 1.0 if pair[1] > 1.0 else 0.0
    return {
        "slots": slots,
        "register_map": "PH",
        "composite": round(composite, 4),
        "peak": round(peak, 4),
        "data_quality_flag": bool(data_quality),
        "spike_flag": bool(spike),
        "alert_latch": bool(latch),
        "calm_ticks": int(calm_count),
        "required_calm_ticks": int(required),
        "trip_limit": float(trip_limit),
        "reset_limit": float(reset_limit),
        "all_stop_request": False,
        "science_node": SCIENCE_NODE,
        "advisory_only": True,
        "utility_control": False,
    }
