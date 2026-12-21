import os
import sys

import numpy as np

def trapezoid(y, x=None, dx=1.0):
    integrate = getattr(np, "trapezoid", None)
    if integrate is None:
        integrate = np.trapz
    return integrate(y, x=x, dx=dx)


BASE = os.path.dirname(os.path.abspath(__file__))
for sibling in ("kerr_greybody_overtone_fit_2026-12-19",
                "excitation_greybody_2026-12-19"):
    sys.path.insert(0, os.path.join(BASE, "..", sibling))

import excitation_greybody as eg
import kerr_greybody_overtone as kg

SPINS = (0.0, 0.5, 0.9, 0.99)
OMEGAS = np.concatenate([
    np.linspace(0.03, 0.30, 10),
    np.linspace(0.34, 0.80, 12),
    np.linspace(0.86, 1.40, 10),
])
SCALAR_RECORD_POWER = 7.4382e-5


def horizon_terms(a):
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    temp = np.sqrt(1.0 - a * a) / (4.0 * np.pi * r_plus) if a < 1.0 else 0.0
    omega_h = a / (2.0 * r_plus) if a > 0.0 else 0.0
    return r_plus, temp, omega_h


def kerr_mode_power(s, l, a, omegas=OMEGAS):
    result = kg.greybody_mode(s, l, a, omegas)
    gamma = np.clip(result["gamma"], -2.0, 1.0)
    _, temp, omega_h = horizon_terms(a)
    m = l
    if temp <= 0.0:
        return {"spin": a, "s": s, "l": l, "power": 0.0,
                "gamma": gamma, "omega": omegas, "temp": temp}
    arg = (omegas - m * omega_h) / temp
    occupation = np.where(arg > 40.0, 0.0, 1.0 / np.expm1(np.clip(arg, -40.0, 40.0)))
    spectrum = gamma * omegas * occupation / (2.0 * np.pi)
    power = float(trapezoid(spectrum, omegas))
    peak = float(omegas[int(np.argmax(np.abs(spectrum)))])
    return {"spin": a, "s": s, "l": l, "power": power, "peak_omega": peak,
            "gamma": gamma, "omega": omegas, "temp": float(temp),
            "spectrum": spectrum}


def schwarzschild_family_power(family, l_min, l_max):
    c = eg.POTENTIALS[family]
    w = np.concatenate([
        np.linspace(0.004, 0.05, 24),
        np.linspace(0.052, 0.60, 160),
        np.linspace(0.61, 1.60, 100),
    ])
    total_gamma = np.zeros_like(w)
    for l in range(l_min, l_max + 1):
        gamma, _, _ = eg.greybody(w, l, c)
        total_gamma += (2 * l + 1) * gamma
    occupation = 1.0 / np.expm1(8.0 * np.pi * w)
    spectrum = total_gamma * w * occupation / (2.0 * np.pi)
    return float(trapezoid(spectrum, w)), w, spectrum


def schwarzschild_totals():
    scalar, _, _ = schwarzschild_family_power("scalar", 0, 6)
    em, _, _ = schwarzschild_family_power("em", 1, 6)
    grav, _, _ = schwarzschild_family_power("grav", 2, 6)
    return {"scalar": scalar, "em": em, "grav": grav}


def kerr_table():
    rows = []
    for s, l in ((-1, 1), (-2, 2)):
        for a in SPINS:
            rows.append(kerr_mode_power(s, l, a))
    return rows


def gamma_anchor_check():
    checks = []
    for s, l, family in ((-1, 1, "em"), (-2, 2, "grav")):
        w = np.array([0.1, 0.3, 0.5])
        kerr = kg.greybody_mode(s, l, 0.0, w)
        ref, _, _ = eg.greybody(w, l, eg.POTENTIALS[family])
        checks.append((family, w, kerr["gamma"], ref))
    return checks
