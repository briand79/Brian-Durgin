# Event Horizon — Kerr QNM Overtones n = 1, 2

Brian Durgin design record. Code written under Brian's orders, open source
under his name. Paper/simulation only. Negative-energy source open.
Manufacturing closed. Forks sensors only. Nothing posted.

Date: 2026-12-19. Units G = c = M = 1. Two families, overtones n = 0, 1, 2:
scalar s = 0, l = m = 1 (extends EVENT_HORIZON_LEAVER_QNM_2026-12-19) and
gravitational s = -2, l = m = 2 (extends
EVENT_HORIZON_WB5_HIGH_SPIN_FIX_2026-12-19). Master file not edited here
(parallel workers); see MASTER_NOTE_OVERTONES_2026-12-19.md.

## Method

Same full-basis spin-weighted spheroidal angular solver and same Leaver
three-term radial recurrence alpha_n a_{n+1} + beta_n a_n + gamma_n a_{n-1} = 0
as the two packages above. New: the n-th overtone is the root of the
continued fraction inverted at level n (Leaver/Nollert inversion),

beta_n - T_n + D_n = 0,
T_n = alpha_n gamma_{n+1} / (beta_{n+1} - T_{n+1})   (upward tail, depth 3000)
D_1 = -alpha_0 gamma_1 / beta_0,
D_k = -alpha_{k-1} gamma_k / (beta_{k-1} + D_{k-1})   (downward part)

n = 0 reduces to the plain Leaver fraction. Root by secant iteration with
A_lm recomputed at each step; spin continuation from Schwarzschild in steps
of at most 0.01 in a/M, with step halving if |Delta omega| > 0.03. Coarse
0.05 steps were tried first and jumped overtone branches near a/M = 0.99
(scalar n = 1 came out on the n = 2 branch); the fine continuation is the
record. Overtone label n is by continuity from Schwarzschild.

## Results — scalar s = 0, l = m = 1, omega M

| a/M | n = 0 | n = 1 | n = 2 |
|---|---|---|---|
| 0.00 | 0.2929361333 - 0.0976599889i | 0.2644486506 - 0.3062573916i | 0.2295393349 - 0.5401334250i |
| 0.30 | 0.3201264576 - 0.0966913169i | 0.2962126665 - 0.3003246791i | 0.2647756900 - 0.5241941290i |
| 0.60 | 0.3602846874 - 0.0922424822i | 0.3425971072 - 0.2829813128i | 0.3168452955 - 0.4867114659i |
| 0.90 | 0.4372338080 - 0.0718481321i | 0.4270069244 - 0.2149606894i | 0.4114358417 - 0.3569690314i |
| 0.99 | 0.4934232838 - 0.0367119850i | 0.4836643554 - 0.0987985099i | 0.4763332844 - 0.2166991894i |

## Results — gravitational s = -2, l = m = 2, omega M

| a/M | n = 0 | n = 1 | n = 2 |
|---|---|---|---|
| 0.00 | 0.3736716844 - 0.0889623157i | 0.3467109969 - 0.2739148753i | 0.3010534546 - 0.4782769832i |
| 0.30 | 0.4195266818 - 0.0877292719i | 0.3983903260 - 0.2680485704i | 0.3619272335 - 0.4612596899i |
| 0.60 | 0.4940447818 - 0.0837652022i | 0.4798066652 - 0.2538468645i | 0.4541790892 - 0.4303152015i |
| 0.90 | 0.6716142721 - 0.0648692359i | 0.6676575508 - 0.1952520671i | 0.6598266820 - 0.3275183754i |
| 0.99 | 0.8708926587 - 0.0293904242i | 0.8706451641 - 0.0881753833i | 0.8701676747 - 0.1469655675i |

Reading: at fixed spin, higher overtone = lower real frequency, much
stronger damping (shorter ringdown life). At fixed overtone, spin raises
the real part and lowers the damping. Gravitational overtones at
a/M = 0.99 crowd toward m Omega_H = 0.868 (real parts 0.871, 0.871,
0.870) while their damping stays well separated — the near-extremal
zero-damping-mode crowding, seen here in simulation only.

## Validation

- Schwarzschild overtones vs published 6-digit tables, all six modes
  (both families, n = 0, 1, 2) within 2e-6, i.e. table rounding:
  scalar n = 1: 0.264449 - 0.306257i, n = 2: 0.229539 - 0.540133i;
  grav n = 1: 0.346711 - 0.273915i, n = 2: 0.301053 - 0.478277i.
- n = 0 columns reproduce the two prior packages to < 1e-9 at every spin
  checked (0, 0.9, 0.99).
- Inverted-fraction residuals at roots < 1e-12 (typically ~1e-15).
- Depth convergence at a/M = 0.99, n = 1 and 2, both families:
  depth 1000 vs 6000 agree < 1e-9.
- Isospectrality spot check: s = +2, l = m = 2, n = 1, a/M = 0.9 gives
  the same omega as s = -2 to < 1e-9, with A difference exactly 4.
- Tests 17/17 PASS (test_qnm_overtones.py).

## Honest limits

- Overtones n = 1, 2 only; no n >= 3, no retrograde (m < 0) modes,
  a/M > 0.99 not computed. Near-extremal branch structure is exactly
  where continuation can jump branches — the fine-step record above is
  checked by damping ordering and depth convergence, not by an
  independent second solver or higher-precision arithmetic.
- Double precision; digits beyond the published Schwarzschild tables rest
  on the convergence/isospectrality checks listed.
- Standard Teukolsky/Leaver physics; solver tooling only. Moves no Event
  Horizon formula or design, closes no negative-energy source, forks stay
  sensors only.
