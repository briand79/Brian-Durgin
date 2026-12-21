import json
import math
import sys
import time
from dataclasses import asdict, dataclass, field

HBAR = 1.054571817e-34
C_LIGHT = 299792458.0
RHO_NEED_REF = 1.73e40
RING_GW = 34.7
CRYSTAL_TOTAL_GW = 16.0 * (23.2 / 24.0)
CRYSTAL_COUNT = 16
LEDGER_GW = RING_GW + CRYSTAL_TOTAL_GW
MIN_GAP_M = 10e-9
MAX_GAP_M = 1000e-9


@dataclass
class Sense:
    gap_m: float = 100e-9
    speed_fraction_c: float = 1.0
    crystals_alive: int = 16
    extra_negative_rho: float = 0.0
    vacuum_ok: bool = True
    fork_drift_hz: float = 0.0
    ring_rpm: float = 0.50
    operator_permission: bool = True
    eight_laws: list = field(default_factory=lambda: [True] * 9)
    estop: bool = False
    all_stop: bool = False



def _fin(x, name="value"):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be finite")
    return float(x)

def casimir_rho(gap_m):
    gap_m = _fin(gap_m, "gap_m")
    if gap_m <= 0.0:
        raise ValueError("gap_m must be positive")
    return -math.pi ** 2 * HBAR * C_LIGHT / (720.0 * gap_m ** 4)


def rho_need(speed_fraction_c):
    speed_fraction_c = _fin(speed_fraction_c, "speed_fraction_c")
    if speed_fraction_c < 0.0 or speed_fraction_c > 1.0:
        raise ValueError("speed_fraction_c must be between 0 and 1")
    return RHO_NEED_REF * speed_fraction_c ** 2


def ledger_gw(crystals_alive):
    if crystals_alive < 0 or crystals_alive > CRYSTAL_COUNT:
        raise ValueError("crystals_alive must be between 0 and 16")
    return RING_GW + crystals_alive * CRYSTAL_TOTAL_GW / CRYSTAL_COUNT


def gap_to_close_m(speed_fraction_c=1.0, extra_negative_rho=0.0):
    remaining = rho_need(speed_fraction_c) - extra_negative_rho
    if remaining <= 0.0:
        return None
    return (math.pi ** 2 * HBAR * C_LIGHT / (720.0 * remaining)) ** 0.25


def eight_laws_gate(laws):
    if len(laws) != 9:
        return False
    return all(bool(value) for value in laws[:8])


def solve(sense):
    started = time.perf_counter()
    casimir = casimir_rho(sense.gap_m)
    need = rho_need(sense.speed_fraction_c)
    supplied = abs(casimir) + sense.extra_negative_rho
    gap = need - supplied
    orders_short = math.log10(need / supplied) if supplied > 0.0 and need > 0.0 else 0.0
    if gap <= 0.0:
        orders_short = 0.0
    laws_ok = eight_laws_gate(sense.eight_laws)
    if sense.estop or sense.all_stop:
        state = "SCRAM"
    elif not laws_ok or not sense.operator_permission:
        state = "HOLD_REFUSED"
    elif not sense.vacuum_ok:
        state = "HOLD_VACUUM"
    elif gap > 0.0:
        state = "HOLD_SOURCE_OPEN"
    else:
        state = "READY"
    return {
        "state": state,
        "bubble_claim": state == "READY",
        "rho_need_j_m3": need,
        "rho_casimir_j_m3": casimir,
        "extra_negative_rho_j_m3": sense.extra_negative_rho,
        "rho_gap_j_m3": gap,
        "orders_short": orders_short,
        "gap_m": sense.gap_m,
        "gap_to_close_m": gap_to_close_m(sense.speed_fraction_c, sense.extra_negative_rho),
        "speed_fraction_c": sense.speed_fraction_c,
        "crystals_alive": sense.crystals_alive,
        "ledger_gw": ledger_gw(sense.crystals_alive),
        "ring_gw": RING_GW,
        "crystal_gw": ledger_gw(sense.crystals_alive) - RING_GW,
        "eight_laws_ok": laws_ok,
        "operator_permission": sense.operator_permission,
        "fork_drift_hz": sense.fork_drift_hz,
        "ring_rpm": sense.ring_rpm,
        "solve_seconds": time.perf_counter() - started,
    }


def optimise(sense, steps=100000):
    if steps < 2:
        raise ValueError("steps must be at least 2")
    started = time.perf_counter()
    best = None
    log_min = math.log10(MIN_GAP_M)
    log_max = math.log10(MAX_GAP_M)
    need = rho_need(sense.speed_fraction_c)
    for index in range(steps):
        gap_m = 10.0 ** (log_min + (log_max - log_min) * index / (steps - 1))
        supplied = abs(casimir_rho(gap_m)) + sense.extra_negative_rho
        orders_short = math.log10(need / supplied) if need > supplied > 0.0 else 0.0
        if best is None or orders_short < best[0]:
            best = (orders_short, gap_m)
    result = solve(Sense(**{**asdict(sense), "gap_m": best[1]}))
    result["sweep_steps"] = steps
    result["sweep_seconds"] = time.perf_counter() - started
    result["best_gap_m"] = result["gap_m"]
    return result


def startup(sense, sweep_steps=100000):
    sensed = solve(sense)
    best = optimise(sense, sweep_steps)
    return {"sensed": sensed, "optimised": best, "state": best["state"], "bubble_claim": best["bubble_claim"]}


def resolve_loop(samples):
    return [solve(sample) for sample in samples]


def main():
    result = startup(Sense())
    sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
