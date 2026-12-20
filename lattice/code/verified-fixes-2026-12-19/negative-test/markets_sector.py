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
    "housing", "plants", "organics", "rocks", "atmosphere", "markets",
)
WEIGHTS = (
    0.10, 0.10, 0.06, 0.05, 0.06,
    0.08, 0.05, 0.05, 0.05, 0.05,
    0.07, 0.10, 0.09, 0.07, 0.09, 0.08,
)
MARKET_INPUTS = (
    "liquidity", "volatility", "credit", "settlement",
    "commodity_food", "commodity_energy", "housing_finance",
)
MARKET_WEIGHTS = (0.18, 0.16, 0.18, 0.14, 0.12, 0.12, 0.10)

ALERT_ENDPOINT_BANDS = (
    {"band": "Command", "acts": "1-15", "ip_range": "192.168.8.1-15", "port": UDP_PORT, "endpoint": "USER_SUPPLY"},
    {"band": "Monitoring", "acts": "16-95", "ip_range": "192.168.16.16-95", "port": UDP_PORT, "endpoint": "USER_SUPPLY"},
    {"band": "Intervention", "acts": "96-165", "ip_range": "192.168.96.96-165", "port": UDP_PORT, "endpoint": "USER_SUPPLY"},
    {"band": "Restoration", "acts": "166-215", "ip_range": "10.168.0.166-215", "port": UDP_PORT, "endpoint": "USER_SUPPLY"},
    {"band": "Protection", "acts": "216-245", "ip_range": "10.216.0.216-245", "port": UDP_PORT, "endpoint": "USER_SUPPLY"},
    {"band": "Science", "acts": "246-255", "ip_range": "10.246.0.246-255", "port": UDP_PORT, "endpoint": "USER_SUPPLY"},
)
ESCALATION_BANDS = {
    0: (),
    1: ("Monitoring",),
    2: ("Monitoring", "Command"),
    3: ("Monitoring", "Command", "Protection"),
    4: ("Monitoring", "Command", "Protection", "Science"),
}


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


def market_stress_index(market_inputs, state=None):
    local_state = state if state is not None else [False]
    if market_inputs is None:
        return 1.0
    for key in market_inputs:
        if key not in MARKET_INPUTS:
            local_state[0] = True
    values = []
    for key in MARKET_INPUTS:
        values.append(_sanitize(market_inputs.get(key, 1.0), 1.0, local_state))
    weight_sum = sum(MARKET_WEIGHTS) or 1.0
    weighted = sum(value * weight / weight_sum for value, weight in zip(values, MARKET_WEIGHTS))
    peak_penalty = 0.10 * max(0.0, max(values) - 1.0)
    return min(10.0, weighted + peak_penalty)


def _check_cfg(value, name, positive=False, non_negative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if positive and value <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if non_negative and value < 0.0:
        raise ValueError(f"{name} must be >= 0")


def markets_sector(ratios, prev_ratios=None, market_inputs=None, prev_alert_latch=False, prev_calm_ticks=0, required_calm_ticks=3, trip_limit=1.35, reset_limit=1.15, max_step=0.75, spike_mult=1.80, p2w_gain=0.45, p2h_gain=0.40, org2plant_gain=0.35, rock2org_gain=0.30, plant2atmos_gain=0.20, planet2housing_gain=0.25, housing2markets_gain=0.20, utilities2markets_gain=0.15, plants2markets_gain=0.15, markets2housing_gain=0.25, markets2electric_gain=0.15, markets2gas_gain=0.15, markets2transport_gain=0.10, markets2plants_gain=0.10, cascade_boost=0.08, ticks_latched=0):
    _check_cfg(trip_limit, "trip_limit", positive=True)
    _check_cfg(reset_limit, "reset_limit", positive=True)
    if trip_limit < reset_limit:
        raise ValueError("trip_limit must be >= reset_limit")
    _check_cfg(max_step, "max_step", positive=True)
    _check_cfg(spike_mult, "spike_mult", positive=True)
    for name, val in (
        ("p2w_gain", p2w_gain), ("p2h_gain", p2h_gain), ("org2plant_gain", org2plant_gain),
        ("rock2org_gain", rock2org_gain), ("plant2atmos_gain", plant2atmos_gain),
        ("planet2housing_gain", planet2housing_gain), ("housing2markets_gain", housing2markets_gain),
        ("utilities2markets_gain", utilities2markets_gain), ("plants2markets_gain", plants2markets_gain),
        ("markets2housing_gain", markets2housing_gain), ("markets2electric_gain", markets2electric_gain),
        ("markets2gas_gain", markets2gas_gain), ("markets2transport_gain", markets2transport_gain),
        ("markets2plants_gain", markets2plants_gain), ("cascade_boost", cascade_boost),
    ):
        _check_cfg(val, name, non_negative=True)
    state = [False]
    for key in ratios:
        if key not in SECTORS:
            state[0] = True
    if prev_ratios is not None:
        for key in prev_ratios:
            if key not in SECTORS:
                state[0] = True
    spike = False
    markets_spike = False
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
                if key == "markets":
                    markets_spike = True
                else:
                    spike = True
    market_index = market_stress_index(market_inputs, state) if market_inputs is not None else raw[15]
    if market_inputs is not None:
        raw[15] = market_index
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
    housing2markets = housing2markets_gain * max(0.0, effective[10] - 1.0)
    utilities_excess = max(0.0, max(effective[0], effective[1], effective[4]) - 1.0)
    utilities2markets = utilities2markets_gain * utilities_excess
    plants2markets = plants2markets_gain * max(0.0, effective[11] - 1.0)
    inbound2markets = housing2markets + utilities2markets + plants2markets
    effective[15] = min(10.0, raw[15] + inbound2markets)
    stressed_others = sum(1 for value in effective[:15] if value > 1.0)
    peak_others = max(effective[:15])
    corroborated = stressed_others >= 2 or peak_others > trip_limit
    markets_excess = max(0.0, effective[15] - 1.0) if corroborated else 0.0
    markets2housing = markets2housing_gain * markets_excess
    markets2electric = markets2electric_gain * markets_excess
    markets2gas = markets2gas_gain * markets_excess
    markets2transport = markets2transport_gain * markets_excess
    markets2plants = markets2plants_gain * markets_excess
    effective[10] = min(10.0, effective[10] + markets2housing)
    effective[0] = min(10.0, effective[0] + markets2electric)
    effective[4] = min(10.0, effective[4] + markets2gas)
    effective[9] = min(10.0, effective[9] + markets2transport)
    effective[11] = min(10.0, effective[11] + markets2plants)
    weight_sum = sum(WEIGHTS) or 1.0
    composite_values = list(effective)
    if not corroborated:
        composite_values[15] = 1.0
    base = sum(value * weight / weight_sum for value, weight in zip(composite_values, WEIGHTS))
    stressed = sum(1 for value in composite_values if value > 1.0)
    composite = base + cascade_boost * max(0, stressed - 1)
    peak = max(effective[:15])
    data_quality = state[0]
    required = max(1, int(required_calm_ticks)) if not isinstance(required_calm_ticks, bool) else 3
    calm_now = peak <= reset_limit and composite <= reset_limit and not spike and not (markets_spike and corroborated) and not data_quality
    should_trip = peak > trip_limit or composite > trip_limit or spike or (markets_spike and corroborated)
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
        0x30: round(composite, 4),
        0x62: round(p2w, 4),
        0x63: round(p2h, 4),
        0x66: round(org2plant, 4),
        0x67: round(rock2org, 4),
        0x68: round(plant2atmos, 4),
        0x69: round(planet2housing, 4),
        0x6A: round(housing2markets, 4),
        0x6B: round(utilities2markets, 4),
        0x6C: round(plants2markets, 4),
        0x6D: round(markets2housing, 4),
        0x6E: round(markets2electric, 4),
        0x6F: round(markets2gas, 4),
        0x70: round(markets2transport, 4),
        0x71: round(markets2plants, 4),
        0x72: round(market_index, 4),
        0xB0: 1.0 if data_quality else 0.0,
        0xB1: 1.0 if spike else 0.0,
        0xB2: 1.0 if latch else 0.0,
        0xB3: float(calm_count),
        0xB4: 0.0,
        0xB5: 1.0 if corroborated else 0.0,
        0xB6: float(stressed_others),
        0xB7: 1.0 if markets_spike else 0.0,
        0xB8: float(escalation_level(latch, ticks_latched, composite)),
        0xB9: 1.0,
    }
    for index, pair in enumerate(zip(raw, effective)):
        slots[0x00 + index] = round(pair[0], 4)
        slots[0x20 + index] = round(pair[1], 4)
        slots[0xA0 + index] = 1.0 if pair[1] > 1.0 else 0.0
    return {
        "slots": slots,
        "register_map": "MK",
        "composite": round(composite, 4),
        "peak": round(peak, 4),
        "market_index": round(market_index, 4),
        "markets_effective": round(effective[15], 4),
        "data_quality_flag": bool(data_quality),
        "spike_flag": bool(spike),
        "markets_spike_flag": bool(markets_spike),
        "markets_corroborated": bool(corroborated),
        "stressed_others": int(stressed_others),
        "peak_others": round(peak_others, 4),
        "alert_latch": bool(latch),
        "calm_ticks": int(calm_count),
        "required_calm_ticks": int(required),
        "trip_limit": float(trip_limit),
        "reset_limit": float(reset_limit),
        "all_stop_request": False,
        "science_node": SCIENCE_NODE,
        "advisory_only": True,
        "utility_control": False,
        "trading": False,
        "order_execution": False,
        "financial_advice": False,
        "escalation_level": escalation_level(latch, ticks_latched, composite),
        "notification_dry_run": True,
        "contact_attempted": False,
    }


def escalation_level(alert_latch, ticks_latched, composite):
    if not alert_latch:
        return 0
    ticks = max(0, int(ticks_latched)) if not isinstance(ticks_latched, bool) else 0
    if ticks >= 12 or composite > 2.5:
        return 4
    if ticks >= 6 or composite > 2.0:
        return 3
    if ticks >= 3 or composite > 1.6:
        return 2
    return 1


def build_alert_notification(result, operators=None, ticks_latched=0, timestamp="USER_SUPPLY", dry_run=True, law0_harm=False, law1_harm=False, all_stop=False, votes=0):
    import hashlib
    import json
    level = escalation_level(result.get("alert_latch", False), ticks_latched, result.get("composite", 1.0))
    recipients = []
    for operator in operators or []:
        if isinstance(operator, dict):
            role = str(operator.get("role", "operator"))
            endpoint = str(operator.get("endpoint", "USER_SUPPLY"))
        else:
            role = "operator"
            endpoint = str(operator)
        recipients.append({"role": role, "endpoint_hash": hashlib.sha256(endpoint.encode()).hexdigest()[:16], "endpoint_supply": "USER_SUPPLY"})
    endpoint_bands = [dict(band) for band in ALERT_ENDPOINT_BANDS if band["band"] in ESCALATION_BANDS.get(level, ())]
    if not recipients:
        recipients = [{"role": band["band"], "endpoint_hash": hashlib.sha256(b"USER_SUPPLY").hexdigest()[:16], "endpoint_supply": "USER_SUPPLY"} for band in endpoint_bands]
        if level >= 4:
            recipients.append({"role": "authority_liaison", "endpoint_hash": hashlib.sha256(b"USER_SUPPLY").hexdigest()[:16], "endpoint_supply": "USER_SUPPLY"})
    packet = {
        "type": "SOL_LATTICE_ZERO_BARRIER_ALERT",
        "timestamp": str(timestamp),
        "register_map": "MK",
        "alert_latch": bool(result.get("alert_latch", False)),
        "composite": result.get("composite", 1.0),
        "peak_others": result.get("peak_others", result.get("peak", 1.0)),
        "markets_effective": result.get("markets_effective", 1.0),
        "markets_corroborated": bool(result.get("markets_corroborated", False)),
        "stressed_others": result.get("stressed_others", 0),
        "calm_ticks": result.get("calm_ticks", 0),
        "ticks_latched": max(0, int(ticks_latched)) if not isinstance(ticks_latched, bool) else 0,
        "escalation_level": level,
        "escalation_ladder": ["record", "operator_notice", "duty_officer", "council_quorum", "authority_liaison"],
        "recipients": recipients,
        "endpoint_bands": endpoint_bands,
        "endpoint_note": "A78 IP map bands; real node endpoints USER_SUPPLY placeholders",
        "dry_run": bool(dry_run),
        "contact_attempted": False,
        "webhook_called": False,
        "intervention_allowed": intervention_allowed(law0_harm, law1_harm, all_stop, votes),
        "signature_algorithm": "ML-DSA-87",
        "signature": "USER_SUPPLY_HSM_SIGNER",
        "science_node": SCIENCE_NODE,
        "all_stop_request": False,
    }
    canonical = json.dumps(packet, sort_keys=True, separators=(",", ":")).encode()
    packet["payload_digest_sha256"] = hashlib.sha256(canonical).hexdigest()
    packet["alert_id"] = packet["payload_digest_sha256"][:16]
    return packet


def send_alert_notification(packet, dry_run=True):
    return {
        "sent": False,
        "contact_attempted": False,
        "webhook_called": False,
        "dry_run": bool(dry_run),
        "status": "DRY_RUN_NO_CONTACT" if dry_run else "BLOCKED_NO_TRANSPORT_CONFIGURED",
        "alert_id": packet.get("alert_id", "USER_SUPPLY"),
        "escalation_level": packet.get("escalation_level", 0),
    }
