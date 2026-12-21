import numpy as np
from excitation_greybody import (MODES, POTENTIALS, absorption_cross_section,
                                 amplitudes, excitation_factor,
                                 excitation_table, greybody,
                                 hawking_scalar_power, kerr_greybody)

passed = 0
failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print(f"PASS {name}")
    else:
        failed += 1
        print(f"FAIL {name}")


rows = excitation_table()
check("excitation four modes", len(rows) == 4)
check("a_in vanishes at qnm",
      all(abs(r["a_in"]) < 5e-6 for r in rows))
check("excitation magnitudes",
      all(0.1 < abs(r["factor"]) < 0.2 for r in rows))
grav = [r for r in rows if r["mode"] == "grav_l2"][0]
check("grav factor value",
      abs(grav["factor"] - (0.126902 + 0.020315j)) < 2e-5)
grav_fine = excitation_factor("grav_l2", h=0.005)
check("excitation step convergence",
      abs(grav_fine["factor"] - grav["factor"]) < 5e-7)

w = np.array([0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0])
gamma1, a_in1, a_out1 = greybody(w, 1, POTENTIALS["scalar"])
check("greybody flux identity",
      np.max(np.abs(np.abs(a_in1) ** 2 - np.abs(a_out1) ** 2 - 1.0)) < 2e-3)
check("greybody bounded",
      np.all(gamma1 >= 0.0) and np.all(gamma1 <= 1.001))
check("greybody rises with omega",
      np.all(np.diff(gamma1) > 0.0))
gamma0, _, _ = greybody(np.array([0.0025, 0.005]), 0, POTENTIALS["scalar"])
check("scalar l0 low omega coefficient",
      abs(gamma0[0] / 0.0025 ** 2 - 16.0) / 16.0 < 0.03
      and gamma0[1] / 0.005 ** 2 > gamma0[0] / 0.0025 ** 2)
gamma_l2, _, _ = greybody(np.array([0.0125, 0.025]), 2, POTENTIALS["scalar"])
check("scalar l2 low omega slope",
      64.0 < gamma_l2[1] / gamma_l2[0] < 75.0)
sigma_low = absorption_cross_section(0.005, POTENTIALS["scalar"], l_max=2)
check("absorption low omega horizon area",
      abs(sigma_low - 16.0 * np.pi) / (16.0 * np.pi) < 0.05)
sigma_high = absorption_cross_section(1.5, POTENTIALS["scalar"], l_max=14)
check("absorption high omega geometric",
      abs(sigma_high - 27.0 * np.pi) / (27.0 * np.pi) < 0.05)

power, peak = hawking_scalar_power()
check("hawking scalar power", 6.5e-5 < power < 8.5e-5)
check("hawking peak omega", 0.08 < peak < 0.16)

kerr_zero = kerr_greybody(0.3, 0.0)
gamma_schwarz, _, _ = greybody(np.array([0.3]), 1, POTENTIALS["scalar"])
check("kerr zero spin matches schwarzschild",
      abs(kerr_zero["gamma"] - gamma_schwarz[0]) < 1e-4)
kerr_super = kerr_greybody(0.2, 0.9)
check("kerr superradiance negative gamma",
      kerr_super["gamma"] < 0.0 and kerr_super["k_horizon"] < 0.0)
kerr_above = kerr_greybody(0.5, 0.9)
check("kerr above superradiant band positive",
      kerr_above["gamma"] > 0.9 and kerr_above["k_horizon"] > 0.0)

a_in_real, a_out_real = amplitudes(np.array([0.3]), 1, POTENTIALS["scalar"])
check("real omega amplitudes flux",
      abs(abs(a_in_real[0]) ** 2 - abs(a_out_real[0]) ** 2 - 1.0) < 1e-3)
check("modes table frequencies",
      abs(MODES["grav_l2"][2] - (0.3736716844 - 0.0889623157j)) < 1e-12)

print(f"{passed}/{passed + failed} PASS")
raise SystemExit(1 if failed else 0)
