# Event Horizon — Overtone Excitation Factors B_n, n = 0, 1, 2

Brian Durgin design record. Code written under Brian's orders, open source
under his name. Paper/simulation only. Negative-energy source open.
Manufacturing closed. Nothing posted.

Date: 2026-12-19. Units G = c = M = 1. Builds on
EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19 (fundamental excitation
factors, same B normalization) and EVENT_HORIZON_OVERTONES_2026-12-19
(overtone frequencies). Master file not edited here (parallel workers);
see MASTER_NOTE_OVERTONE_EXCITATION_2026-12-19.md. The Kerr fundamental
excitation package is separate and was not touched; Kerr here is
scalar l = m = 1 overtones n = 1, 2 only.

## Definition and why a new method was needed

Same definition as the fundamental package (Berti-Leaver): with the
horizon-normalized solution psi ~ exp(-i omega x) at the horizon and
psi ~ A_in exp(-i omega x) + A_out exp(+i omega x) at infinity, at a
QNM omega_n where A_in = 0,

B_n = [ A_out / (2 omega_n) ] / (dA_in/domega)

Phase convention: Schwarzschild tortoise x = r + 2 ln(r/2 - 1); Kerr
tortoise x = r + coef_plus ln((r - r_plus)/2)
- coef_minus ln((r - r_minus)/2), coef_plus = 2 r_plus/(r_plus - r_minus),
coef_minus = 2 r_minus/(r_plus - r_minus), matching the prior packages.

Direct extraction of A_in and its derivative, which worked for the
fundamental modes, fails for overtones: the ingoing component at
infinity is exponentially subdominant against the outgoing one
(growth/decay split exp(2 gamma L), gamma = |Im omega| up to 0.54),
so truncation and series errors swamp A_in. In double precision the
direct method gave A_in ~ 1e32 instead of 0 for scalar l = 1, n = 2,
and B values that moved with every numerical parameter. That route
was abandoned, not reported.

## Method: complex-scaled contour norm integral

For a radial equation R'' + P R' + Q R = 0 (primes in tortoise x),
with mu = exp(integral P dx), differentiating in omega and forming
the Wronskian identity gives, at a QNM,

integral over contour of mu (dQ/domega) R^2 dx = 2 i omega A_out A_in'

where the contour is the real x axis on [-5, 5] continued into
complex tails x = +/-5 + exp(i theta) t, theta chosen above the
decay angles of both horizon wave number k = omega - m Omega_H and
omega itself, so R decays at both contour ends. Hence

B_n = i A_out^2 / integral_contour mu (dQ/domega) R^2 dx

which is invariant under rescaling R. Schwarzschild: P = 0, mu = 1,
Q = omega^2 - V_l, dQ/domega = 2 omega, so the integral is
2 omega times the regularized QNM norm. Kerr scalar (Teukolsky s = 0):
mu = r^2 + a^2, mu dQ/domega = 2K - Delta (dlambda/domega)/(r^2 + a^2),
K = (r^2 + a^2) omega - a m, lambda = A_lm + a^2 omega^2 - 2 a m omega,
with A_lm from the same full-basis spheroidal solver as the overtones
package and dlambda/domega including dA_lm/d(omega) by finite
difference in c = a omega.

Numerics: R integrated by RK4 from the horizon tail end (pure
exp(-i k x) there) along the contour; r(s) along the contour from
dr/ds = exp(i theta) Delta/(r^2 + a^2) integrated outward from
x = 0, so no log-branch ambiguity. Tail lengths set by decay rate
(rate x tail = 11 each side, asymmetric for Kerr). Richardson
extrapolation in step h = 0.004. A_out extracted by continuing the
real-axis solution from x = 5 to x = 32 and dividing out
exp(i omega x) times a 14-term asymptotic 1/r series (Schwarzschild
recurrence from the fundamental package; Kerr series coefficients by
formal power-series solution of the Teukolsky equation, second
coefficient b_2 = (-2 a m omega - lambda)/(2 i omega) checked
analytically in the tests).

Frequencies: Schwarzschild scalar l = 1 and grav l = 2 n = 0, 1, 2 and
Kerr scalar l = m = 1 n = 1, 2 at a/M = 0, 0.6, 0.9 from the overtones
package tables; scalar l = 2 n = 0 from the fundamental package,
n = 1, 2 refined with the same Leaver inverted-fraction solver
(0.4638505790 - 0.2956039370i, 0.4305440544 - 0.5085584022i).

## Results — Schwarzschild B_n

| mode | n | omega M | B_n | |B_n| |
|---|---|---|---|---|
| scalar l=1 | 0 | 0.2929361333 - 0.0976599889i | -0.15067047 + 0.02281448i | 0.15238796 |
| scalar l=1 | 1 | 0.2644486506 - 0.3062573916i | +0.02896600 + 0.18882132i | 0.19103015 |
| scalar l=1 | 2 | 0.2295393349 - 0.5401334250i | +0.09351452 - 0.08773398i | 0.12822721 |
| scalar l=2 | 0 | 0.4836438722 - 0.0967587760i | +0.11935472 + 0.01342848i | 0.12010776 |
| scalar l=2 | 1 | 0.4638505790 - 0.2956039370i | +0.03552015 - 0.26427171i | 0.26664811 |
| scalar l=2 | 2 | 0.4305440544 - 0.5085584022i | -0.28608203 + 0.04591831i | 0.28974371 |
| grav l=2 | 0 | 0.3736716844 - 0.0889623157i | +0.12690238 + 0.02031510i | 0.12851816 |
| grav l=2 | 1 | 0.3467109969 - 0.2739148753i | +0.04768222 - 0.22375417i | 0.22877832 |
| grav l=2 | 2 | 0.3010534546 - 0.4782769832i | -0.19028776 + 0.01574521i | 0.19093806 |

## Results — Kerr scalar l = m = 1, B_n for n = 1, 2

| a/M | n | omega M | B_n | |B_n| |
|---|---|---|---|---|
| 0.0 | 1 | 0.2644486506 - 0.3062573916i | +0.02896590 + 0.18882127i | 0.19103009 |
| 0.0 | 2 | 0.2295393349 - 0.5401334250i | +0.09351444 - 0.08773495i | 0.12822782 |
| 0.6 | 1 | 0.3425971072 - 0.2829813128i | -0.10941140 + 0.26917574i | 0.29056227 |
| 0.6 | 2 | 0.3168452955 - 0.4867114659i | +0.29959512 + 0.01522204i | 0.29998158 |
| 0.9 | 1 | 0.4270069244 - 0.2149606894i | -0.29896111 + 0.03434370i | 0.30092729 |
| 0.9 | 2 | 0.4114358417 - 0.3569690314i | -0.03492190 + 0.43284719i | 0.43425364 |

## Reading the |B_n| trend

- Every Schwarzschild family excites more strongly at n = 1 than at
  n = 0: |B| grows by factors 1.25 (scalar l = 1), 2.22 (scalar
  l = 2), 1.78 (grav l = 2).
- n = 2 is not a simple continuation: scalar l = 2 keeps growing
  (0.120 -> 0.267 -> 0.290), while scalar l = 1 (0.152 -> 0.191 ->
  0.128) and grav l = 2 (0.129 -> 0.229 -> 0.191) turn back down,
  staying the same order as the fundamental. At these low overtones
  there is no monotonic explosion of |B_n|; the phase of B_n rotates
  strongly with n, which matters as much as the magnitude for any
  ringdown sum. (The known large-n growth of excitation factors is
  an n >> 2 statement and is not tested here.)
- Kerr scalar l = m = 1: |B_n| grows with spin at both overtones
  (n = 1: 0.191 -> 0.291 -> 0.301; n = 2: 0.128 -> 0.300 -> 0.434
  for a/M = 0, 0.6, 0.9). At a/M = 0.9 the second overtone is the
  most strongly excited mode in this whole table, |B| = 0.434,
  even though it damps about five times faster than the fundamental
  would at that spin. Excitation strength and lifetime pull in
  opposite directions: B_n alone never says an overtone dominates a
  ringdown; the source overlap and exp(-gamma t) decide that.

## Validation

- n = 0 rows reproduce the fundamental package direct-extraction
  values to <= 5e-8 (scalar l = 1: -0.15067047 + 0.02281448i vs
  -0.15067047 + 0.02281444i; scalar l = 2 and grav l = 2 likewise),
  with a completely different method. This anchors the normalization
  and phase convention.
- Kerr a/M = 0 rows reproduce the Schwarzschild scalar l = 1 B_1, B_2
  to <= 1e-6 through the Teukolsky radial equation (different radial
  function normalization, R vs psi = r R; B is scale invariant and
  the agreement confirms it).
- Convergence, worst cases checked: halving h changes B by <= 6e-6;
  contour half-width 5 -> 6 or 4 by <= 1.8e-5 (scalar l = 2, n = 2,
  the worst); tail length x 0.85 / 1.15 by <= 2e-7; theta - 5
  degrees by <= 7e-7. Quoted digits beyond about 1e-5 are not
  claimed; values are given to 8 decimals as computed, with
  numerical uncertainty about 2e-5 worst case, typically a few e-6.
- Contour-end amplitude |R| <= 4e-4 for every mode (decaying tail,
  as required at a QNM frequency; a wrong frequency would leave a
  growing tail).
- Tests 15/15 PASS (test_overtone_excitation.py).

## Honest limits

- Overtones n = 1, 2 only; no n >= 3, no retrograde modes, Kerr
  gravitational overtones not computed, Kerr fundamental not computed
  here (separate package). Kerr a/M = 0.99 not attempted: the
  horizon decay angle approaches 90 degrees there and this contour
  setup would need rework; a/M = 0.9 is the honest edge of what was
  validated.
- Double precision throughout; uncertainty as stated above, set by
  contour-parameter variation, not by rounding.
- Frequencies are inputs from the prior packages (scalar l = 2
  overtones refined with the same Leaver solver); B_n sensitivity to
  the 1e-10 frequency rounding is negligible at the stated accuracy.
- Standard Teukolsky / Regge-Wheeler physics; solver tooling only.
  Moves no Event Horizon formula or design, WB-001 untouched, closes
  no negative-energy source, forks stay sensors only.
