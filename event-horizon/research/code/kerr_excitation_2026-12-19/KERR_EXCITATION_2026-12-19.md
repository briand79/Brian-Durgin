# Event Horizon — Kerr QNM Excitation Factors B

Brian Durgin design record. Code written under Brian's orders, open source
under his name. Paper/simulation only. Negative-energy source open.
Manufacturing closed. No video, nothing posted.

Date: 2026-12-19. Units G = c = M = 1. This finishes the Kerr step left
open by the Schwarzschild excitation/greybody package: scalar s = 0,
l = m = 1 and gravitational s = -2, l = m = 2, fundamental modes,
spins a/M = 0, 0.3, 0.6, 0.9, 0.99. Frequencies are the WB-4 Leaver
scalar table and the WB-5 high-spin-fix gravitational table, unchanged.
Master file not edited here; master note in this package.
WB-001 is Brian's, untouched; Teukolsky/Leaver/Sasaki-Nakamura are
standard physics.

## Definition and convention

Excitation factor (Berti-Leaver definition), at a QNM frequency omega
where A_in(omega) = 0:

B = [ A_out / (2 omega) ] / (dA_in/domega)   evaluated at the QNM

Tortoise coordinate (same convention as the Schwarzschild package at
a = 0, where it reduces to x = r + 2 ln(r/2 - 1)):

x = r + (2 r_+/(r_+ - r_-)) ln((r - r_+)/2)
      - (2 r_-/(r_+ - r_-)) ln((r - r_-)/2),   dx/dr = (r^2 + a^2)/Delta

Radial Teukolsky function R, spin weight s, lambda =
A_lm + a^2 omega^2 - 2 a m omega, horizon wave number
k = omega - m Omega_H, Omega_H = a/(2 r_+). Horizon-ingoing solution:

R ~ Delta^(-s) exp(-i k x)          at the horizon
R ~ A_in r^(-1) exp(-i omega x)
    + A_out r^(-2s-1) exp(+i omega x)   at infinity

Scalar s = 0: B above is reported directly. At a = 0 the variable
Y = sqrt(r^2 + a^2) R used in the code is exactly the Schwarzschild
master function psi = r R of the prior package, so the a = 0 row is
the same quantity, not a rescaled one.

Gravitational s = -2: the raw Teukolsky B from the amplitudes above
(B_T in the table) is not the Regge-Wheeler quantity at a = 0; it is
smaller by a factor of about 67. The reported gravitational B is the
Sasaki-Nakamura excitation factor, the standard Kerr gravitational
convention, obtained from the SN/Teukolsky amplitude relations
A_inc(SN) = -4 omega^2 A_in, A_ref(SN) = -(c0/(4 omega^2)) A_out:

B_grav = B_T * c0 / (16 omega^4),
c0 = lambda (lambda + 2) - 12 i omega - 12 a omega (a omega - m)

At a = 0 this reduces to the Regge-Wheeler B of the prior package
(validation below). B_T is tabulated as well so either convention can
be recovered. Phase of every B follows the tortoise convention above;
shifting x by a constant delta multiplies B by exp(-2 i omega delta).

## Method

First-derivative term removed exactly with Y = sqrt(r^2 + a^2)
Delta^(s/2) R, giving Y'' + Q(r) Y = 0 in x (primes are d/dx).
Amplitudes are extracted from Wronskians,
A_in = W[Y_horizon, Y_out]/(2 i omega),
A_out = -W[Y_horizon, Y_in]/(2 i omega), where Y_in/Y_out are the
basis solutions normalized to r^(s) exp(-i omega x) and
r^(-s) exp(+i omega x) at infinity (same A_in/A_out as R above).
The code integrates the Riccati equation u' = -Q - u^2 for
u = Y'/Y together with log Y, which keeps the s = -2 extraction
conditioned where direct A_in shooting is not.

Boundary data come from formal power series solved from the radial
equation itself: a 12-term series in (r - r_+) at the horizon
(started at r - r_+ = 0.02, so no near-extremal tortoise stretching
enters) and a 14-term series in 1/r at infinity (started at x = 45).
RK4 step h = 0.005 in x, matched at x = 0. Angular A_lm from the
full-basis spin-weighted spheroidal solver of the WB-5 fix (no parity
restriction), recomputed at every shifted frequency.
dA_in/domega by Richardson-extrapolated central differences,
d_omega = 1e-3 and 5e-4.

## Results

Scalar s = 0, l = m = 1, fundamental:

| a/M | omega M | B | |B| |
|---|---|---|---|
| 0.00 | 0.2929361333 - 0.0976599889i | -0.150670 + 0.022814i | 0.152387 |
| 0.30 | 0.3201264576 - 0.0966913169i | -0.151822 - 0.002976i | 0.151852 |
| 0.60 | 0.3602846874 - 0.0922424822i | -0.138212 - 0.048256i | 0.146394 |
| 0.90 | 0.4372338080 - 0.0718481321i | -0.036237 - 0.103802i | 0.109945 |
| 0.99 | 0.4934232838 - 0.0367119850i | +0.029255 - 0.027549i | 0.040184 |

Gravitational s = -2, l = m = 2, fundamental, Sasaki-Nakamura B
(raw Teukolsky B_T in the last column):

| a/M | omega M | B (SN) | |B| | B_T |
|---|---|---|---|---|
| 0.00 | 0.3736716844 - 0.0889623157i | +0.126902 + 0.020315i | 0.128518 | +0.001599 - 0.001055i |
| 0.30 | 0.4195266818 - 0.0877292719i | +0.105901 + 0.055368i | 0.119502 | +0.003451 - 0.000409i |
| 0.60 | 0.4940447818 - 0.0837652022i | +0.049685 + 0.096747i | 0.108759 | +0.005588 + 0.005427i |
| 0.90 | 0.6716142721 - 0.0648692359i | -0.098707 - 0.021696i | 0.101063 | -0.023741 - 0.013838i |
| 0.99 | 0.8708926587 - 0.0293904242i | -0.048050 + 0.032944i | 0.058259 | -0.035302 - 0.001786i |

Reading: |B| falls monotonically with spin for both modes — the
fundamental modes become intrinsically harder to excite toward
extremality, by a factor 3.8 (scalar) and 2.2 (gravitational)
between a/M = 0 and 0.99 — while the phase of B rotates steadily
with spin. B is the intrinsic, source-independent part of a mode's
ringdown amplitude; any source overlap multiplies it. No source
model is included.

## Validation

- a/M = 0 scalar: B = -0.150670 + 0.022814i here against
  -0.15067047 + 0.02281444i in the Schwarzschild excitation package,
  difference 9e-7. Independent radial equation and extraction.
- a/M = 0 gravitational: SN B = +0.126902 + 0.020315i here against
  Regge-Wheeler +0.12690236 + 0.02031510i there, difference 7e-7.
  This is the check that fixes the gravitational convention above.
- |A_in| at the tabulated QNM frequencies: at most 8.2e-7 (scalar)
  and 2.1e-5 (gravitational, against |A_out| about 0.26 there).
- Convergence, largest change in any of the ten B values:
  step h = 0.005 to 0.0025: 6e-6; extraction x_out = 45 to 40:
  4e-6, to 50: 1.3e-5; match point x = 0 to 5: 5e-7; horizon start
  r - r_+ = 0.02 to 0.01 or 0.04: below 1e-11 (series start, no
  tortoise-stretching error at a/M = 0.99).
- Angular constants at a/M = 0.99: scalar A_11 =
  1.95228669 + 0.00717940i (WB-4 Leaver table), gravitational
  A_22 = 1.11964493 + 0.11795392i (WB-5 fix), both reproduced.

## Honest limits

- Fundamental modes only: scalar l = m = 1 and gravitational
  l = m = 2. No overtones, no electromagnetic s = +/-1, no other
  l/m, a/M > 0.99 not computed.
- Accuracy about 1e-5 in B (convergence spread above); values are
  quoted to six decimals with the last digit indicative.
  Frequencies are taken as tabulated to ten decimals from WB-4/WB-5,
  not re-solved here.
- Gravitational B is convention-dependent by the factor
  c0/(16 omega^4) stated above; B_T is given for conversion.
  Scalar B needs no such factor.
- Moves no Event Horizon formula or design. Solver tooling only.
  Negative-energy source remains open; manufacturing closed.

Tests 26/26 PASS (test_kerr_excitation.py).
