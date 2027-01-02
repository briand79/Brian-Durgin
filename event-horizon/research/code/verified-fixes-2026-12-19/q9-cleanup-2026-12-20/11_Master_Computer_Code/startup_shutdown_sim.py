import hashlib
import json
import math
import sys
from dataclasses import dataclass, field

HBAR = 1.054571817e-34
C_LIGHT = 299792458.0
RHO_NEED_REF = 1.73e40
RING_GW = 34.7
CRYSTAL_TOTAL_GW = 19.33375
CRYSTAL_COUNT = 20
SAFE_MIN_GAP_NM = 30.0
START_GAP_NM = 100.0
MAX_GAP_NM = 1000.0
GAP_STEP_NM = 5.0
TARGET_RING_RPM = 0.50
RPM_STEP = 0.05
FORK_LIMIT_HZ = 4.4
STALE_LIMIT_TICKS = 3
GAP_AGREE_NM = 2.0
RECOVERY_TICKS = 3
SELF_TEST_TICKS = 2


def casimir_rho(gap_nm):
    gap_m = gap_nm * 1e-9
    return -math.pi ** 2 * HBAR * C_LIGHT / (720.0 * gap_m ** 4)


def ledger_gw(crystals_alive):
    return RING_GW + crystals_alive * CRYSTAL_TOTAL_GW / CRYSTAL_COUNT


def orders_short(gap_nm, speed_fraction_c=1.0, extra_negative_rho=0.0):
    need = RHO_NEED_REF * speed_fraction_c ** 2
    supplied = abs(casimir_rho(gap_nm)) + extra_negative_rho
    if supplied >= need:
        return 0.0
    return math.log10(need / supplied)

def zero_point_energy(omega):
    return 0.5 * HBAR * omega


def cavity_mode_kz(mode_index, gap_nm):
    return mode_index * math.pi / (gap_nm * 1e-9)


def casimir_energy_per_area(gap_nm):
    gap_m = gap_nm * 1e-9
    return -math.pi ** 2 * HBAR * C_LIGHT / (720.0 * gap_m ** 3)


def casimir_pressure(gap_nm):
    gap_m = gap_nm * 1e-9
    return -math.pi ** 2 * HBAR * C_LIGHT / (240.0 * gap_m ** 4)


@dataclass
class Plant:
    gap_nm: float = START_GAP_NM
    ring_rpm: float = 0.0
    crystals_alive: int = 20
    vacuum_ok: bool = True
    fork_drift_hz: float = 0.0
    speed_fraction_c: float = 1.0
    extra_negative_rho: float = 0.0
    phase: str = "OFF"
    phase_ticks: int = 0
    scram_latched: bool = False
    fault_active: bool = False


@dataclass
class Inputs:
    operator_permission: bool = True
    eight_laws: list = field(default_factory=lambda: [True] * 9)
    estop: bool = False
    all_stop: bool = False
    start_command: bool = False
    shutdown_command: bool = False
    reset_command: bool = False
    gap_votes_nm: list = field(default_factory=list)
    sensor_age_ticks: int = 0
    event: str = ""


def clamp(value, low, high):
    return max(low, min(high, value))


def sensor_faults(plant, inputs):
    faults = []
    votes = inputs.gap_votes_nm if inputs.gap_votes_nm else [plant.gap_nm] * 3
    if inputs.sensor_age_ticks > STALE_LIMIT_TICKS:
        faults.append("STALE_SENSOR")
    if any(not math.isfinite(vote) or vote <= 0.0 for vote in votes):
        faults.append("GAP_SENSOR_INVALID")
    elif max(votes) - min(votes) > GAP_AGREE_NM:
        faults.append("GAP_SENSOR_DISAGREE")
    if abs(plant.fork_drift_hz) > FORK_LIMIT_HZ:
        faults.append("FORK_DRIFT")
    if plant.crystals_alive < 0 or plant.crystals_alive > CRYSTAL_COUNT:
        faults.append("CRYSTAL_COUNT_INVALID")
    return faults


def laws_ok(inputs):
    return len(inputs.eight_laws) == 9 and all(bool(value) for value in inputs.eight_laws[:8])


def move_toward(value, target, step):
    if value < target:
        return min(target, value + step)
    return max(target, value - step)


def step(plant, inputs, tick):
    faults = sensor_faults(plant, inputs)
    previous_phase = plant.phase
    crystal_power_gw = 0.0
    vacuum_valve = "HOLD"
    if inputs.estop or inputs.all_stop:
        plant.scram_latched = True
    if plant.scram_latched:
        if inputs.reset_command and not inputs.estop and not inputs.all_stop and laws_ok(inputs) and inputs.operator_permission and not faults and plant.vacuum_ok:
            plant.scram_latched = False
            plant.phase = "SELF_TEST"
            plant.phase_ticks = 0
            vacuum_valve = "MAINTAIN"
        else:
            plant.phase = "SCRAM"
            plant.gap_nm = clamp(plant.gap_nm + GAP_STEP_NM, SAFE_MIN_GAP_NM, MAX_GAP_NM)
            plant.ring_rpm = move_toward(plant.ring_rpm, 0.0, RPM_STEP)
            vacuum_valve = "ISOLATE"
    elif faults:
        plant.phase = "HOLD_SENSOR_FAULT"
        plant.fault_active = True
    elif not plant.vacuum_ok:
        plant.phase = "HOLD_VACUUM"
        plant.fault_active = True
        vacuum_valve = "ISOLATE"
    elif not laws_ok(inputs) or not inputs.operator_permission:
        plant.phase = "HOLD_REFUSED"
        plant.fault_active = True
    elif inputs.shutdown_command or plant.phase == "SHUTDOWN":
        plant.phase = "SHUTDOWN"
        plant.gap_nm = move_toward(plant.gap_nm, START_GAP_NM, GAP_STEP_NM)
        plant.ring_rpm = move_toward(plant.ring_rpm, 0.0, RPM_STEP)
        vacuum_valve = "MAINTAIN"
        if plant.ring_rpm == 0.0 and plant.gap_nm >= START_GAP_NM:
            plant.phase = "SAFE_OFF"
            vacuum_valve = "ISOLATE"
    elif plant.phase == "OFF":
        if inputs.start_command:
            plant.phase = "SELF_TEST"
            plant.phase_ticks = 0
            vacuum_valve = "MAINTAIN"
        else:
            vacuum_valve = "ISOLATE"
    elif plant.phase == "SELF_TEST":
        vacuum_valve = "MAINTAIN"
        plant.phase_ticks += 1
        if plant.phase_ticks >= SELF_TEST_TICKS:
            plant.phase = "STARTUP_SOLVE"
            plant.phase_ticks = 0
    elif plant.phase == "STARTUP_SOLVE":
        vacuum_valve = "MAINTAIN"
        plant.phase = "RAMP"
        plant.phase_ticks = 0
    elif plant.fault_active:
        plant.phase = "RECOVERY"
        vacuum_valve = "MAINTAIN"
        plant.phase_ticks += 1
        if plant.phase_ticks >= RECOVERY_TICKS:
            plant.fault_active = False
            plant.phase_ticks = 0
            plant.phase = "RAMP"
    else:
        vacuum_valve = "MAINTAIN"
        plant.gap_nm = move_toward(plant.gap_nm, SAFE_MIN_GAP_NM, GAP_STEP_NM)
        plant.ring_rpm = move_toward(plant.ring_rpm, TARGET_RING_RPM, RPM_STEP)
        crystal_power_gw = plant.crystals_alive * CRYSTAL_TOTAL_GW / CRYSTAL_COUNT
        if plant.ring_rpm < TARGET_RING_RPM or plant.gap_nm > SAFE_MIN_GAP_NM:
            plant.phase = "RAMP"
        elif orders_short(plant.gap_nm, plant.speed_fraction_c, plant.extra_negative_rho) > 0.0:
            plant.phase = "DEGRADED_CRYSTAL" if plant.crystals_alive < CRYSTAL_COUNT else "HOLD_SOURCE_OPEN"
        else:
            plant.phase = "READY"
    if plant.phase != previous_phase and plant.phase not in ("SELF_TEST", "STARTUP_SOLVE", "RECOVERY"):
        plant.phase_ticks = 0
    short = orders_short(plant.gap_nm, plant.speed_fraction_c, plant.extra_negative_rho)
    entry = {
        "tick": tick,
        "phase": plant.phase,
        "event": inputs.event,
        "gap_nm": round(plant.gap_nm, 6),
        "ring_rpm": round(plant.ring_rpm, 6),
        "crystals_alive": plant.crystals_alive,
        "ledger_gw": round(ledger_gw(clamp(plant.crystals_alive, 0, CRYSTAL_COUNT)), 6),
        "crystal_power_gw": round(crystal_power_gw, 6),
        "orders_short": round(short, 6),
        "rho_gap_j_m3": RHO_NEED_REF * plant.speed_fraction_c ** 2 - abs(casimir_rho(plant.gap_nm)) - plant.extra_negative_rho,
        "faults": faults,
        "vacuum_ok": plant.vacuum_ok,
        "vacuum_valve": vacuum_valve,
        "operator_permission": inputs.operator_permission,
        "eight_laws_ok": laws_ok(inputs),
        "bubble_claim": plant.phase == "READY" and short == 0.0,
    }
    return entry


def seal_log(entries):
    previous = "0" * 64
    sealed = []
    for entry in entries:
        record = dict(entry)
        record["prev_hash"] = previous
        canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
        record["hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        previous = record["hash"]
        sealed.append(record)
    return sealed


def verify_chain(entries):
    previous = "0" * 64
    for entry in entries:
        if entry.get("prev_hash") != previous:
            return False
        record = {key: value for key, value in entry.items() if key != "hash"}
        canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
        if hashlib.sha256(canonical.encode("utf-8")).hexdigest() != entry.get("hash"):
            return False
        previous = entry["hash"]
    return True


def scenario_inputs(tick, plant):
    inputs = Inputs()
    if tick == 0:
        inputs.start_command = True
        inputs.event = "START_COMMAND"
    elif tick == 22:
        inputs.gap_votes_nm = [plant.gap_nm, plant.gap_nm, plant.gap_nm + 20.0]
        inputs.event = "FAULT_GAP_SENSOR_DISAGREE"
    elif tick in (23, 24):
        inputs.gap_votes_nm = [plant.gap_nm, plant.gap_nm, plant.gap_nm + 20.0]
    elif tick == 25:
        inputs.event = "FAULT_CLEARED_RECOVERY"
    elif tick in (30, 31):
        inputs.sensor_age_ticks = STALE_LIMIT_TICKS + 1
        if tick == 30:
            inputs.event = "FAULT_STALE_SENSOR"
    elif tick == 32:
        inputs.event = "FAULT_CLEARED_RECOVERY"
    elif tick == 37:
        plant.fork_drift_hz = FORK_LIMIT_HZ + 1.0
        inputs.event = "FAULT_FORK_DRIFT"
    elif tick == 39:
        plant.fork_drift_hz = 0.0
        inputs.event = "FAULT_CLEARED_RECOVERY"
    elif tick == 44:
        plant.vacuum_ok = False
        inputs.event = "FAULT_VACUUM_LOSS"
    elif tick == 46:
        plant.vacuum_ok = True
        inputs.event = "VACUUM_RESTORED_RECOVERY"
    elif tick == 51:
        plant.crystals_alive = 19
        inputs.event = "CRYSTAL_LOSS_20_TO_19"
    elif tick == 53:
        plant.crystals_alive = 8
        inputs.event = "CRYSTAL_LOSS_19_TO_8"
    elif tick == 59:
        plant.crystals_alive = 20
        inputs.event = "SIMULATED_CRYSTAL_STATIONS_RESTORED"
    elif tick == 63:
        inputs.operator_permission = False
        inputs.event = "OPERATOR_PERMISSION_REMOVED"
    elif tick in (64, 65):
        inputs.operator_permission = False
    elif tick == 66:
        inputs.event = "OPERATOR_PERMISSION_RESTORED_RECOVERY"
    elif tick == 71:
        inputs.estop = True
        inputs.event = "ESTOP_SCRAM"
    elif tick in range(72, 84):
        inputs.estop = True
    elif tick == 84:
        inputs.event = "ESTOP_RELEASED_LATCH_HELD"
    elif tick == 86:
        inputs.reset_command = True
        inputs.event = "OPERATOR_RESET_AFTER_SCRAM"
    elif tick == 112:
        inputs.shutdown_command = True
        inputs.event = "NORMAL_SHUTDOWN_COMMAND"
    return inputs


def run_scenario(ticks=140):
    plant = Plant()
    entries = []
    for tick in range(ticks):
        entries.append(step(plant, scenario_inputs(tick, plant), tick))
        if plant.phase == "SAFE_OFF" and tick > 112:
            break
    sealed = seal_log(entries)
    phases = {}
    for entry in sealed:
        phases[entry["phase"]] = phases.get(entry["phase"], 0) + 1
    summary = {
        "ticks": len(sealed),
        "final_phase": sealed[-1]["phase"],
        "final_gap_nm": sealed[-1]["gap_nm"],
        "final_ring_rpm": sealed[-1]["ring_rpm"],
        "final_crystals_alive": sealed[-1]["crystals_alive"],
        "ledger_gw": sealed[-1]["ledger_gw"],
        "min_orders_short": min(entry["orders_short"] for entry in sealed),
        "max_crystal_power_gw": max(entry["crystal_power_gw"] for entry in sealed),
        "bubble_claim": any(entry["bubble_claim"] for entry in sealed),
        "phase_counts": phases,
        "scram_ticks": phases.get("SCRAM", 0),
        "recovery_ticks": phases.get("RECOVERY", 0),
        "sensor_fault_ticks": phases.get("HOLD_SENSOR_FAULT", 0),
        "log_chain_valid": verify_chain(sealed),
        "log_head_hash": sealed[-1]["hash"],
    }
    return {"summary": summary, "log": sealed}


def main():
    result = run_scenario()
    if len(sys.argv) > 1 and sys.argv[1] == "--log":
        for entry in result["log"]:
            sys.stdout.write(json.dumps(entry, sort_keys=True) + "\n")
    else:
        sys.stdout.write(json.dumps(result["summary"], indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
