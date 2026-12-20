import hashlib
import json
import math
from collections.abc import Mapping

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
REGISTER_MAP = "PH"
NEUTRAL_RATIO = 1.0
RATIO_MAX = 10.0
RATIO_OVERSIZE = 100000.0
TRIP_LIMIT = 1.35
RESET_LIMIT = 1.15
MAX_STEP = 0.75
SPIKE_MULT = 1.80
SPIKE_FLOOR = 0.05
DEFAULT_REQUIRED_CALM_TICKS = 3
STATE_IDLE = "IDLE"
STATE_HOLD = "HOLD"
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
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
SLOT_RAW = 0x00
SLOT_EFFECTIVE = 0x20
SLOT_COMPOSITE = 0x2F
SLOT_CASCADE = (0x62, 0x63, 0x66, 0x67, 0x68, 0x69)
SLOT_SECTOR_FLAG = 0xA0
SLOT_DATA_QUALITY = 0xAF
SLOT_SPIKE = 0xB0
SLOT_ALERT_LATCH = 0xB1
SLOT_CALM_TICKS = 0xB2
SLOT_ALL_STOP = 0xB3
TAMPER_FIELDS = (
    "composite", "peak", "data_quality_flag", "spike_flag", "alert_latch",
    "calm_ticks", "all_stop_request", "state", "tick", "event",
    "advisory_only", "utility_control", "register_map", "science_node",
)


def omega_constants():
    return {
        "omega_sr": OMEGA_SR,
        "psi0_hz": PSI0_HZ,
        "gamma_sync": GAMMA_SYNC,
        "tau_sync_s": TAU_SYNC_S,
        "ell0_m": ELL0_M,
        "udp_port": UDP_PORT,
        "sol_node": SOL_NODE,
        "science_node": SCIENCE_NODE,
    }


def _finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        number = float(value)
    except OverflowError:
        return None
    if not math.isfinite(number):
        return None
    return number


def _check_num(value, name, positive=False, non_negative=False):
    number = _finite_number(value)
    if number is None:
        raise ValueError(name + " must be a finite number")
    if positive and number <= 0.0:
        raise ValueError(name + " must be > 0")
    if non_negative and number < 0.0:
        raise ValueError(name + " must be >= 0")
    return number


def _check_count(value, name, minimum):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(name + " must be an int >= " + str(minimum))
    return value


def sanitize_ratio(value):
    if isinstance(value, bool):
        return NEUTRAL_RATIO, True
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return NEUTRAL_RATIO, True
    if not math.isfinite(number):
        return NEUTRAL_RATIO, True
    if number < 0.0 or number > RATIO_OVERSIZE:
        return NEUTRAL_RATIO, True
    return min(RATIO_MAX, number), False


def _read_frame(frame):
    raw = []
    present = []
    bad = False
    if not isinstance(frame, Mapping):
        return [NEUTRAL_RATIO] * len(SECTORS), [False] * len(SECTORS), True
    for key in frame:
        if key not in SECTORS:
            bad = True
    for key in SECTORS:
        if key in frame:
            value, invalid = sanitize_ratio(frame[key])
            bad = bad or invalid
            raw.append(value)
            present.append(True)
        else:
            raw.append(NEUTRAL_RATIO)
            present.append(False)
    return raw, present, bad


def apply_cascades(raw, gains):
    effective = list(raw)
    electric_excess = max(0.0, raw[0] - NEUTRAL_RATIO)
    p2w = gains["p2w_gain"] * electric_excess
    p2h = gains["p2h_gain"] * electric_excess
    effective[1] = min(RATIO_MAX, raw[1] + p2w)
    effective[5] = min(RATIO_MAX, raw[5] + p2h)
    rock2org = gains["rock2org_gain"] * max(0.0, raw[13] - NEUTRAL_RATIO)
    effective[12] = min(RATIO_MAX, raw[12] + rock2org)
    org2plant = gains["org2plant_gain"] * max(0.0, effective[12] - NEUTRAL_RATIO)
    effective[11] = min(RATIO_MAX, raw[11] + org2plant)
    plant2atmos = gains["plant2atmos_gain"] * max(0.0, effective[11] - NEUTRAL_RATIO)
    effective[14] = min(RATIO_MAX, raw[14] + plant2atmos)
    planet_excess = max(0.0, max(effective[11], effective[12], effective[13], effective[14]) - NEUTRAL_RATIO)
    planet2housing = gains["planet2housing_gain"] * planet_excess
    effective[10] = min(RATIO_MAX, raw[10] + planet2housing)
    return effective, (p2w, p2h, org2plant, rock2org, plant2atmos, planet2housing)


def composite_of(effective, cascade_boost):
    weight_sum = sum(WEIGHTS)
    base = sum(value * weight / weight_sum for value, weight in zip(effective, WEIGHTS))
    stressed = sum(1 for value in effective if value > NEUTRAL_RATIO)
    return base + cascade_boost * max(0, stressed - 1)


def detect_spike(raw, present, prev_raw, prev_present, max_step=MAX_STEP, spike_mult=SPIKE_MULT):
    spike = False
    for index in range(len(SECTORS)):
        if not present[index] or not prev_present[index]:
            continue
        value = raw[index]
        previous = prev_raw[index]
        if abs(value - previous) > max_step or (previous > SPIKE_FLOOR and value > previous * spike_mult):
            spike = True
    return spike


def _canonical(record):
    body = {field: record[field] for field in TAMPER_FIELDS if field in record}
    body["slots"] = {str(key): value for key, value in sorted(record["slots"].items())}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False)


def seal_record(record):
    return hashlib.sha256(_canonical(record).encode("utf-8")).hexdigest()


def verify_record(record):
    if not isinstance(record, Mapping) or "seal" not in record:
        return False
    if any(field not in record for field in TAMPER_FIELDS):
        return False
    try:
        return seal_record(record) == record["seal"]
    except (TypeError, ValueError):
        return False


def hold_state(latched):
    return STATE_HOLD if latched else STATE_IDLE


def law_flags(effective):
    law0 = any(effective[index] > NEUTRAL_RATIO for index in (12, 13, 14))
    law1 = effective[11] > NEUTRAL_RATIO
    return law0, law1


def intervention_allowed(law0_harm, law1_harm, all_stop, votes):
    if law0_harm or law1_harm or all_stop:
        return False
    count = _finite_number(votes)
    if count is None or count != int(count):
        return False
    return QUORUM_REQUIRED <= int(count) <= QUORUM_SEATS


def planetary_hold_timer(ratios, prev_ratios=None, prev_alert_latch=False, prev_calm_ticks=0, required_calm_ticks=3, trip_limit=1.35, reset_limit=1.15, max_step=0.75, spike_mult=1.80, p2w_gain=0.45, p2h_gain=0.40, org2plant_gain=0.35, rock2org_gain=0.30, plant2atmos_gain=0.20, planet2housing_gain=0.25, cascade_boost=0.08):
    prev_calm_ticks = _check_count(prev_calm_ticks, "prev_calm_ticks", 0)
    required = _check_count(required_calm_ticks, "required_calm_ticks", 1)
    if not isinstance(prev_alert_latch, bool):
        raise ValueError("prev_alert_latch must be bool")
    trip_limit = _check_num(trip_limit, "trip_limit", positive=True)
    reset_limit = _check_num(reset_limit, "reset_limit", positive=True)
    if trip_limit < reset_limit:
        raise ValueError("trip_limit must be >= reset_limit")
    max_step = _check_num(max_step, "max_step", positive=True)
    spike_mult = _check_num(spike_mult, "spike_mult", positive=True)
    gains = {}
    for name, value in (
        ("p2w_gain", p2w_gain),
        ("p2h_gain", p2h_gain),
        ("org2plant_gain", org2plant_gain),
        ("rock2org_gain", rock2org_gain),
        ("plant2atmos_gain", plant2atmos_gain),
        ("planet2housing_gain", planet2housing_gain),
        ("cascade_boost", cascade_boost),
    ):
        gains[name] = _check_num(value, name, non_negative=True)
    raw, present, bad = _read_frame(ratios)
    spike = False
    if prev_ratios is not None:
        prev_raw, prev_present, prev_bad = _read_frame(prev_ratios)
        bad = bad or prev_bad
        if not bad:
            spike = detect_spike(raw, present, prev_raw, prev_present, max_step, spike_mult)
    effective, deltas = apply_cascades(raw, gains)
    composite = composite_of(effective, gains["cascade_boost"])
    peak = max(effective)
    should_trip = peak > trip_limit or composite > trip_limit or spike
    calm_now = peak <= reset_limit and composite <= reset_limit and not spike and not bad
    if should_trip:
        latch = True
        calm_count = 0
    elif prev_alert_latch:
        if calm_now:
            calm_count = prev_calm_ticks + 1
            latch = calm_count < required
            if not latch:
                calm_count = 0
        else:
            latch = True
            calm_count = 0
    else:
        latch = False
        calm_count = 0
    slots = {
        SLOT_COMPOSITE: round(composite, 4),
        SLOT_DATA_QUALITY: 1.0 if bad else 0.0,
        SLOT_SPIKE: 1.0 if spike else 0.0,
        SLOT_ALERT_LATCH: 1.0 if latch else 0.0,
        SLOT_CALM_TICKS: float(calm_count),
        SLOT_ALL_STOP: 0.0,
    }
    for slot, delta in zip(SLOT_CASCADE, deltas):
        slots[slot] = round(delta, 4)
    for index, pair in enumerate(zip(raw, effective)):
        slots[SLOT_RAW + index] = round(pair[0], 4)
        slots[SLOT_EFFECTIVE + index] = round(pair[1], 4)
        slots[SLOT_SECTOR_FLAG + index] = 1.0 if pair[1] > NEUTRAL_RATIO else 0.0
    law0, law1 = law_flags(effective)
    return {
        "slots": slots,
        "register_map": REGISTER_MAP,
        "composite": round(composite, 4),
        "peak": round(peak, 4),
        "data_quality_flag": bool(bad),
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
        "state": hold_state(latch),
        "law0_earth_life_stress": bool(law0),
        "law1_plant_life_stress": bool(law1),
        "raw": tuple(raw),
        "effective": tuple(effective),
    }


class A125HoldTimer:
    def __init__(self, required_calm_ticks=DEFAULT_REQUIRED_CALM_TICKS, trip_limit=TRIP_LIMIT, reset_limit=RESET_LIMIT, max_step=MAX_STEP, spike_mult=SPIKE_MULT):
        self.required_calm_ticks = _check_count(required_calm_ticks, "required_calm_ticks", 1)
        self.trip_limit = _check_num(trip_limit, "trip_limit", positive=True)
        self.reset_limit = _check_num(reset_limit, "reset_limit", positive=True)
        if self.trip_limit < self.reset_limit:
            raise ValueError("trip_limit must be >= reset_limit")
        self.max_step = _check_num(max_step, "max_step", positive=True)
        self.spike_mult = _check_num(spike_mult, "spike_mult", positive=True)
        self.reset()

    def reset(self):
        self.alert_latch = False
        self.calm_ticks = 0
        self.tick_count = 0
        self.prev_ratios = None
        self.last_record = None
        self.history = []

    def _evaluate(self, ratios, prev_ratios):
        return planetary_hold_timer(
            ratios,
            prev_ratios=prev_ratios,
            prev_alert_latch=self.alert_latch,
            prev_calm_ticks=self.calm_ticks,
            required_calm_ticks=self.required_calm_ticks,
            trip_limit=self.trip_limit,
            reset_limit=self.reset_limit,
            max_step=self.max_step,
            spike_mult=self.spike_mult,
        )

    def _commit(self, result, ratios, event):
        self.tick_count += 1
        self.alert_latch = result["alert_latch"]
        self.calm_ticks = result["calm_ticks"]
        if isinstance(ratios, Mapping):
            self.prev_ratios = {key: ratios[key] for key in ratios}
        record = dict(result)
        record["slots"] = dict(result["slots"])
        record["tick"] = self.tick_count
        record["event"] = event
        record["seal"] = seal_record(record)
        self.last_record = record
        self.history.append(record)
        return record

    def tick(self, ratios):
        result = self._evaluate(ratios, self.prev_ratios)
        return self._commit(result, ratios, "tick")

    def release(self, ratios, votes, law0_harm=False, law1_harm=False, all_stop=False):
        result = self._evaluate(ratios, self.prev_ratios)
        calm = result["peak"] <= self.reset_limit and result["composite"] <= self.reset_limit and not result["data_quality_flag"] and not result["spike_flag"]
        allowed = intervention_allowed(law0_harm, law1_harm, all_stop, votes)
        if self.alert_latch and calm and allowed:
            result = dict(result)
            result["slots"] = dict(result["slots"])
            result["alert_latch"] = False
            result["calm_ticks"] = 0
            result["state"] = STATE_IDLE
            result["slots"][SLOT_ALERT_LATCH] = 0.0
            result["slots"][SLOT_CALM_TICKS] = 0.0
            event = "release_granted"
        else:
            event = "release_refused"
        return self._commit(result, ratios, event)

    def abort(self):
        record = dict(self.last_record) if self.last_record is not None else {
            "composite": NEUTRAL_RATIO,
            "peak": NEUTRAL_RATIO,
            "data_quality_flag": False,
            "advisory_only": True,
            "utility_control": False,
            "register_map": REGISTER_MAP,
            "science_node": SCIENCE_NODE,
        }
        record["slots"] = dict(record["slots"]) if "slots" in record else {SLOT_ALERT_LATCH: 0.0, SLOT_CALM_TICKS: 0.0, SLOT_ALL_STOP: 0.0}
        self.tick_count += 1
        self.alert_latch = False
        self.calm_ticks = 0
        record["spike_flag"] = False
        record["alert_latch"] = False
        record["calm_ticks"] = 0
        record["all_stop_request"] = False
        record["state"] = STATE_IDLE
        record["slots"][SLOT_ALERT_LATCH] = 0.0
        record["slots"][SLOT_CALM_TICKS] = 0.0
        record["slots"][SLOT_SPIKE] = 0.0
        record["slots"][SLOT_ALL_STOP] = 0.0
        record["tick"] = self.tick_count
        record["event"] = "abort"
        record["seal"] = seal_record(record)
        self.last_record = record
        self.history.append(record)
        return record

    def check_tamper(self, record):
        return verify_record(record)

    def run(self, frames):
        return [self.tick(frame) for frame in frames]
