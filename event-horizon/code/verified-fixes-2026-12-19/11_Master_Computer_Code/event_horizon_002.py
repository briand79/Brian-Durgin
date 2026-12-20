import math
from dataclasses import dataclass, field

HBAR = 1.054571817e-34
C_LIGHT = 299792458.0
RHO_NEED = 1.73e40
P_RINGS_GW = 34.7
P_CRYSTAL_GW = 23.2 / 24.0
N_CRYSTALS = 16
CRYSTALS_PER_RING = 8
SERVO_RPM = 1500.0
GEAR_STAGES = (10.0, 10.0, 30.0)
TARGET_RPM = 0.50
DELTA0_DEG = 15.0
FORK_HZ = 440.0
TESLA_Q = 100.0
SHIP_LENGTH_M = 324.1
DIAMETERS_M = {"copper_z": 25.00, "brass": 29.91, "gold_y": 36.61, "gold_x": 42.86}
CONE_DEG = 47.11
SIMULATION_ONLY = True
HARDWARE_CONNECTED = False



def _fin(x, name="value"):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be finite")
    return float(x)

def ledger(n_crystals=N_CRYSTALS):
    if isinstance(n_crystals, bool) or not isinstance(n_crystals, int) or n_crystals < 0 or n_crystals % 2:
        raise ValueError("crystal count must be even and non-negative")
    crystals = n_crystals * P_CRYSTAL_GW
    core = P_RINGS_GW + crystals
    return {"rings_gw": P_RINGS_GW, "crystals_gw": crystals, "core_gw": core,
            "residual_gw": round(core - P_RINGS_GW - crystals, 12),
            "crystal_share": crystals / core if core else 0.0}


def gear_ratio(stages=GEAR_STAGES):
    stages = tuple(stages)
    if not stages:
        raise ValueError("gear stages cannot be empty")
    ratio = 1.0
    for stage in stages:
        stage = _fin(stage, "stage")
        if stage <= 0:
            raise ValueError("gear stage must be positive")
        ratio *= stage
    return ratio


def output_rpm(servo_rpm=SERVO_RPM, stages=GEAR_STAGES):
    servo_rpm = _fin(servo_rpm, "servo_rpm")
    if servo_rpm < 0:
        raise ValueError("servo_rpm must be non-negative")
    return servo_rpm / gear_ratio(stages)


def rim_speed_m_s(diameter_m, rpm=TARGET_RPM):
    diameter_m = _fin(diameter_m, "diameter_m")
    rpm = _fin(rpm, "rpm")
    if diameter_m <= 0 or rpm < 0:
        raise ValueError("diameter positive, rpm non-negative")
    return math.pi * diameter_m * rpm / 60.0


def crystal_stations(ring, phase_deg=0.0):
    if ring not in ("x", "y"):
        raise ValueError("ring must be x or y")
    offset = 0.0 if ring == "x" else DELTA0_DEG
    return tuple((offset + phase_deg + i * 360.0 / CRYSTALS_PER_RING) % 360.0
                 for i in range(CRYSTALS_PER_RING))


def shaping(theta_deg, phase_deg=0.0, phases=None):
    if phases is None:
        phases = [0.0] * N_CRYSTALS
    if len(phases) != N_CRYSTALS:
        raise ValueError("need 16 crystal phases")
    stations = crystal_stations("x", phase_deg) + crystal_stations("y", phase_deg)
    total = 0.0
    for station, phi in zip(stations, phases):
        diff = abs((theta_deg - station + 180.0) % 360.0 - 180.0)
        if diff <= CONE_DEG / 2.0:
            total += P_CRYSTAL_GW * math.cos(math.radians(phi))
    return total


def coverage():
    spacing = 360.0 / CRYSTALS_PER_RING
    return {"spacing_deg": spacing, "cone_deg": CONE_DEG,
            "overlap_deg": CONE_DEG - spacing,
            "static_sphere_fraction": N_CRYSTALS * (4.0 * math.pi / 24.0) / (4.0 * math.pi),
            "instantaneous_full": False}


def casimir_density(gap_m):
    gap_m = _fin(gap_m, "gap_m")
    if gap_m <= 0:
        raise ValueError("gap must be positive")
    return -math.pi ** 2 * HBAR * C_LIGHT / (720.0 * gap_m ** 4)


def casimir_pressure(gap_m):
    return 3.0 * casimir_density(gap_m)


def balance(gap_m):
    supply = abs(casimir_density(gap_m))
    return {"supply_j_m3": supply, "need_j_m3": RHO_NEED,
            "gap_j_m3": RHO_NEED - supply,
            "orders_short": math.log10(RHO_NEED / supply),
            "balance_closed": True, "source_open": True}


def sound_gap(d0_m, delta_m, freq_hz, t_s):
    d0_m = _fin(d0_m, "d0_m")
    delta_m = _fin(delta_m, "delta_m")
    freq_hz = _fin(freq_hz, "freq_hz")
    t_s = _fin(t_s, "t_s")
    if d0_m <= 0 or delta_m < 0 or delta_m >= d0_m or freq_hz < 0:
        raise ValueError("need 0 <= delta < d0")
    return d0_m + delta_m * math.sin(2.0 * math.pi * freq_hz * t_s)


def sound_peak_gain(d0_m, delta_m):
    d0_m = _fin(d0_m, "d0_m")
    delta_m = _fin(delta_m, "delta_m")
    if d0_m <= 0 or delta_m < 0 or delta_m >= d0_m:
        raise ValueError("need 0 <= delta < d0")
    return (d0_m / (d0_m - delta_m)) ** 4


def fork_pathway(distance_m=SHIP_LENGTH_M, q=TESLA_Q):
    distance_m = _fin(distance_m, "distance_m")
    q = _fin(q, "q")
    if distance_m < 0 or q <= 0:
        raise ValueError("distance non-negative, q positive")
    fibre_delay = distance_m / 2.0e8
    steel_delay = distance_m / 5000.0
    return {"fibre_delay_s": fibre_delay,
            "fibre_phase_deg": 360.0 * FORK_HZ * fibre_delay,
            "steel_delay_s": steel_delay,
            "bandwidth_hz": FORK_HZ / q,
            "tesla_gain_db": 20.0 * math.log10(q),
            "sensors_only": True}


def room_layers(gap_m=100e-9):
    factors = {"squeezed_vacuum_15db": 10 ** 1.5, "metamaterial_claimed": 14.0,
               "dynamic_boundary_peak": 16.0, "cryogenic": 1.0, "high_q": 1.0}
    stack = 1.0
    for value in factors.values():
        stack *= value
    base = balance(gap_m)["orders_short"]
    return {"factors": factors, "stack": stack, "orders_gained": math.log10(stack),
            "orders_short_after": base - math.log10(stack),
            "sustained": False, "source_open": True}


@dataclass
class Controller:
    state: str = "stopped"
    guard_closed: bool = False
    scram_ok: bool = True
    all_stop: bool = False
    rpm_x: float = 0.0
    rpm_y: float = 0.0
    rpm_wobbler: float = 0.0
    phase_deg: float = DELTA0_DEG
    reset_hold_s: float = 0.0
    log: list = field(default_factory=list)

    def _stop(self, reason):
        self.state = "stopped"
        self.rpm_x = self.rpm_y = self.rpm_wobbler = 0.0
        self.log.append(reason)
        return self.state

    def scram(self):
        self.scram_ok = False
        return self._stop("scram")

    def trigger_all_stop(self):
        self.all_stop = True
        return self._stop("all_stop")

    def start(self):
        if self.all_stop or not self.scram_ok:
            return self._stop("start_refused_safety")
        if not self.guard_closed:
            return self._stop("start_refused_guard_open")
        self.state = "running"
        self.rpm_x = self.rpm_y = self.rpm_wobbler = TARGET_RPM
        self.log.append("running")
        return self.state

    def tick(self, dt_s, phase_deg=None):
        if dt_s < 0:
            raise ValueError("dt non-negative")
        if self.state != "running":
            return self.state
        if self.all_stop or not self.scram_ok or not self.guard_closed:
            return self._stop("safety_trip")
        if phase_deg is not None:
            self.phase_deg = phase_deg
        if abs(self.phase_deg - DELTA0_DEG) > 2.0:
            return self._stop("phase_gate_trip")
        for rpm in (self.rpm_x, self.rpm_y, self.rpm_wobbler):
            if abs(rpm - TARGET_RPM) > 0.01 * TARGET_RPM:
                return self._stop("speed_gate_trip")
        return self.state

    def reset(self, hold_s, guard_closed, scram_ok):
        if hold_s <= 2.0:
            return False
        self.guard_closed = guard_closed
        self.scram_ok = scram_ok
        self.all_stop = False
        self.reset_hold_s = hold_s
        self.state = "stopped"
        self.log.append("reset_no_auto_restart")
        return True


def status():
    return {"simulation_only": SIMULATION_ONLY, "hardware_connected": HARDWARE_CONNECTED,
            "ledger": ledger(), "output_rpm": output_rpm(), "coverage": coverage(),
            "balance_100nm": balance(100e-9), "room_layers": room_layers(),
            "fork_pathway": fork_pathway()}
