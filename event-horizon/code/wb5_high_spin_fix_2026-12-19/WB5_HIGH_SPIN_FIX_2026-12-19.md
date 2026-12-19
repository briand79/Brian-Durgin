# WB-5 high-spin precision fix — Teukolsky s = ±2

Brian Durgin, 2026-12-19. Paper/simulation only. Negative-energy source
open; manufacturing closed. Moves no Event Horizon formula or design;
solver tooling beside WB-001 / WB-4 / WB-5.

## What was wrong

The first WB-5 solver restricted the cos(theta) matrix to same-parity
harmonics before squaring it. cos(theta) couples l to l±1, so that
restriction dropped the intermediate opposite-parity states in
cos^2(theta) and, for s ≠ 0, the parity mixing from the 2cs cos(theta)
term. The angular separation constant A was therefore wrong at every
nonzero spin, worst at high spin: a/M = 0.9 came out
0.675231 − 0.065557i against the published Leaver value
0.671614 − 0.064869i, and a/M = 0.99 was seeded and unverified.
The radial series truncation was not the limiting error.

## Fix

- Angular: full spin-weighted spherical-harmonic basis, no parity
  restriction. A from diag(l(l+1) − s(s+1)) − c²cos²θ + 2cs cosθ,
  c = aω, basis convergence checked 20 vs 60 states (< 1e-9 at 0.99).
- Radial: Leaver three-term recurrence continued fraction
  (Leaver 1985, eqs. 25–26 form), depth 3000, secant root in ω with
  A recomputed at each step; depth 1000 vs 6000 agree < 1e-9 at
  a/M = 0.9 and 0.99.
- Radial equation coefficient corrected in the master file:
  ΔR″ + 2(s+1)(r−1)R′ + [K²/Δ − 2is(r−1)K/Δ + 4isωr − λ]R = 0,
  λ = ₛA_lm + a²ω² − 2amω.

## Results, l = m = 2 fundamental, s = −2 and s = +2 isospectral

| a/M | ωM computed | published (6-digit table) | abs. diff |
|---|---|---|---|
| 0.00 | 0.3736716844 − 0.0889623157i | 0.373672 − 0.088962i | 4.4e-7 |
| 0.30 | 0.4195266818 − 0.0877292719i | 0.419527 − 0.087729i | 4.2e-7 |
| 0.60 | 0.4940447818 − 0.0837652022i | 0.494045 − 0.083765i | 3.0e-7 |
| 0.90 | 0.6716142721 − 0.0648692359i | 0.671614 − 0.064869i | 3.6e-7 |
| 0.99 | 0.8708926587 − 0.0293904242i | 0.870893 − 0.029390i | 5.5e-7 |

Differences are at the rounding level of the published six-digit
table. Continued-fraction residuals < 1e-14. s = +2 gives the same
frequencies to < 1e-9 at every spin, with ₋₂A − ₊₂A = 4 exactly.

Angular separation constants (s = −2): a/M 0.9:
A = 2.1098195941 + 0.2111235789i; a/M 0.99:
A = 1.1196449289 + 0.1179539201i.

## Honest limits

Fundamental mode only, no overtones. Double precision; quoted digits
beyond the published table rest on depth/basis convergence and
isospectrality checks, not on a higher-precision arithmetic audit.
Near-extremal a/M > 0.99 not computed here. Standard Teukolsky/Leaver
physics; WB-001 is Brian's, WB-4/WB-5 slots added 2026-12-19 on his
order, equations not rewritten.

## Tests

7/7 PASS: angular limits, ₋₂A − ₊₂A = 4, angular basis convergence,
published table s = −2, isospectrality s = +2, high-spin depth
convergence, continued-fraction residual at published values.
