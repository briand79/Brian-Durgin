import json
import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(
    BASE, "..", "..", "EVENT_HORIZON_KERR_HAWKING_TOTALS_2026-12-19"))

import kerr_hawking_totals as kt

SPINS = (0.9, 0.99)
OMEGAS_EXT = np.concatenate([
    np.linspace(0.01, 0.30, 30),
    np.linspace(0.3125, 0.80, 40),
    np.linspace(0.82, 1.80, 33),
    np.linspace(1.85, 2.60, 16),
])
OMEGAS_DENSE = np.concatenate([
    np.linspace(0.005, 1.60, 400),
    np.linspace(1.61, 2.60, 100),
])
RECORD_PATH = os.path.join(
    BASE, "..", "..", "EVENT_HORIZON_KERR_HAWKING_TOTALS_2026-12-19",
    "RESULTS_2026-12-19.json")


def published_totals():
    with open(RECORD_PATH) as handle:
        data = json.load(handle)
    out = {}
    for family in kt.FAMILIES:
        for row in data["families"][family]:
            out[(family, row["spin"])] = row["total"]
    return out


def published_modes():
    with open(RECORD_PATH) as handle:
        data = json.load(handle)
    out = {}
    for family in kt.FAMILIES:
        for row in data["families"][family]:
            for mode in row["modes"]:
                out[(family, row["spin"], mode["l"], mode["m"])] = (
                    mode["power"])
    return out


def l_subtotal(family, l, a, omegas):
    s, l_min, l_cap = kt.FAMILIES[family]
    total = 0.0
    for m in range(-l, l + 1):
        total += kt.mode_power(s, l, m, a, omegas)["power"]
    return total


def tail_report(family, a):
    published = published_totals()[(family, a)]
    base = kt.family_total(family, a, kt.OMEGAS)["total"]
    fine = kt.family_total(family, a, kt.OMEGAS_FINE)["total"]
    ext = kt.family_total(family, a, OMEGAS_EXT)["total"]
    dense_row = kt.family_total(family, a, OMEGAS_DENSE)
    dense = dense_row["total"]
    l5 = l_subtotal(family, 5, a, OMEGAS_DENSE)
    l6 = l_subtotal(family, 6, a, OMEGAS_DENSE)
    corrected = dense + l5 + l6
    ratio = l6 / l5 if l5 > 0.0 else 0.0
    residual = l6 * ratio / (1.0 - ratio) if ratio < 1.0 else float("nan")
    modes = {}
    reference = published_modes()
    for mode in dense_row["modes"]:
        key = (family, a, mode["l"], mode["m"])
        modes["l{}_m{}".format(mode["l"], mode["m"])] = {
            "dense_power": mode["power"],
            "published_grid_power": reference.get(key),
        }
    return {
        "family": family, "spin": a, "published": published,
        "base_recomputed": base,
        "base_rel_err": abs(base - published) / published,
        "fine_grid_total": fine,
        "ext_grid_total": ext,
        "dense_grid_total": dense,
        "omega_shift_fine_fraction": (fine - base) / base,
        "omega_shift_dense_fraction": (dense - base) / base,
        "l5_subtotal": l5, "l6_subtotal": l6,
        "l_tail_fraction_of_corrected": (l5 + l6) / corrected,
        "residual_l7plus_estimate": residual,
        "corrected_total": corrected,
        "total_correction_fraction": (corrected - base) / base,
        "modes": modes,
    }


def full_report(spins=SPINS):
    return {(family, a): tail_report(family, a)
            for family in kt.FAMILIES for a in spins}
