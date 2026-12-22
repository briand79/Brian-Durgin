import json
import math
import os
import sys
from functools import lru_cache

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..",
        "11_Master_Computer_Code",
    ),
)

from master_computer_solver import Sense, solve

RS = 2.0
ELL = 2
OMEGA_R = 0.48321
OMEGA_I = 0.09680
F_SCALE_HZ = 32311.0


def _finite(x, name="value"):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be a finite number")
    return float(x)


def potential_r(r):
    r = _finite(r, "r")
    if r <= RS:
        raise ValueError("r must exceed r_s")
    return (1.0 - RS / r) * (ELL * (ELL + 1) / r ** 2 + RS / r ** 3)


def tortoise(r):
    r = _finite(r, "r")
    if r <= RS:
        raise ValueError("r must exceed r_s")
    return r + RS * math.log(r / RS - 1.0)


def radius_from_tortoise(r_star):
    r_star = _finite(r_star, "r_star")
    target = r_star / RS - 1.0
    if target < -35.0:
        return RS * (1.0 + math.exp(target))
    low = min(-100.0, target - 5.0)
    high = max(10.0, math.log(max(1.0, target + 2.0)) + 2.0)
    while math.exp(high) + high < target:
        high *= 2.0
    for _ in range(120):
        mid = 0.5 * (low + high)
        val = math.exp(mid) + mid
        if val < target:
            low = mid
        else:
            high = mid
    u = 0.5 * (low + high)
    return RS * (1.0 + math.exp(u))


def potential_r_star(r_star):
    r_star = _finite(r_star, "r_star")
    target = r_star / RS - 1.0
    if target < -35.0:
        eps = math.exp(target)
        r = RS * (1.0 + eps)
        return (eps / (1.0 + eps)) * (ELL * (ELL + 1) / r ** 2 + RS / r ** 3)
    return potential_r(radius_from_tortoise(r_star))


@lru_cache(maxsize=1)
def barrier_peak():
    best_r = None
    best_v = -1.0
    steps = 200000
    for index in range(steps + 1):
        r = 2.001 + (10.0 - 2.001) * index / steps
        value = potential_r(r)
        if value > best_v:
            best_v = value
            best_r = r
    return {"r0": best_r, "r_star0": tortoise(best_r), "v0": best_v}


def run_wave(dx=0.1, dt=0.04, steps=2000, half_width=60.0, amplitude=1.0, sigma=4.0, centre=0.0, barrier=True):
    dx = _finite(dx, "dx")
    dt = _finite(dt, "dt")
    half_width = _finite(half_width, "half_width")
    amplitude = _finite(amplitude, "amplitude")
    sigma = _finite(sigma, "sigma")
    centre = _finite(centre, "centre")
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError("steps must be a non-negative integer")
    if dx <= 0.0 or dt <= 0.0 or half_width <= 0.0 or sigma <= 0.0:
        raise ValueError("dx, dt, half_width, and sigma must be positive")
    if dt > dx:
        raise ValueError("CFL violated: dt must not exceed dx")
    count = int(round(2.0 * half_width / dx)) + 1
    if count < 3:
        raise ValueError("grid must contain at least 3 points")
    grid = [-half_width + index * dx for index in range(count)]
    potential = [potential_r_star(value) if barrier else 0.0 for value in grid]
    psi = [amplitude * math.exp(-((value - centre) ** 2) / (2.0 * sigma ** 2)) for value in grid]
    previous = list(psi)
    for index in range(1, count - 1):
        laplacian = (psi[index - 1] - 2.0 * psi[index] + psi[index + 1]) / dx ** 2
        previous[index] = psi[index] + 0.5 * dt ** 2 * (laplacian - potential[index] * psi[index])
    peak = barrier_peak()
    probe_index = min(range(count), key=lambda index: abs(grid[index] - peak["r_star0"]))
    probe = []
    max_abs = max(abs(value) for value in psi)
    for _step in range(steps):
        following = [0.0] * count
        for index in range(1, count - 1):
            laplacian = (psi[index - 1] - 2.0 * psi[index] + psi[index + 1]) / dx ** 2
            following[index] = 2.0 * psi[index] - previous[index] + dt ** 2 * (laplacian - potential[index] * psi[index])
        previous = psi
        psi = following
        probe.append(psi[probe_index])
        current_max = max(abs(value) for value in psi)
        if current_max > max_abs:
            max_abs = current_max
    left = sum(value ** 2 for value, position in zip(psi, grid) if position < peak["r_star0"] - 5.0) * dx
    trapped = sum(value ** 2 for value, position in zip(psi, grid) if abs(position - peak["r_star0"]) <= 5.0) * dx
    right = sum(value ** 2 for value, position in zip(psi, grid) if position > peak["r_star0"] + 5.0) * dx
    total = left + trapped + right
    return {
        "dx": dx,
        "dt": dt,
        "steps": steps,
        "time": steps * dt,
        "half_width": half_width,
        "grid_points": count,
        "barrier": barrier,
        "max_abs_psi": max_abs,
        "final_left_norm": left,
        "final_trapped_norm": trapped,
        "final_right_norm": right,
        "final_total_norm": total,
        "left_fraction": left / total if total else 0.0,
        "trapped_fraction": trapped / total if total else 0.0,
        "right_fraction": right / total if total else 0.0,
        "probe_final": probe[-1] if probe else 0.0,
        "probe_max_abs_tail": max((abs(value) for value in probe[len(probe) // 2:]), default=0.0),
    }


def qnm(mass_solar):
    mass_solar = _finite(mass_solar, "mass_solar")
    if mass_solar <= 0.0:
        raise ValueError("mass_solar must be positive")
    frequency = OMEGA_R * F_SCALE_HZ / mass_solar
    gamma = OMEGA_I * F_SCALE_HZ / mass_solar
    return {
        "mass_solar": mass_solar,
        "omega_r": OMEGA_R,
        "omega_i": OMEGA_I,
        "quality_factor": OMEGA_R / (2.0 * OMEGA_I),
        "frequency_hz": frequency,
        "gamma_hz": gamma,
        "tau_seconds": 1.0 / (2.0 * math.pi * gamma),
        "schwarzschild_radius_km": 2.95325 * mass_solar,
    }


def mass_for_frequency(frequency_hz):
    frequency_hz = _finite(frequency_hz, "frequency_hz")
    if frequency_hz <= 0.0:
        raise ValueError("frequency_hz must be positive")
    return OMEGA_R * F_SCALE_HZ / frequency_hz


def calculate():
    peak = barrier_peak()
    barrier_run = run_wave(barrier=True)
    flat_run = run_wave(barrier=False)
    design_mass = mass_for_frequency(440.0)
    design = qnm(design_mass)
    master = solve(Sense(gap_m=30e-9, fork_drift_hz=0.0))
    return {
        "formula": "d2psi/dt2 = d2psi/dr*2 - V(r*) psi",
        "potential": "V(r) = (1 - r_s/r) [l(l+1)/r^2 + r_s/r^3], l=2, r_s=2",
        "tortoise": "r* = r + r_s ln(r/r_s - 1)",
        "packet": "psi(r*,0) = exp(-(r*)^2/(2*4^2)), dpsi/dt(r*,0) = 0",
        "barrier_peak": peak,
        "barrier_run": barrier_run,
        "flat_run": flat_run,
        "qnm_design_440hz": design,
        "master_computer": master,
        "wave_negative_rho_j_m3": 0.0,
        "wave_role": "advisory sensing and stability only",
        "state": master["state"],
        "bubble_claim": False,
    }


def main():
    sys.stdout.write(json.dumps(calculate(), indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
