import hashlib
import json
import math
import uuid
from collections.abc import Mapping

OMEGA = 4.0 * 3.141592653589793
PSI0 = 1000.0
GAMMA_SYNC = 0.05
TAU_SYNC = 20.0
ELL0 = 1.0

SECTORS = (
    "electric", "water", "sewer", "trash", "gas",
    "hospitals", "police", "fire", "military", "transport_comms",
    "housing", "plants", "organics", "rocks", "atmosphere",
)

WEIGHTS = (
    0.05, 0.06, 0.05, 0.05, 0.06,
    0.12, 0.07, 0.08, 0.08, 0.08,
    0.08, 0.10, 0.07, 0.06, 0.06,
)

Q9 = 9
ROWS = 3
COLS = 3
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11


def _finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    return number if math.isfinite(number) else None


def validate_ratio(value):
    number = _finite_number(value)
    if number is None:
        return 1.0, True
    if number < 0.0 or number > 100000.0:
        return 1.0, True
    return number, False


def validate_frame(frame):
    if not isinstance(frame, Mapping):
        return {name: 1.0 for name in SECTORS}, True
    values = {}
    bad = False
    for name in SECTORS:
        value = frame.get(name, 1.0)
        clean, fault = validate_ratio(value)
        values[name] = clean
        bad = bad or fault
    if set(frame.keys()) - set(SECTORS):
        bad = True
    return values, bad


def normalize_weights(weights):
    try:
        values = tuple(weights)
    except TypeError as exc:
        raise ValueError("weights must cover every sector") from exc
    if len(values) != len(SECTORS):
        raise ValueError("weights must cover every sector")
    numbers = tuple(_finite_number(value) for value in values)
    if any(value is None for value in numbers):
        raise ValueError("weights must be numeric")
    if any(value < 0.0 or value > 100000.0 for value in numbers):
        raise ValueError("weight outside valid range")
    total = sum(numbers)
    if not math.isfinite(total) or total <= 0.0:
        raise ValueError("weight sum must be positive")
    return tuple(value / total for value in numbers)


NORMALIZED_WEIGHTS = normalize_weights(WEIGHTS)


def apply_cascades(values):
    result = dict(values)
    boosts = (
        ("electric", "water", 0.04),
        ("electric", "hospitals", 0.04),
        ("rocks", "organics", 0.05),
        ("organics", "plants", 0.05),
        ("plants", "atmosphere", 0.05),
        ("gas", "housing", 0.04),
    )
    deltas = {}
    for source, target, boost in boosts:
        delta = max(0.0, result[source] - 1.0) * boost
        deltas[source + "_to_" + target] = delta
        result[target] = max(0.0, result[target] + delta)
    return result, deltas


def lattice_vector(frame):
    values, data_fault = validate_frame(frame)
    effective, deltas = apply_cascades(values)
    composite = sum(
        effective[name] * NORMALIZED_WEIGHTS[index]
        for index, name in enumerate(SECTORS)
    )
    return effective, deltas, float(composite), float(max(effective.values())), data_fault


def q9_index(value):
    number = _finite_number(value)
    if number is None or number < 0.0:
        return 0
    scaled = number * 2.0
    if not math.isfinite(scaled):
        return 0
    return int(round(scaled)) % Q9


def encode_q9_lattice(sectors):
    """Encode the legacy 3-by-4 grid, which contains six data cells."""
    if not isinstance(sectors, Mapping):
        raise ValueError("sector lattice must be a mapping")
    if set(SECTORS[:9]) - set(sectors.keys()):
        raise ValueError("sector lattice is incomplete")
    values = [q9_index(sectors[name]) for name in SECTORS[:9]]
    grid = [values[:3], values[3:6], values[6:9]]
    for row in range(ROWS):
        grid[row].append((-sum(grid[row][:COLS])) % Q9)
    for column in range(COLS + 1):
        grid[ROWS - 1][column] = (
            -sum(grid[row][column] for row in range(ROWS - 1))
        ) % Q9
    return tuple(tuple(row) for row in grid)


def encode_q9_full_lattice(sectors):
    """Encode nine data cells with a separate parity row and column."""
    if not isinstance(sectors, Mapping):
        raise ValueError("sector lattice must be a mapping")
    if set(SECTORS[:9]) - set(sectors.keys()):
        raise ValueError("sector lattice is incomplete")
    values = [q9_index(sectors[name]) for name in SECTORS[:9]]
    grid = [values[row * COLS:(row + 1) * COLS] for row in range(ROWS)]
    for row in grid:
        row.append((-sum(row)) % Q9)
    grid.append([(-sum(row[column] for row in grid)) % Q9
                 for column in range(COLS + 1)])
    return tuple(tuple(row) for row in grid)


def q9_syndrome(grid):
    if len(grid) != ROWS or any(len(row) != COLS + 1 for row in grid):
        raise ValueError("invalid 3 by 4 lattice")
    row_sums = tuple(sum(row) % Q9 for row in grid)
    column_sums = tuple(
        sum(grid[row][column] for row in range(ROWS)) % Q9
        for column in range(COLS + 1)
    )
    return row_sums, column_sums


def is_q9_codeword(grid):
    row_sums, column_sums = q9_syndrome(grid)
    return all(value == 0 for value in row_sums) and all(value == 0 for value in column_sums)


def q9_full_syndrome(grid):
    if len(grid) != ROWS + 1 or any(len(row) != COLS + 1 for row in grid):
        raise ValueError("invalid 4 by 4 lattice")
    row_sums = tuple(sum(row) % Q9 for row in grid)
    column_sums = tuple(
        sum(grid[row][column] for row in range(ROWS + 1)) % Q9
        for column in range(COLS + 1)
    )
    return row_sums, column_sums


def is_q9_full_codeword(grid):
    row_sums, column_sums = q9_full_syndrome(grid)
    return all(value == 0 for value in row_sums) and all(value == 0 for value in column_sums)


def _record_bytes(payload):
    if any(not isinstance(key, str) for key in payload):
        raise ValueError("record keys must be strings")
    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def seal_record(record):
    if not isinstance(record, Mapping):
        raise TypeError("record must be a mapping")
    payload = dict(record)
    payload.pop("seal", None)
    encoded = _record_bytes(payload)
    sealed = dict(payload)
    sealed["seal"] = hashlib.sha256(encoded).hexdigest()
    return sealed


def verify_record(record):
    if not isinstance(record, Mapping) or "seal" not in record:
        return False
    try:
        seal = record["seal"]
        if not isinstance(seal, str) or len(seal) != 64:
            return False
        payload = {key: value for key, value in record.items() if key != "seal"}
        encoded = _record_bytes(payload)
    except (TypeError, ValueError, OverflowError, RecursionError):
        return False
    return hashlib.sha256(encoded).hexdigest() == seal


class SolAILattice:
    def __init__(
        self,
        trip_limit=1.35,
        reset_limit=1.15,
        required_calm_ticks=3,
        spike_step=0.75,
        spike_ratio=1.80,
        prior_threshold=0.05,
    ):
        float_limits = (
            trip_limit,
            reset_limit,
            spike_step,
            spike_ratio,
            prior_threshold,
        )
        if any(_finite_number(value) is None for value in float_limits):
            raise ValueError("invalid lattice configuration")
        if (
            not isinstance(required_calm_ticks, int)
            or isinstance(required_calm_ticks, bool)
        ):
            raise ValueError("required_calm_ticks must be an integer")
        trip_limit, reset_limit, spike_step, spike_ratio, prior_threshold = (
            float(value) for value in float_limits
        )
        if trip_limit < reset_limit or reset_limit <= 0.0:
            raise ValueError("invalid hysteresis limits")
        if not 2 <= required_calm_ticks <= 100:
            raise ValueError("required calm ticks outside valid range")
        if spike_step <= 0.0 or spike_ratio <= 1.0 or prior_threshold <= 0.0:
            raise ValueError("invalid spike configuration")
        self.trip_limit = float(trip_limit)
        self.reset_limit = float(reset_limit)
        self.required_calm_ticks = int(required_calm_ticks)
        self.spike_step = float(spike_step)
        self.spike_ratio = float(spike_ratio)
        self.prior_threshold = float(prior_threshold)
        self.alert_latch = False
        self.calm_ticks = 0
        self.previous = {name: 1.0 for name in SECTORS}
        self._instance_id = uuid.uuid4().hex
        self._tick_number = 0
        self._latest_record_bytes = None
        self._hold_reasons = ()
        self._last_blockers = None
        self._last_data_fault = None

    def reset(self):
        self.calm_ticks = 0
        self.previous = {name: 1.0 for name in SECTORS}
        self._latest_record_bytes = None
        self._last_blockers = None
        self._last_data_fault = None

    def tick(self, frame):
        effective, deltas, composite, peak, data_fault = lattice_vector(frame)
        spike = False
        spike_sector = None
        if not data_fault:
            for name in SECTORS:
                prior = _finite_number(self.previous[name])
                if prior is None or prior < 0.0:
                    continue
                current = effective[name]
                step = current - prior
                ratio = current / prior if prior > self.prior_threshold else 0.0
                if step > self.spike_step or (
                    prior > self.prior_threshold and ratio > self.spike_ratio
                ):
                    spike = True
                    spike_sector = name
                    break

        peak_trip = peak > self.trip_limit
        composite_trip = composite > self.trip_limit
        if peak_trip or composite_trip or spike:
            self.alert_latch = True
            self.calm_ticks = 0
            reasons = []
            if peak_trip:
                reasons.append("Peak exceeded the trip limit.")
            if composite_trip:
                reasons.append("Composite exceeded the trip limit.")
            if spike:
                reasons.append("A rapid increase was detected in " + spike_sector + ".")
            self._hold_reasons = tuple(reasons)
        elif self.alert_latch:
            calm = peak <= self.reset_limit and composite <= self.reset_limit
            calm = calm and not spike and not data_fault
            if calm:
                self.calm_ticks += 1
                if self.calm_ticks >= self.required_calm_ticks:
                    self.alert_latch = False
                    self.calm_ticks = 0
            else:
                self.calm_ticks = 0

        if not self.alert_latch:
            self._hold_reasons = ()
        blockers = []
        if peak > self.reset_limit:
            blockers.append("Peak is above the reset limit.")
        if composite > self.reset_limit:
            blockers.append("Composite is above the reset limit.")
        if spike:
            blockers.append("A rapid increase was detected in " + spike_sector + ".")
        if data_fault:
            blockers.append("The frame has a data-quality fault.")

        grid = encode_q9_lattice(effective)
        full_grid = encode_q9_full_lattice(effective)
        self._tick_number += 1
        record = {
            "instance_id": self._instance_id,
            "tick_number": self._tick_number,
            "state": "HOLD" if self.alert_latch else "IDLE",
            "alert_latch": int(self.alert_latch),
            "calm_ticks": self.calm_ticks,
            "peak": peak,
            "composite": composite,
            "spike": int(spike),
            "data_quality_flag": int(data_fault),
            "cascades": deltas,
            "q9_grid": grid,
            "q9_codeword": int(is_q9_codeword(grid)),
            "q9_full_grid": full_grid,
            "q9_full_codeword": int(is_q9_full_codeword(full_grid)),
            "all_stop_request": 0,
        }
        if not data_fault:
            self.previous = dict(effective)
        sealed = seal_record(record)
        self._latest_record_bytes = _record_bytes(sealed)
        self._last_blockers = tuple(blockers)
        self._last_data_fault = data_fault
        return sealed

    def status_report(self):
        state = "HOLD" if self.alert_latch else "IDLE"
        remaining = max(0, self.required_calm_ticks - self.calm_ticks) if self.alert_latch else 0
        if self.alert_latch:
            summary = "HOLD: {} consecutive calm tick(s) still needed.".format(remaining)
        elif self._last_data_fault:
            summary = "IDLE, but the latest data-quality fault blocks proposals."
        elif self._last_data_fault is None:
            summary = "IDLE; no frame has been evaluated since initialization or reset."
        else:
            summary = "IDLE: no lattice hold is active."
        return {
            "advisory_only": True,
            "state": state,
            "summary": summary,
            "last_hold_triggers": list(self._hold_reasons),
            "last_frame_data_quality_fault": self._last_data_fault,
            "release": {
                "calm_ticks": self.calm_ticks,
                "required_calm_ticks": self.required_calm_ticks,
                "remaining_calm_ticks": remaining,
                "reset_limit": self.reset_limit,
                "conditions": [
                    "Peak and composite must both be at or below the reset limit.",
                    "No rapid increase may be detected.",
                    "The frame must have no data-quality fault.",
                ],
                "last_frame_blockers": (
                    list(self._last_blockers) if self._last_blockers is not None else None
                ),
            },
        }

    def proposal_gate(
        self, record, votes, operator_chip_present=False,
        operator_approved=False, law0_harm=False, law1_harm=False,
        all_stop=False, signature_valid=False, replay=False, expired=False,
    ):
        if not verify_record(record):
            return "HOLD_TAMPER"
        if (
            self._latest_record_bytes is None
            or _record_bytes(record) != self._latest_record_bytes
        ):
            return "HOLD_STALE_RECORD"
        gate_flags = (
            operator_chip_present,
            operator_approved,
            law0_harm,
            law1_harm,
            all_stop,
            signature_valid,
            replay,
            expired,
        )
        if any(not isinstance(value, bool) for value in gate_flags):
            return "HOLD_INVALID_GATE_INPUT"
        if all_stop:
            return "DENIED_ALL_STOP"
        if law0_harm:
            return "DENIED_LAW_0"
        if law1_harm:
            return "DENIED_LAW_1"
        if record.get("state") != "IDLE" or record.get("alert_latch") != 0:
            return "HOLD_LATTICE_ALERT"
        if record.get("data_quality_flag") != 0:
            return "HOLD_DATA_QUALITY"
        if not isinstance(votes, int) or isinstance(votes, bool):
            return "HOLD_QUORUM"
        if votes < QUORUM_REQUIRED or votes > QUORUM_TOTAL:
            return "HOLD_QUORUM"
        if not operator_chip_present:
            return "HOLD_NO_OPERATOR_CHIP"
        if not signature_valid:
            return "HOLD_UNSIGNED"
        if replay:
            return "HOLD_REPLAY"
        if expired:
            return "HOLD_EXPIRED"
        if not operator_approved:
            return "PROPOSAL_ONLY_AWAITING_OPERATOR"
        return "OPERATOR_APPROVED_EXECUTION_PERMITTED"


def full_report(frame=None):
    if frame is None:
        frame = {name: 1.0 for name in SECTORS}
    lattice = SolAILattice()
    record = lattice.tick(frame)
    return {
        "name": "Sol AI Lattice",
        "omega": OMEGA,
        "psi0_hz": PSI0,
        "gamma_sync": GAMMA_SYNC,
        "tau_sync_s": TAU_SYNC,
        "ell0_m": ELL0,
        "sectors": len(SECTORS),
        "q9_units": 81,
        "quorum": "7-of-11",
        "operator_chip_required": True,
        "all_stop_request": 0,
        "record": record,
        "status": lattice.status_report(),
    }
