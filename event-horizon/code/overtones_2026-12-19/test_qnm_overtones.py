from qnm_overtones import SPINS, find_qnm, solve_family

# Published Schwarzschild values (6-digit rounded literature tables).
SCHW = {
    (0, 1): [0.292936 - 0.097660j, 0.264449 - 0.306257j,
             0.229539 - 0.540133j],
    (-2, 2): [0.373672 - 0.088962j, 0.346711 - 0.273915j,
              0.301053 - 0.478277j],
}
# Fundamental tables from the two prior 2026-12-19 packages.
FUND_SCALAR = {0.0: 0.2929361333 - 0.0976599889j,
               0.9: 0.4372338080 - 0.0718481321j,
               0.99: 0.4934232838 - 0.0367119850j}
FUND_GRAV = {0.0: 0.3736716844 - 0.0889623157j,
             0.9: 0.6716142721 - 0.0648692359j,
             0.99: 0.8708926587 - 0.0293904242j}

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


scalar = solve_family(0, 1, 1)
grav = solve_family(-2, 2, 2)

for (s, l), fam in [((0, 1), scalar), ((-2, 2), grav)]:
    for n in range(3):
        check(f"schwarzschild s={s} n={n} vs published",
              abs(fam[(n, 0.0)][0] - SCHW[(s, l)][n]) < 2e-6)

check("scalar n=0 matches Leaver package",
      all(abs(scalar[(0, a)][0] - w) < 1e-9 for a, w in FUND_SCALAR.items()))
check("grav n=0 matches WB5 fix package",
      all(abs(grav[(0, a)][0] - w) < 1e-9 for a, w in FUND_GRAV.items()))
check("residuals small",
      all(v[2] < 1e-12 for v in list(scalar.values()) + list(grav.values())))
check("damping grows with overtone number at every spin",
      all(abs(fam[(0, a)][0].imag) < abs(fam[(1, a)][0].imag)
          < abs(fam[(2, a)][0].imag)
          for fam in (scalar, grav) for a in SPINS))
check("real part rises with spin, every overtone",
      all(fam[(n, SPINS[i + 1])][0].real > fam[(n, SPINS[i])][0].real
          for fam in (scalar, grav) for n in range(3) for i in range(4)))
check("grav overtones approach m*Omega_H from above at a=0.99",
      all(0.86 < grav[(n, 0.99)][0].real < 0.88 for n in range(3)))

for s, l, m, fam in [(0, 1, 1, scalar), (-2, 2, 2, grav)]:
    for n in (1, 2):
        w1, _, _ = find_qnm(s, 0.99, fam[(n, 0.99)][0], l, m, n, depth=1000)
        w2, _, _ = find_qnm(s, 0.99, fam[(n, 0.99)][0], l, m, n, depth=6000)
        check(f"depth convergence s={s} n={n} a=0.99", abs(w1 - w2) < 1e-9)

w_plus, A_plus, _ = find_qnm(2, 0.9, grav[(1, 0.9)][0], 2, 2, 1)
check("isospectral s=+2 grav n=1 a=0.9",
      abs(w_plus - grav[(1, 0.9)][0]) < 1e-9
      and abs((grav[(1, 0.9)][1] - A_plus) - 4) < 1e-9)

print(f"{passed}/{passed + failed} PASS")
raise SystemExit(1 if failed else 0)
