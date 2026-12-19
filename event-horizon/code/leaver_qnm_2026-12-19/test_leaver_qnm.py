import numpy as np
from leaver_qnm import (continued_fraction, find_qnm, polynomial_coefficients,
                        recurrence_coefficients, solve_table, spheroidal_A, WB4_TABLE)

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


rows = solve_table()
check("table five spins", len(rows) == 5)
check("schwarzschild l1 known", abs(rows[0][1] - (0.292936 - 0.097660j)) < 2e-6)
w2, A2, lam2, res2 = find_qnm(0.0, 0.483617 - 0.096734j, l=2, m=2)
check("schwarzschild l2 known", abs(w2 - (0.483644 - 0.096759j)) < 2e-6)
check("residuals small", all(r[4] < 1e-12 for r in rows) and res2 < 1e-12)
check("frequency rises damping falls",
      all(rows[i + 1][1].real > rows[i][1].real for i in range(4))
      and all(abs(rows[i + 1][1].imag) < abs(rows[i][1].imag) for i in range(4)))
check("wb4 agreement 1e-4", all(abs(r[1] - WB4_TABLE[r[0]]) < 1e-4 for r in rows))
depths = [find_qnm(0.99, WB4_TABLE[0.99], depth=d)[0] for d in (100, 500, 2000)]
check("depth convergence 099", abs(depths[2] - depths[1]) < 1e-9 and abs(depths[1] - depths[0]) < 1e-6)
check("spheroidal zero spin", abs(spheroidal_A(1, 1, 0.0) - 2.0) < 1e-12)
P2, P1, P0, sigma, eta = polynomial_coefficients(0.6, 1, rows[2][1], rows[2][3])
check("polynomial degrees", len(P2) == 4 and len(P1) == 3 and len(P0) == 2)
alpha, beta, gamma = recurrence_coefficients(0.6, 1, rows[2][1], rows[2][3], 50)
check("recurrence finite", np.all(np.isfinite(alpha)) and np.all(np.isfinite(beta)) and np.all(np.isfinite(gamma)))
F, A, lam = continued_fraction(0.6, 1, 1, rows[2][1], depth=500, A_prev=rows[2][2])
check("continued fraction zero at root", abs(F) < 1e-12)

print(f"{passed}/{passed + failed} PASS")
raise SystemExit(1 if failed else 0)
