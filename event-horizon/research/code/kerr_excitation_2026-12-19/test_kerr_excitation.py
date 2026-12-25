import numpy as np
from kerr_excitation import (MODES, SPINS, excitation_factor,
                             excitation_table, spheroidal_a, tortoise)

rows = excitation_table()
by_key = {(row["mode"], row["spin"]): row for row in rows}

assert len(rows) == 10
assert SPINS == (0.0, 0.3, 0.6, 0.9, 0.99)
assert abs(by_key[("scalar_l1m1", 0.0)]["factor"]
           - (-0.15067047 + 0.02281444j)) < 2e-6
assert abs(by_key[("grav_l2m2", 0.0)]["factor"]
           - (0.12690236 + 0.02031510j)) < 2e-6
assert max(abs(row["a_in"]) for row in rows
           if row["mode"] == "scalar_l1m1") < 2e-6
assert max(abs(row["a_in"]) for row in rows
           if row["mode"] == "grav_l2m2") < 5e-5
scalar_mags = [abs(by_key[("scalar_l1m1", a)]["factor"]) for a in SPINS]
assert all(scalar_mags[i] > scalar_mags[i + 1] for i in range(4))
grav_mags = [abs(by_key[("grav_l2m2", a)]["factor"]) for a in SPINS]
assert all(grav_mags[i] > grav_mags[i + 1] for i in range(4))
assert abs(by_key[("scalar_l1m1", 0.99)]["factor"]
           - (0.029255 - 0.027549j)) < 2e-5
assert abs(by_key[("grav_l2m2", 0.99)]["factor"]
           - (-0.048050 + 0.032944j)) < 2e-5
assert abs(by_key[("scalar_l1m1", 0.9)]["factor"]
           - (-0.036237 - 0.103802j)) < 2e-5
assert abs(by_key[("grav_l2m2", 0.9)]["factor"]
           - (-0.098707 - 0.021696j)) < 2e-5
fine_scalar = excitation_factor("scalar_l1m1", 0.99, h_step=0.0025)
assert abs(fine_scalar["factor"]
           - by_key[("scalar_l1m1", 0.99)]["factor"]) < 2e-5
fine_grav = excitation_factor("grav_l2m2", 0.6, h_step=0.0025)
assert abs(fine_grav["factor"]
           - by_key[("grav_l2m2", 0.6)]["factor"]) < 2e-5
near_grav = excitation_factor("grav_l2m2", 0.3, x_out=40.0)
assert abs(near_grav["factor"]
           - by_key[("grav_l2m2", 0.3)]["factor"]) < 2e-5
shifted_scalar = excitation_factor("scalar_l1m1", 0.6, x_match=5.0)
assert abs(shifted_scalar["factor"]
           - by_key[("scalar_l1m1", 0.6)]["factor"]) < 2e-5
horizon_grav = excitation_factor("grav_l2m2", 0.99, delta_start=0.01)
assert abs(horizon_grav["factor"]
           - by_key[("grav_l2m2", 0.99)]["factor"]) < 1e-9
assert MODES["scalar_l1m1"][2][0.99] == 0.4934232838 - 0.0367119850j
assert MODES["grav_l2m2"][2][0.99] == 0.8708926587 - 0.0293904242j
assert abs(by_key[("grav_l2m2", 0.0)]["c0"]
           - (22.9324522116 - 4.4840602128j)) < 1e-9
assert abs(by_key[("grav_l2m2", 0.0)]["factor_teukolsky"]) < 0.01
assert abs(spheroidal_a(0, 1, 1, 0.0) - 2.0) < 1e-12
assert abs(spheroidal_a(-2, 2, 2, 0.0) - 4.0) < 1e-12
assert abs(tortoise(3.0, 0.0) - (3.0 + 2.0 * np.log(0.5))) < 1e-14
assert abs(by_key[("scalar_l1m1", 0.99)]["big_a"]
           - (1.95228669 + 0.00717940j)) < 1e-7
assert abs(by_key[("grav_l2m2", 0.99)]["big_a"]
           - (1.11964493 + 0.11795392j)) < 1e-7
