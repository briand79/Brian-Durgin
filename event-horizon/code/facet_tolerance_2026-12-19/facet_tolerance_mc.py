import numpy as np

import facet_geometry as fg

SEED = 20261219
N_SAMPLES = 200000
BASELINE_M = fg.FACET_SIDE_M
CRITERION_GAP_MM = 10.0
CRITERION_TILT_DEG = 0.10

CLASSES = {
    u"coarse": {u"mount_mm": 5.0, u"flatness_mm": 3.0, u"seat_mm": 5.0, u"thermal_mm": 4.0},
    u"standard": {u"mount_mm": 2.0, u"flatness_mm": 1.0, u"seat_mm": 2.0, u"thermal_mm": 1.5},
    u"precision": {u"mount_mm": 0.5, u"flatness_mm": 0.3, u"seat_mm": 0.5, u"thermal_mm": 0.4},
}

SOURCES = (u"mount_mm", u"flatness_mm", u"seat_mm", u"thermal_mm")


def analytic_gap_std_mm(tolerances):
    var = sum((tolerances[k] ** 2) / 3.0 for k in SOURCES)
    return float(np.sqrt(var))


def analytic_tilt_std_deg(tolerances):
    mount = tolerances[u"mount_mm"]
    diff_std_mm = np.sqrt(2.0 * mount ** 2 / 3.0)
    return float(np.degrees(diff_std_mm / (BASELINE_M * 1000.0)))


def run_class(name, n=N_SAMPLES, seed=SEED):
    tolerances = CLASSES[name]
    rng = np.random.default_rng(seed)
    parts = {k: rng.uniform(-tolerances[k], tolerances[k], n) for k in SOURCES}
    gap_mm = sum(parts[k] for k in SOURCES)
    mount_a = rng.uniform(-tolerances[u"mount_mm"], tolerances[u"mount_mm"], n)
    mount_b = rng.uniform(-tolerances[u"mount_mm"], tolerances[u"mount_mm"], n)
    tilt_deg = np.degrees((mount_a - mount_b) / (BASELINE_M * 1000.0))
    corner_mm = gap_mm + np.abs(np.tan(np.radians(tilt_deg))) * (BASELINE_M * 1000.0) / 2.0
    gap_abs = np.abs(gap_mm)
    tilt_abs = np.abs(tilt_deg)
    return {
        u"class": name,
        u"tolerances_mm": {k: float(tolerances[k]) for k in SOURCES},
        u"n": int(n),
        u"gap_std_mm": float(np.std(gap_mm)),
        u"gap_p99_mm": float(np.percentile(gap_abs, 99.0)),
        u"gap_p997_mm": float(np.percentile(gap_abs, 99.7)),
        u"gap_max_mm": float(np.max(gap_abs)),
        u"gap_worst_case_mm": float(sum(tolerances[k] for k in SOURCES)),
        u"tilt_std_deg": float(np.std(tilt_deg)),
        u"tilt_p997_deg": float(np.percentile(tilt_abs, 99.7)),
        u"tilt_max_deg": float(np.max(tilt_abs)),
        u"corner_p997_mm": float(np.percentile(corner_mm, 99.7)),
        u"frac_gap_within_criterion": float(np.mean(gap_abs <= CRITERION_GAP_MM)),
        u"frac_tilt_within_criterion": float(np.mean(tilt_abs <= CRITERION_TILT_DEG)),
        u"meets_criterion": bool(np.percentile(gap_abs, 99.7) <= CRITERION_GAP_MM and np.percentile(tilt_abs, 99.7) <= CRITERION_TILT_DEG),
    }


def run_all(n=N_SAMPLES, seed=SEED):
    return {name: run_class(name, n=n, seed=seed) for name in CLASSES}
