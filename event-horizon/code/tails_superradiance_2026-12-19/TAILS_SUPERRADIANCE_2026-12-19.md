# Tails and superradiance — 2026-12-19

Paper/simulation only. Source open, manufacturing closed, forks sensors
only. Moves no Event Horizon formula or design. Standard physics beside
WB-001/WB-4/WB-5; nothing rewritten.

## Price tails (scalar, Schwarzschild)
Late-time power-law tails after ringdown, fixed r:
psi ~ t^{-(2l+3)} — l=0: t^-3, l=1: t^-5, l=2: t^-7.
At future null infinity: psi ~ u^{-(l+2)}. Along the horizon:
psi ~ v^{-(2l+3)}.
Numeric check (velocity-pulse initial data, envelope fit t>=200M,
observer r*=10M): l=0 slope -3.035 vs Price -3. Higher l amplitudes fall
below the boundary-reflection floor in this run before a clean fit;
their exponents are the analytic Price values, not fitted here.
Time-symmetric psi initial data gives one power steeper; initial-data
class matters and is stated, not hidden.

## Superradiance (scalar l=m=1, Kerr)
Condition: 0 < omega < m*Omega_H, Omega_H = a/(2 M r+).
Flux conservation: |R|^2 = 1 - ((omega-m*Omega_H)/omega) |T|^2, so the
reflected wave is amplified (Z = |R|^2-1 > 0) exactly inside the band.
Numeric scattering integration of the WB-4 radial equation (A11 approx
2-0.2(a omega)^2, horizon ingoing, asymptotic incident/reflected fit):

| a/M | Omega_H | omega | in band | Z |
|---|---|---|---|---|
| 0.00 | 0.000000 | 0.30 | no | -0.508209 |
| 0.50 | 0.133975 | 0.10 | yes | +0.000096 |
| 0.90 | 0.313395 | 0.20 | yes | +0.001437 |
| 0.90 | 0.313395 | 0.30 | yes | +0.001343 |
| 0.99 | 0.433804 | 0.20 | yes | +0.001484 |
| 0.99 | 0.433804 | 0.30 | yes | +0.002975 |
| 0.99 | 0.433804 | 0.45 | no | -0.013659 |

Scalar amplification peaks near 0.3% — small, real, sign-exact in the
integration. WB-4 QNM at a/M=0.99 has Re(omega)=0.493 > Omega_H=0.434,
so the mode itself is not superradiant; scattering waves below 0.434 are.
No energy is created: amplified reflection draws rotational energy,
spinning the hole down. This is not a negative-energy source and does
not close the Event Horizon source gap.

Tests 12/12 PASS.
