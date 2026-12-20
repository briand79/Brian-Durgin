import sys

from qnm_higher_modes import (EXTREMAL_SPINS, FAMILIES, SPINS, find_qnm,
                              horizon_omega, solve_family, spheroidal_A)

REFERENCE = {
    (0, 3): 0.6753662325 - 0.09649962773j,
    (0, 4): 0.8674156417 - 0.09639169235j,
    (-1, 3): 0.6568986705 - 0.09561621793j,
    (-1, 4): 0.8530951930 - 0.09585993483j,
    (-2, 3): 0.5994432884 - 0.09270304794j,
    (-2, 4): 0.8091783775 - 0.09416396099j,
}
PRIOR_099 = {
    (0, 1): 0.4934232838 - 0.0367119850j,
    (-2, 2): 0.8708926587 - 0.0293904242j,
}

passed = 0
failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        sys.stdout.write("PASS " + name + "\n")
    else:
        failed += 1
        sys.stdout.write("FAIL " + name + "\n")


families = {}
for s, l in FAMILIES:
    families[(s, l)] = solve_family(s, l)
extremal = {}
for s, l in PRIOR_099:
    extremal[(s, l)] = solve_family(s, l, spins=EXTREMAL_SPINS)

for s, l in FAMILIES:
    check("schwarzschild reference s=" + str(s) + " l=" + str(l),
          abs(families[(s, l)][0.0][0] - REFERENCE[(s, l)]) < 2e-9)

check("residuals below 1e-12",
      all(v[2] < 1e-12 for fam in list(families.values())
          + list(extremal.values()) for v in fam.values()))
check("real part rises with spin in every family",
      all(families[key][SPINS[i + 1]][0].real
          > families[key][SPINS[i]][0].real
          for key in FAMILIES for i in range(len(SPINS) - 1)))
check("damping falls with spin in every family",
      all(abs(families[key][SPINS[i + 1]][0].imag)
          < abs(families[key][SPINS[i]][0].imag)
          for key in FAMILIES for i in range(len(SPINS) - 1)))
check("l=4 real part above l=3 at every spin and field",
      all(families[(s, 4)][a][0].real > families[(s, 3)][a][0].real
          for s in (0, -1, -2) for a in SPINS))
check("extremal rows reproduce prior a=0.99 values",
      all(abs(extremal[key][0.99][0] - w) < 1e-9
          for key, w in PRIOR_099.items()))
check("extremal real part rises from 0.99 to 0.999",
      all(extremal[key][EXTREMAL_SPINS[i + 1]][0].real
          > extremal[key][EXTREMAL_SPINS[i]][0].real
          for key in PRIOR_099 for i in range(len(EXTREMAL_SPINS) - 1)))
check("extremal damping falls from 0.99 to 0.999",
      all(abs(extremal[key][EXTREMAL_SPINS[i + 1]][0].imag)
          < abs(extremal[key][EXTREMAL_SPINS[i]][0].imag)
          for key in PRIOR_099 for i in range(len(EXTREMAL_SPINS) - 1)))
check("grav a=0.999 within 0.001 below m horizon omega",
      0 < 2 * horizon_omega(0.999) - extremal[(-2, 2)][0.999][0].real
      < 0.001)

for s, l, a, fam in [(0, 4, 0.99, families[(0, 4)]),
                     (-2, 4, 0.99, families[(-2, 4)]),
                     (0, 1, 0.999, extremal[(0, 1)]),
                     (-2, 2, 0.999, extremal[(-2, 2)])]:
    w1, A1, r1 = find_qnm(s, a, fam[a][0], l, l, depth=1000)
    w2, A2, r2 = find_qnm(s, a, fam[a][0], l, l, depth=6000)
    check("depth convergence s=" + str(s) + " l=" + str(l)
          + " a=" + str(a), abs(w1 - w2) < 1e-12)

w_plus, A_plus, r_plus = find_qnm(1, 0.9, families[(-1, 3)][0.9][0], 3, 3)
check("isospectral s=+1 EM l=3 a=0.9",
      abs(w_plus - families[(-1, 3)][0.9][0]) < 1e-12
      and abs((families[(-1, 3)][0.9][1] - A_plus) - 2) < 1e-12)
w_plus, A_plus, r_plus = find_qnm(2, 0.9, families[(-2, 4)][0.9][0], 4, 4)
check("isospectral s=+2 grav l=4 a=0.9",
      abs(w_plus - families[(-2, 4)][0.9][0]) < 1e-12
      and abs((families[(-2, 4)][0.9][1] - A_plus) - 4) < 1e-12)
w99 = families[(-2, 4)][0.99][0]
check("angular basis 20 vs 60 grav l=4 a=0.99",
      abs(spheroidal_A(-2, 4, 4, 0.99 * w99, n_basis=20)
          - spheroidal_A(-2, 4, 4, 0.99 * w99, n_basis=60)) < 1e-12)

sys.stdout.write(str(passed) + "/" + str(passed + failed) + " PASS\n")
raise SystemExit(1 if failed else 0)
