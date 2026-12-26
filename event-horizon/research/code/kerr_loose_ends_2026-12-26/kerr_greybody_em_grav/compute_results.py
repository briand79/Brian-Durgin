import json
import os

import numpy as np

import kerr_greybody_tables as kg
import excitation_greybody as eg

BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    out = {"spins": list(kg.SPINS),
           "omegas": [float(w) for w in kg.OMEGAS], "modes": {}}
    for mode in kg.MODES:
        out["modes"][mode] = []
        for a in kg.SPINS:
            row = kg.greybody_row(mode, a)
            out["modes"][mode].append({
                "spin": a,
                "gamma": [float(g) for g in row["gamma"]],
                "gamma_reflection": [float(g)
                                     for g in row["gamma_reflection"]],
                "form_spread_max": float(np.max(np.abs(
                    row["gamma"] - row["gamma_reflection"]))),
                "lambda": [float(v) for v in row["lambda"]],
            })
    controls = {}
    for mode in ("em_l1m1", "grav_l2m2"):
        row = kg.greybody_row(mode, 0.0, kg.RECORD_W)
        controls[mode] = {
            "gamma": [float(g) for g in row["gamma"]],
            "record": [float(g) for g in kg.RECORD_A0[mode]],
            "max_abs_err": float(np.max(np.abs(
                row["gamma"] - kg.RECORD_A0[mode]))),
        }
    gamma_l0, _, _ = eg.greybody(np.array([0.0025]), 0,
                                  eg.POTENTIALS["scalar"])
    controls["sigma_abs_scalar"] = {
        "low_omega_0.005": float(eg.absorption_cross_section(
            0.005, eg.POTENTIALS["scalar"])),
        "high_omega_1.5": float(eg.absorption_cross_section(
            1.5, eg.POTENTIALS["scalar"])),
        "gamma_l0_over_omega_sq_0.0025": float(gamma_l0[0] / 0.0025 ** 2),
        "sixteen_pi": float(16.0 * np.pi),
        "twentyseven_pi": float(27.0 * np.pi),
    }
    controls["sigma_abs_em_0.005"] = float(kg.sigma_abs_family("em", 0.005))
    controls["sigma_abs_grav_0.005"] = float(
        kg.sigma_abs_family("grav", 0.005))
    out["controls_a0"] = controls
    with open(os.path.join(BASE, "RESULTS_2026-12-26.json"), "w") as handle:
        json.dump(out, handle, indent=1)


if __name__ == "__main__":
    main()
