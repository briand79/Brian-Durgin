# Event Horizon — Kerr QNM Excitation Factors B (scalar)

Brian Durgin design record. Code written under Brian's orders, open source
under his name. Paper/simulation only. Negative-energy source open.
Manufacturing closed. No video, nothing posted.

Date: 2026-12-19. Units G = c = M = 1. Next step after the Schwarzschild
excitation/greybody package, whose stated limit was: Kerr excitation
factors not computed. This package closes that limit for scalar modes.
Master file not edited here; master note in this package.

## Definition and method

Scalar (s = 0) Teukolsky radial equation, fundamental modes l = m = 1
and l = m = 2, spins a/M = 0, 0.3, 0.6, 0.9, 0.99. Frequencies from
the WB-4 Leaver package (l = m = 1) and the same Leaver solver run for
l = m = 2 (continued-fraction residuals below 1e-13).

Excitation factor (standard Berti-Leaver definition), at a QNM omega
where A_in(omega) = 0:

B = [ A_out / (2 omega) ] / (dA_in/domega)   evaluated at the QNM

Horizon-normalized solution ingoing at the horizon,
R ~ exp(-i k r*) with k = omega - m Omega_H,
Omega_H = a / (2 r_+); at infinity
R ~ [A_in exp(-i omega r*) + A_out exp(+i omega r*)] / r.
Phase of B follows the Kerr tortoise convention
r* = r + (2 r_+/(r_+ - r_-)) ln((r - r_+)/2)
     - (2 r_-/(r_+ - r_-)) ln((r - r_-)/2).

Numerics: the first-derivative term is removed exactly with
Y = sqrt(r^2 + a^2) R, giving Y'' + Q(r) Y = 0 in r*; RK4 integration
from the horizon and from r* = 55 inward, matched at r* = 0.
Asymptotic basis carries a 10-term 1/r series whose coefficients are
solved from the radial equation itself (formal-series Newton solve).
Angular eigenvalue A_lm from the full-basis spheroidal solver;
lambda = A_lm + a^2 omega^2 - 2 a m omega.
dA_in/domega by Richardson-extrapolated central differences.
Horizon start r* = -65, and r* = -150 at a/M = 0.99 where the
near-extremal tortoise stretching requires it.

## Results

| l = m | a/M | omega M | B | |B| |
|---|---|---|---|---|
| 1 | 0.00 | 0.2929361333 - 0.0976599889i | -0.15067241 + 0.02281464i | 0.15238990 |
| 1 | 0.30 | 0.3201264576 - 0.0966913169i | -0.15182171 - 0.00297704i | 0.15185089 |
| 1 | 0.60 | 0.3602846874 - 0.0922424822i | -0.13821218 - 0.04825588i | 0.14639411 |
| 1 | 0.90 | 0.4372338080 - 0.0718481321i | -0.03623200 - 0.10381044i | 0.10995165 |
| 1 | 0.99 | 0.4934232838 - 0.0367119850i | +0.02920158 - 0.02749931i | 0.04011165 |
| 2 | 0.00 | 0.4836438722 - 0.0967587760i | +0.11935472 + 0.01342850i | 0.12010776 |
| 2 | 0.30 | 0.5369791720 - 0.0958385370i | +0.10702067 + 0.05294842i | 0.11940250 |
| 2 | 0.60 | 0.6173637080 - 0.0912453958i | +0.05020482 + 0.10289379i | 0.11448868 |
| 2 | 0.90 | 0.7816382887 - 0.0692893119i | -0.08377238 - 0.00023091i | 0.08377269 |
| 2 | 0.99 | 0.9280281690 - 0.0310633689i | +0.02626266 + 0.01114295i | 0.02852880 |

Reading: |B| falls monotonically with spin for both modes — the
fundamental scalar modes become intrinsically harder to excite toward
extremality, by a factor 3.8 (l = m = 1) and 4.2 (l = m = 2) between
a/M = 0 and 0.99 — while the phase of B rotates steadily, crossing
the real axis near a/M = 0.9 for l = m = 2 (Im B = -0.00023 there).

## Validation

- a/M = 0 rows reproduce the Schwarzschild excitation package:
  l = 1 B = -0.15067047 + 0.02281444i there, -0.15067241 + 0.02281464i
  here (difference 2e-6); l = 2 difference below 1e-7. Independent
  radial equation, tortoise coordinate and extraction.
- |A_in/A_out| at the tabulated QNM frequencies: below 2e-5 for
  a/M <= 0.9, 2.6e-4 (l = m = 1) and 4.8e-5 (l = m = 2) at a/M = 0.99.
- Step halving (h = 0.01 to 0.005) changes B by below 1e-5;
  extraction radius r* = 45 vs 55 changes B by below 5e-5 at a/M = 0.9.
- Horizon-start scan: B is on a plateau for r* start -55 to -90 at
  a/M <= 0.9; at a/M = 0.99, r* start -150 vs -180 changes B by
  about 1e-4, which sets the near-extremal accuracy.

## Honest limits

- Scalar s = 0, fundamental l = m = 1, 2 only. Electromagnetic
  s = +/-1 and gravitational s = +/-2 Kerr excitation factors are
  not claimed here: direct Teukolsky A_in extraction for s = -2 was
  tested and is ill-conditioned (A_in unstable against extraction
  radius while A_out is stable); those need the Sasaki-Nakamura
  transformation or a continued-fraction derivative method, which is
  the next step, not this one.
- Accuracy about 1e-5 in B for a/M <= 0.9, about 1e-4 at a/M = 0.99.
  Double precision throughout; a/M > 0.99 not computed.
- B is the intrinsic, source-independent part of ringdown amplitude;
  any source overlap multiplies it. No source model is included.
- Moves no Event Horizon formula or design. Solver tooling only.
  Negative-energy source remains open; manufacturing closed.

Tests 14/14 PASS (test_kerr_excitation.py).
