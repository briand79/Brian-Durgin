# Event Horizon — Leaver Continued-Fraction QNM Precision Upgrade

Brian Durgin design record. Code written under Brian's orders, open source under his name.
Paper/simulation only. Negative-energy source open. Manufacturing closed.

Date: 2026-12-19. Units G = c = M = 1. Spin weight s = 0 (scalar), l = m = 1.
Parallel to the s = ±2 work; master file not edited here to avoid collision.
Master note: MASTER_NOTE_LEAVER_QNM_2026-12-19.md in this package.

## Method

Leaver ansatz, z = (r - r+) / (r - r-), sigma = (2 r+ omega - a m) / (r+ - r-):

R = exp(i omega r) (r - r+)^(-i sigma) (r - r-)^(-1 + 2 i omega + i sigma) sum a_n z^n

Substituting into the WB-4 radial equation
Delta d/dr (Delta dR/dr) + [K^2 - Delta lambda] R = 0,
lambda = A_lm + a^2 omega^2 - 2 a m omega, and clearing denominators gives
polynomial coefficients P2(z) S'' + P1(z) S' + P0(z) S = 0 with
P2 = d^2 z (1 - z)^2, P1 quadratic, P0 linear, d = r+ - r-.
The code derives P1 and P0 by exact polynomial/rational arithmetic from the
equation itself, not from copied recurrence constants. Coefficient of z^n
gives the three-term recurrence

alpha_n a_(n+1) + beta_n a_n + gamma_n a_(n-1) = 0

alpha_n = P2_1 n(n+1) + P1_0 (n+1)
beta_n  = P2_2 n(n-1) + P1_1 n + P0_0
gamma_n = P2_3 (n-1)(n-2) + P1_2 (n-1) + P0_1

QNM condition (minimal solution, series convergent at infinity):

beta_0 - alpha_0 gamma_1 / (beta_1 - alpha_1 gamma_2 / (beta_2 - ...)) = 0

evaluated backward from depth 500, root by secant iteration from the WB-4
shooting values. Angular A_lm from the WB-4 spheroidal matrix method.

## Results, l = m = 1, fundamental mode

| a/M | omega M (Leaver) | A_11 | WB-4 shooting | difference |
|---|---|---|---|---|
| 0.00 | 0.2929361333 - 0.0976599889i | 2.00000000 | 0.292918 - 0.097652i | 1.98e-5 |
| 0.30 | 0.3201264576 - 0.0966913169i | 1.99832345 + 0.00111475i | 0.320075 - 0.096717i | 5.75e-5 |
| 0.60 | 0.3602846874 - 0.0922424822i | 1.99126056 + 0.00479520i | 0.360325 - 0.092266i | 4.67e-5 |
| 0.90 | 0.4372338080 - 0.0718481321i | 1.96977397 + 0.01024879i | 0.437227 - 0.071856i | 1.04e-5 |
| 0.99 | 0.4934232838 - 0.0367119850i | 1.95228669 + 0.00717940i | 0.493423 - 0.036711i | 1.03e-6 |

## Validation

- Schwarzschild l=m=1: 0.2929361333 - 0.0976599889i vs known
  0.292936 - 0.097660i (rounded literature value), agreement 1.3e-7.
- Schwarzschild l=m=2: 0.4836438722 - 0.0967587760i vs known
  0.483644 - 0.096759i, agreement 2.6e-7.
- Depth convergence at a/M = 0.99: depth 500 vs 2000 differ < 1e-9;
  depth 100 vs 500 differ < 1e-6.
- Continued-fraction residual at roots < 1e-12.
- Tests 11/11 PASS (test_leaver_qnm.py).

This replaces WB-4 shooting accuracy (~1e-4) with continued-fraction
precision for the scalar table. WB-4 equations unchanged; no formula rewritten.

## Honest limits

- Scalar s = 0 only in this package; s = ±2 is the parallel task.
- Fundamental mode l = m = 1 (plus l = m = 2 Schwarzschild check); no overtones.
- Precision limited by double precision and spheroidal basis (20 states),
  not by the continued fraction at depth 500 for these spins.
- Moves no Event Horizon formula or design. Solver tooling only.
