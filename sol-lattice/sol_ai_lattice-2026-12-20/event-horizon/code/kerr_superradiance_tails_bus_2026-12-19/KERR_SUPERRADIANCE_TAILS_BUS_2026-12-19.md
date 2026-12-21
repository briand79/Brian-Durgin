# Kerr superradiance EM/grav, Kerr tails, bus fault/dump — 2026-12-19

Paper/simulation only. No flash, manufacture, quote, order, deployment,
post or video. Standard physics beside WB-001/WB-4/WB-5/WB-6; nothing
rewritten, no design change, master file not edited by this run.

## 1. Kerr superradiance — electromagnetic s=±1 and gravitational s=±2

WB-6 covered scalar l=m=1 only (Z = +0.002975 at a/M=0.99). This package
computes the amplification factor Z = |R|^2 − 1 for the Teukolsky modes
EM l=m=1 and gravitational l=m=2, using the same radial solver and flux
factors as the Kerr greybody package (computed with the s=−1 / s=−2
radial functions; Z is the same for the +s partner by the
Teukolsky–Starobinsky identities, and the EM package already verified
|s=+1 − s=−1| < 1e-9 on the QNM side). Z is reported two independent
ways — direct reflection factor and horizon flux factor — and the two
agree at every peak to within 0.03 (worst case: the a/M=0.99 grav peak).

Peak amplification per spin (band edge = m·Omega_H):

| mode | a/M | band edge | omega at peak | Z peak (reflection) | Z peak (flux) |
|---|---|---|---|---|---|
| EM l=m=1 | 0.50 | 0.133975 | 0.1061 | +0.0404 per cent | +0.0404 per cent |
| EM l=m=1 | 0.90 | 0.313395 | 0.2725 | +1.4451 per cent | +1.4451 per cent |
| EM l=m=1 | 0.99 | 0.433804 | 0.4000 | +4.0685 per cent | +4.0652 per cent |
| grav l=m=2 | 0.50 | 0.267949 | 0.2375 | +0.0121 per cent | +0.0119 per cent |
| grav l=m=2 | 0.90 | 0.626789 | 0.5825 | +6.5093 per cent | +6.4196 per cent |
| grav l=m=2 | 0.99 | 0.867609 | 0.8375 | +57.2799 per cent | +54.4850 per cent |

Checks, all in the test suite:
- Sign rule exact on the full scan (96 rows in RESULTS): Z > 0 only
  inside 0 < omega < m·Omega_H, Z < 0 (absorption) everywhere outside,
  for every spinning row.
- Schwarzschild limit: at a/M=0, Z = −Gamma with Gamma in [0, 1] for
  both modes (e.g. EM Gamma = 0.8259 at omega=0.3, grav Gamma = 0.9845
  at omega=0.5), matching the greybody solver's own Gamma to < 2e-3.
- Peak Z grows monotonically with spin for both modes.
- Step-size convergence at the grav a/M=0.99, omega=0.8 point:
  halving the integration step moves Z by < 0.03.
- Spins stop at a/M=0.99, the same limit as WB-5; nothing claimed
  above 0.99.

Amplified reflection draws rotational energy and spins the hole down.
It is not a negative-energy source and does not close the Event
Horizon source gap.

## 2. Kerr late-time tails — scalar l=m=1

WB-6 Price tails were Schwarzschild only. This package extends the
time-domain extraction to Kerr with the Kerr ringdown evolution
operator (Kerr tortoise coordinate, frame-drag term, spheroidal
eigenvalue frozen at l(l+1) — the same stated approximation as the
Kerr ringdown package), velocity-pulse initial data, observer at
r* = 10M, envelope of |psi| in 20M bins, dx = 0.05.

Measured window slopes of the envelope (log-log):

| a/M | slope 120–250M | slope 200–400M | late local slopes | verdict |
|---|---|---|---|---|
| 0.00 | −8.49 | −5.29 | −5.27 to −5.56 stable | Price −5 recovered |
| 0.50 | −7.97 | −4.92 | −4.34 to −4.82 | tail reached, shallower than Schwarzschild |
| 0.90 | −7.97 | −0.36 | → 0 after 260M | floor-limited, no exponent claimed |
| 0.99 | −6.74 | −4.70 | −9.0 at 180–300M, then floor | ringdown/tail mix, no clean exponent claimed |

Honest limits, stated plainly:
- The Kerr tail oscillates (frame-drag phase), so exponents are
  envelope slopes, not point fits.
- At a/M=0.90 the envelope reaches the resolution floor
  (about 2e-6 at dx=0.05, about 9.5e-6 at dx=0.1) before a clean tail
  window opens; the flat late slope is the floor, not physics, and no
  exponent is claimed for a/M=0.90.
- At a/M=0.99 the long-lived ringdown (tau about 27M) is still
  decaying through the 180–300M window; the −4.70 figure for
  200–400M is a ringdown/tail/floor mix and is not claimed as the
  Kerr tail exponent.
- What is claimed: Schwarzschild validation recovers Price −5
  (−5.29), and at a/M=0.50 the Kerr tail is measurably shallower
  (−4.92 in 200–400M, local slopes −4.3 to −4.8 late) — Kerr tails
  differ from the Schwarzschild power, as expected.
- This is an effective-potential time-domain model, not a full 2+1
  Teukolsky evolution; that is the named next step if Brian orders it.

## 3. 10 kV bus fault / arc / dump — paper simulation

Built only because items 1 and 2 finished cleanly. Uses the ruled
record only: 10 kV bus, 54.03375 GW ledger (20-crystal record), bus
current 5,403.375 kA, stored energy 246.24–311.86 MJ (the open
fault/arc/dump item from the bus package). No design change.

- Implied bus inductance from stored energy: 16.87–21.36 microH.
- Fault feed: a bolted fault is fed at the full bus power,
  54.03 MJ per ms, on top of the stored energy. The stored energy
  alone sustains a full-power fault for 4.56–5.77 ms.
- Release scenarios (stored energy only, peak power = E / t):
  1 ms → 246–312 GW; 5 ms → 49.2–62.4 GW; 10 ms → 24.6–31.2 GW;
  50 ms → 4.92–6.24 GW; 100 ms → 2.46–3.12 GW. Total fault energy
  including bus feed is tabulated in RESULTS (300.27–365.89 MJ at
  1 ms, rising to 5,649.61–5,715.23 MJ at 100 ms — the feed dominates
  past about 5 ms, which is why clearing time is the ruling that
  matters).
- Resistive dump at rated current: R = 1.851 milliohm,
  tau = L/R = 9.11–11.54 ms, peak dump power 54.03 GW decaying as
  exp(−2t/tau); energy remaining at t = tau is e^−2 = 13.5 per cent.

Rulings Brian must make (flagged, not decided here): (a) fault
clearing-time target in ms; (b) dump tau / resistor choice;
(c) arc containment approach. Manufacturing stays closed.

## Status

Tests 23/23 PASS for this package (build-specific, never merged).
Superradiance and tails are standard physics and rotational-energy
effects only — NOT a negative-energy source. The source gap is
unchanged: HOLD_SOURCE_OPEN. Fabrication next, not done.

## Files

- kerr_superradiance.py — Teukolsky Z solver, band edges, peak scans
- kerr_tails.py — Kerr time-domain tail evolution and envelope fits
- bus_fault_dump.py — bus fault/arc/dump paper model
- compute_results.py — regenerates RESULTS_2026-12-19.json
- RESULTS_2026-12-19.json — all numbers above, machine-readable
- test_kerr_superradiance_tails_bus.py — 23 tests
- CHEAT_SHEET_KERR_SUPERRADIANCE_TAILS_BUS_2026-12-19.png
- MASTER_NOTE_KERR_SUPERRADIANCE_TAILS_BUS_2026-12-19.md — fold-in
  proposal only; master file not edited this run
