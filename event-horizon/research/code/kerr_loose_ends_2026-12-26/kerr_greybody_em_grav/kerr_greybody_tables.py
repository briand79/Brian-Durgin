import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(
    BASE, "..", "..", "EVENT_HORIZON_KERR_HAWKING_TOTALS_2026-12-19"))

import kerr_hawking_totals as kt
import excitation_greybody as eg

SPINS = (0.0, 0.5, 0.9, 0.99)
OMEGAS = np.array([0.05, 0.1, 0.2, 0.3, 0.5, 0.7])
MODES = {
    "em_l1m1": (-1, 1, 1),
    "em_l2m2": (-1, 2, 2),
    "grav_l2m2": (-2, 2, 2),
}
RECORD_A0 = {
    "em_l1m1": np.array([6.80240e-5, 0.00197585, 0.129974, 0.825858,
                         0.999538, 1.00002]),
    "grav_l2m2": np.array([2.68741e-8, 3.05524e-6, 0.000867594, 0.0547906,
                           0.984516, 1.00002]),
}
RECORD_W = np.array([0.05, 0.1, 0.2, 0.3, 0.5, 1.0])


def greybody_row(mode, a, omegas=OMEGAS):
    s, l, m = MODES[mode]
    result = kt.teukolsky_greybody_mode_m(s, l, m, a, omegas)
    return {"mode": mode, "s": s, "l": l, "m": m, "spin": a,
            "omega": np.asarray(omegas, dtype=float),
            "gamma": np.asarray(result["gamma"], dtype=float),
            "gamma_reflection": np.asarray(
                result["gamma_reflection"], dtype=float),
            "lambda": np.asarray(result["lambda"], dtype=float)}


def greybody_tables(spins=SPINS, omegas=OMEGAS):
    rows = []
    for mode in MODES:
        for a in spins:
            rows.append(greybody_row(mode, a, omegas))
    return rows


def rw_reference(mode, omegas=OMEGAS):
    s, l, m = MODES[mode]
    family = "em" if s == -1 else "grav"
    gamma, _, _ = eg.greybody(np.asarray(omegas, dtype=float), l,
                              eg.POTENTIALS[family])
    return gamma


def omega_h(a):
    return kt.horizon_terms(a)[2]


def sigma_abs_family(family, w, l_max=8):
    c = eg.POTENTIALS[family]
    l_min = {"scalar": 0, "em": 1, "grav": 2}[family]
    total = 0.0
    for l in range(l_min, l_max + 1):
        gamma, _, _ = eg.greybody(np.array([w]), l, c)
        total += (2 * l + 1) * gamma[0]
    return np.pi / w ** 2 * total
