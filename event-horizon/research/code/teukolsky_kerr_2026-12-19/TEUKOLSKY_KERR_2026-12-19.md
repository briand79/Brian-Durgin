# Event Horizon — Full Teukolsky Kerr Scalar Separation

Brian Durgin design record. Code written under Brian's orders, open source under his name.
Paper/simulation only. Negative-energy source open. Manufacturing closed.

Date: 2026-12-19. Units G = c = M = 1. Spin weight s = 0 (scalar).

## Separation

Ansatz: Psi = exp(-i omega t) exp(i m phi) S(theta) R(r).

Angular (spheroidal) equation, c = a omega:

(1/sin theta) d/dtheta (sin theta dS/dtheta)
  + [c^2 cos^2 theta - m^2/sin^2 theta + A_lm(c)] S = 0

Solved by expansion in normalized spherical harmonics of the same m and parity.
cos theta couples l to l +/- 1, so cos^2 theta couples l to l, l +/- 2.
Matrix: diag(l(l+1)) - c^2 (cos^2 matrix). Eigenvalue branch tracked from
A_lm(0) = l(l+1). Basis convergence at a/M = 0.9: A changes < 1e-9 from
8 to 20 basis states.

Radial Teukolsky equation (s = 0):

Delta d/dr (Delta dR/dr) + [K^2 - Delta lambda] R = 0
Delta = r^2 - 2Mr + a^2
K = (r^2 + a^2) omega - a m
lambda = A_lm + a^2 omega^2 - 2 a m omega

Boundary conditions: ingoing at horizon, R ~ (r - r+)^(-i sigma),
sigma = (2 M r+ omega - a m)/(r+ - r-); outgoing at infinity,
R ~ exp(i omega r*) / r. Both imposed with 10-term series solutions
(horizon series in r - r+, infinity series in 1/r), then integrated in
tortoise coordinate r* as u = sqrt(r^2 + a^2) R and matched by
logarithmic-derivative continuity. Complex omega found by secant
iteration with continuation in spin a/M.

## Results, l = m = 1, fundamental mode

| a/M | omega M | A_11 | lambda |
|---|---|---|---|
| 0.00 | 0.292918 - 0.097652i | 2.000000 | 2.000000 |
| 0.30 | 0.320075 - 0.096717i | 1.998324 + 0.001115i | 1.814657 + 0.053573i |
| 0.60 | 0.360325 - 0.092266i | 1.991259 + 0.004797i | 1.602544 + 0.091580i |
| 0.90 | 0.437227 - 0.071856i | 1.969775 + 0.010250i | 1.333430 + 0.088694i |
| 0.99 | 0.493423 - 0.036711i | 1.952287 + 0.007179i | 1.212609 + 0.044360i |

Trend: prograde spin raises frequency, lowers damping.

## Validation against known values

- Schwarzschild l=m=1: computed 0.292918 - 0.097652i;
  known 0.292936 - 0.097660i. Error 2.0e-5.
- Schwarzschild l=m=2: computed 0.483617 - 0.096734i;
  known 0.483644 - 0.096759i. Error 3.7e-5.
- A_lm(0) = l(l+1) exact. Small-c: A_11 = 2 - 0.2 c^2 + O(c^4), matched.
- Tests 8/8 PASS (test_teukolsky_kerr.py).

## Honest limits

- Scalar s = 0 only. No electromagnetic s = +/-1 or gravitational s = +/-2.
- Shooting accuracy ~1e-4 in omega, set by boundary placement and the
  growing-mode contamination intrinsic to QNM shooting. Not a
  continued-fraction (Leaver) precision table.
- Near-extremal a/M = 0.99 needs spin continuation in 0.01 steps;
  larger steps jump mode branch.
- Moves no Event Horizon formula or design. Solver tooling only.
