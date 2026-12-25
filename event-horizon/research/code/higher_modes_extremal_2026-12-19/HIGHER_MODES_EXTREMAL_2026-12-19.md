# Event Horizon — Higher Modes l = m = 3, 4 and Near-Extremal QNMs

Brian Durgin design record. Code written under Brian's orders, open source
under his name. Paper/simulation only. Negative-energy source open.
Manufacturing closed. Forks sensors only. Nothing posted, nothing flashed,
nothing manufactured. WB-001 is Brian's and untouched here; this is standard
Teukolsky/Leaver physics, solver tooling only, and moves no Event Horizon
formula or design.

Date: 2026-12-19. Units G = c = M = 1; frequencies are omega M, time
dependence exp(-i omega t), so damping is Im omega < 0. Master file not
edited here (parent batches); see
MASTER_NOTE_HIGHER_MODES_EXTREMAL_2026-12-19.md.

## What is new in this layer

Fundamental modes n = 0 at l = m = 3 and l = m = 4 for scalar s = 0,
electromagnetic s = -1, and gravitational s = -2, at a/M = 0, 0.3, 0.6,
0.9, 0.99 (30 modes). Plus a near-extremal extension to a/M = 0.995 and
0.999 for the two established families, scalar l = m = 1 and gravitational
l = m = 2. This extends the 2026-12-19 packages: scalar l = m = 1
(EVENT_HORIZON_LEAVER_QNM), gravitational s = +/-2 l = m = 2
(EVENT_HORIZON_WB5_HIGH_SPIN_FIX), electromagnetic s = +/-1 l = m = 1
(EVENT_HORIZON_TEUKOLSKY_EM), and overtones n = 1, 2
(EVENT_HORIZON_OVERTONES).

## Method

Same solver as those packages, reused: full-basis spin-weighted spheroidal
angular eigenvalue A_lm (cos theta couples l to l +/- 1, so cos^2 theta is
formed before any truncation; no same-parity cut), coupled to Leaver's
three-term radial recurrence
alpha_n a_{n+1} + beta_n a_n + gamma_n a_{n-1} = 0 and its continued
fraction beta_0 - alpha_0 gamma_1 / (beta_1 - ...) = 0 at depth 3000.
Root by secant iteration with A_lm recomputed at each step. Spin
continuation from the Schwarzschild seed in steps of at most 0.01 in a/M
up to 0.99, and at most 0.0005 beyond 0.99, with step halving if
|Delta omega| > 0.03. The fine near-extremal step is load-bearing: with
0.005 steps past 0.99 the scalar l = m = 1 continuation jumped branches
and gave 0.498726 - 0.035816i at a/M = 0.999, a different root of the same
fraction; steps of 0.002, 0.001, and the 0.0005 used here all agree on
0.5033441956 - 0.0175188955i, with damping falling monotonically from
0.99. That coarse-step value is rejected and is not in the tables.

## Results — fundamentals n = 0, omega M

### Scalar s = 0

| a/M | l = m = 3 | l = m = 4 |
|---|---|---|
| 0.00 | 0.6753662325 - 0.0964996277i | 0.8674156417 - 0.0963916923i |
| 0.30 | 0.7550465881 - 0.0955943017i | 0.9735387218 - 0.0954926140i |
| 0.60 | 0.8763166904 - 0.0909571326i | 1.1359446582 - 0.0908369537i |
| 0.90 | 1.1301083293 - 0.0686270935i | 1.4799810485 - 0.0683763929i |
| 0.99 | 1.3686344933 - 0.0302444534i | 1.8110574209 - 0.0300345642i |

### Electromagnetic s = -1

| a/M | l = m = 3 | l = m = 4 |
|---|---|---|
| 0.00 | 0.6568986705 - 0.0956162179i | 0.8530951930 - 0.0958599348i |
| 0.30 | 0.7345624887 - 0.0945155072i | 0.9575828322 - 0.0948393093i |
| 0.60 | 0.8535079661 - 0.0896855284i | 1.1180513819 - 0.0900586745i |
| 0.90 | 1.1071145825 - 0.0674957421i | 1.4617032699 - 0.0676794381i |
| 0.99 | 1.3554898426 - 0.0298602615i | 1.8005860500 - 0.0298219906i |

### Gravitational s = -2

| a/M | l = m = 3 | l = m = 4 |
|---|---|---|
| 0.00 | 0.5994432884 - 0.0927030479i | 0.8091783775 - 0.0941639610i |
| 0.30 | 0.6720860938 - 0.0912665948i | 0.9092416540 - 0.0928649575i |
| 0.60 | 0.7862226687 - 0.0863848547i | 1.0649813797 - 0.0879094193i |
| 0.90 | 1.0446370928 - 0.0654629044i | 1.4104161198 - 0.0661559808i |
| 0.99 | 1.3230831156 - 0.0294026680i | 1.7731362936 - 0.0294746608i |

## Results — near-extremal extension, omega M

| a/M | scalar s = 0, l = m = 1 | grav s = -2, l = m = 2 | m Omega_H (m = 1 / m = 2) |
|---|---|---|---|
| 0.990 | 0.4934232838 - 0.0367119850i | 0.8708926587 - 0.0293904242i | 0.4338043637 / 0.8676087275 |
| 0.995 | 0.4991046548 - 0.0292706086i | 0.9056636997 - 0.0219106988i | 0.4523241599 / 0.9046483198 |
| 0.999 | 0.5033441956 - 0.0175188955i | 0.9558544196 - 0.0105305890i | 0.4781230341 / 0.9562460683 |

Reading: at fixed spin, higher l rings at higher pitch with similar
damping; at fixed l, spin raises the pitch and lowers the damping. At
a/M = 0.99 all six higher modes damp at nearly the same rate
(|Im omega| between 0.02940 and 0.03024) while their real parts sit above
m Omega_H (1.3014 for m = 3, 1.7352 for m = 4) — the near-extremal
zero-damping crowding already seen in the overtone package. In the
near-extremal extension the gravitational l = m = 2 real part crosses
from above m Omega_H at a/M = 0.995 (0.905664 vs 0.904648) to 0.000392
below it at 0.999 (0.955854 vs 0.956246), and its damping falls by a
factor 2.8 from 0.99 to 0.999; the scalar l = m = 1 mode stays above
Omega_H and its damping falls by a factor 2.1 over the same range.

## Validation

- Schwarzschild (a = 0) vs reference values, all six higher modes within
  4e-11. Reference values used (M omega, fundamental n = 0), from the
  Schwarzschild QNM table at
  https://numberdb.org/Quasinormal_modes_of_the_Schwarzschild_black_hole
  (which tabulates the standard Berti–Cardoso–Will values; note Berti's
  own tables quote 2M omega with the opposite sign convention for the
  imaginary part): scalar l = 3: 0.6753662325 - 0.09649962773i,
  l = 4: 0.8674156417 - 0.09639169235i; electromagnetic l = 3:
  0.6568986705 - 0.09561621793i, l = 4: 0.8530951930 - 0.09585993483i;
  gravitational l = 3: 0.5994432884 - 0.09270304794i, l = 4:
  0.8091783775 - 0.09416396099i.
- Continued-fraction residuals at every root in both tables below 1e-12
  (largest 9.6e-14).
- Depth convergence: Leaver depth 1000 vs 6000 agree below 1e-12 for
  scalar and gravitational l = m = 4 at a/M = 0.99 and for both
  near-extremal families at a/M = 0.999 (scalar difference 4.1e-14).
  Depth 300 at a/M = 0.999 is visibly short (scalar off by 6.4e-9), which
  is why the record depth is 3000.
- Angular basis 20 vs 60 agree below 1e-12 (gravitational l = m = 4,
  a/M = 0.99).
- Isospectrality: s = +1 electromagnetic l = m = 3 at a/M = 0.9 gives the
  same omega as s = -1 below 1e-12, with A(-1) - A(+1) = 2; s = +2
  gravitational l = m = 4 at a/M = 0.9 likewise, with A(-2) - A(+2) = 4.
  So the s = -1 table is also the s = +1 table.
- Near-extremal rows reproduce the prior packages at a/M = 0.99 below
  1e-9 (scalar 0.4934232838 - 0.0367119850i, grav
  0.8708926587 - 0.0293904242i), and the 0.995/0.999 roots are stable
  under continuation steps 0.002, 0.001, and 0.0005 (the 0.005-step
  branch jump is documented under Method and rejected).
- Tests 21/21 PASS (test_qnm_higher_modes.py, run 2026-12-19).

## Honest limits

- Fundamentals n = 0 only in the higher-mode tables; no l = m >= 5, no
  l != m, no retrograde m < 0, no overtones at l = 3, 4. Near-extremal
  extension covers only scalar l = m = 1 and grav l = m = 2, and stops at
  a/M = 0.999; a/M > 0.999 and the exactly extremal limit are not computed
  (the recurrence divides by sqrt(1 - a^2), and branch structure there
  needs more than double-precision continuation).
- Double precision, one solver: digits beyond the Schwarzschild reference
  check rest on the residual, depth, basis, isospectrality, and
  step-size checks above, not on an independent second solver or
  higher-precision arithmetic.
- Vacuum Kerr test fields / linear perturbations only — no plasma, no
  back-reaction, no coupling to the Event Horizon engine, rings, or
  crystals. Standard Teukolsky/Leaver physics; closes no negative-energy
  source, forks stay sensors only, manufacturing closed.

## Files

- qnm_higher_modes.py — solver (clean code: no comments, docstrings,
  prints, hashtags, or dollar signs)
- test_qnm_higher_modes.py — 21 tests, all PASS
- make_cheat_sheet.py, CHEAT_SHEET_HIGHER_MODES_EXTREMAL_2026-12-19.png
  (eye-checked)
- MASTER_NOTE_HIGHER_MODES_EXTREMAL_2026-12-19.md — note for the master
  file (master not edited here)
