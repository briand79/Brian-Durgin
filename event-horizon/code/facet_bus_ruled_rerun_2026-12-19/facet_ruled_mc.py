import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "EVENT_HORIZON_FACET_TOLERANCE_2026-12-19"))

import facet_geometry as fg
import facet_tolerance_mc as mc

SEED = mc.SEED
N_SAMPLES = mc.N_SAMPLES
RULED_CLASS = "precision"
RULED_MOUNTS = 8

HALF_M = fg.FACET_SIDE_M / 2.0
MOUNT_XY_M = (
    (-HALF_M, -HALF_M), (HALF_M, -HALF_M), (-HALF_M, HALF_M), (HALF_M, HALF_M),
    (0.0, -HALF_M), (0.0, HALF_M), (-HALF_M, 0.0), (HALF_M, 0.0),
)
HALF_DIAGONAL_MM = 1000.0 * fg.FACET_SIDE_M / np.sqrt(2.0)


def design_matrix():
    rows = []
    for x_m, y_m in MOUNT_XY_M:
        rows.append((1.0, 1000.0 * x_m, 1000.0 * y_m))
    return np.array(rows)


def analytic_piston_std_mm(tolerances):
    mount_var = tolerances["mount_mm"] ** 2 / 3.0 / RULED_MOUNTS
    other_var = sum(tolerances[k] ** 2 / 3.0 for k in ("flatness_mm", "seat_mm", "thermal_mm"))
    return float(np.sqrt(mount_var + other_var))


def analytic_slope_std_rad(tolerances):
    sigma_e = tolerances["mount_mm"] / np.sqrt(3.0)
    a = design_matrix()
    sxx = float(np.sum(a[:, 1] ** 2))
    return float(sigma_e / np.sqrt(sxx))


def analytic_tilt_rms_deg(tolerances):
    slope = analytic_slope_std_rad(tolerances)
    return float(np.degrees(np.sqrt(2.0) * slope))


def run_ruled(n=N_SAMPLES, seed=SEED):
    tolerances = mc.CLASSES[RULED_CLASS]
    rng = np.random.default_rng(seed)
    a = design_matrix()
    pinv = np.linalg.pinv(a)
    errors = rng.uniform(-tolerances["mount_mm"], tolerances["mount_mm"], (n, RULED_MOUNTS))
    coef = errors @ pinv.T
    fitted = coef @ a.T
    residuals = errors - fitted
    mount_residual_max = np.max(np.abs(residuals), axis=1)
    piston_mount = coef[:, 0]
    common = np.zeros(n)
    for key in ("flatness_mm", "seat_mm", "thermal_mm"):
        common = common + rng.uniform(-tolerances[key], tolerances[key], n)
    piston = piston_mount + common
    tilt_rad = np.sqrt(coef[:, 1] ** 2 + coef[:, 2] ** 2)
    tilt_deg = np.degrees(tilt_rad)
    corner = np.abs(piston) + np.tan(tilt_rad) * HALF_DIAGONAL_MM
    piston_abs = np.abs(piston)
    tilt_abs = np.abs(tilt_deg)
    return {
        "class": RULED_CLASS,
        "mounts_per_facet": RULED_MOUNTS,
        "mount_layout": "corners + edge midpoints",
        "tolerances_mm": {k: float(tolerances[k]) for k in mc.SOURCES},
        "n": int(n),
        "piston_std_mm": float(np.std(piston)),
        "piston_p997_mm": float(np.percentile(piston_abs, 99.7)),
        "piston_max_mm": float(np.max(piston_abs)),
        "tilt_std_deg": float(np.std(tilt_deg)),
        "tilt_rms_deg": float(np.sqrt(np.mean(tilt_deg ** 2))),
        "tilt_p997_deg": float(np.percentile(tilt_abs, 99.7)),
        "tilt_max_deg": float(np.max(tilt_abs)),
        "mount_residual_max_p997_mm": float(np.percentile(mount_residual_max, 99.7)),
        "mount_residual_max_max_mm": float(np.max(mount_residual_max)),
        "corner_p997_mm": float(np.percentile(corner, 99.7)),
        "analytic_piston_std_mm": analytic_piston_std_mm(tolerances),
        "analytic_tilt_rms_deg": analytic_tilt_rms_deg(tolerances),
        "meets_criterion": bool(
            np.percentile(piston_abs, 99.7) <= mc.CRITERION_GAP_MM
            and np.percentile(tilt_abs, 99.7) <= mc.CRITERION_TILT_DEG
        ),
    }


def comparison_original_precision(n=N_SAMPLES, seed=SEED):
    return mc.run_class(RULED_CLASS, n=n, seed=seed)
