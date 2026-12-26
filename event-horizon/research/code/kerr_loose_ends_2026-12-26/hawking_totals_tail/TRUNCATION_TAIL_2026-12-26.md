# Kerr Hawking Totals — the Near-Extremal Truncation Tail, Measured

Brian Durgin · 2026-12-26 · **Paper / simulation only.** Nothing posted, no video.
Negative-energy source remains **open (HOLD_SOURCE_OPEN)**; manufacturing remains **closed**.
Standard physics tooling; moves no Event Horizon formula or design, and is
**not** a negative-energy source — Hawking emission carries energy away
from the hole, it does not supply the negative-energy density the bubble
needs. The gap is unchanged.

## What this closes
The 2026-12-19 totals grid (`EVENT_HORIZON_KERR_HAWKING_TOTALS_2026-12-19`,
tests 7/7, GitHub commit ba1da1a3) summed modes l ≤ 4 on a 55-point ω grid
(0.02–1.60) and stated in its honest limits: the next-l tail was measured
at a/M = 0.9 (≤ 0.22%) and at a=0, but **"the a/M=0.99 tail was not
separately measured and is assumed of the same order, not proven."**
This package measures it — both truncations, the l cut and the ω grid —
at a/M = 0.99, with a/M = 0.9 re-measured as the control.

## Method
The record's own machinery (`kerr_hawking_totals.py`, unmodified).
Published totals are first recomputed on the published grid and match
the record's RESULTS file exactly (relative error 0.0 — same code, same
grid). The measurement then changes one thing at a time:
- **ω grid**: published (55 pts, 0.02–1.60) → record fine grid (102 pts,
  0.015–1.80) → extended grid (119 pts, 0.01–2.60) → dense grid
  (500 pts, 0.005–2.60, spacing 0.004 below ω=1.6). The three refined
  grids agree with each other to ≲ 1 percentage point on every shift
  quoted below, so the dense-grid numbers are the converged ones.
- **l tail**: l=5 and l=6 subtotals (all m) computed on the dense grid;
  the l≥7 remainder is estimated from the measured l6/l5 ratio and
  stated as a bound, not added.
- A per-mode breakdown (dense vs published grid, every (l, m)) is in
  `RESULTS_2026-12-26.json`.

## Results — a/M = 0.99 (the assumed row)
Published grid totals, measured corrections, corrected totals (1/M²):

| family | published | ω-grid shift | l=5 | l=6 | corrected total | total correction |
|---|---|---|---|---|---|---|
| scalar | 1.8609e-4 | +10.0% | 1.459e-5 | 4.333e-6 | **2.236e-4** | **+20.2%** |
| EM | 9.7192e-4 | +5.6% | 3.301e-5 | 9.068e-6 | **1.068e-3** | **+9.9%** |
| grav | 1.6620e-2 | +4.7% | 3.066e-4 | 6.845e-5 | **1.778e-2** | **+7.0%** |

The l≥5 tail is 8.5% (scalar), 3.9% (EM), 2.1% (grav) of the corrected
totals — not the ~0.2% assumed. The estimated l≥7 remainder is
≤ 0.8% of each corrected total (scalar 1.8e-6, EM 3.4e-6, grav 2.0e-5).

**Where the ω error lives:** almost entirely in the **l=m=4 modes**.
Their superradiant band edge sits at 4Ω_H = 1.735 — above the published
grid's upper limit ω = 1.60 — and their emission peaks at that edge, so
the published grid cuts the peak off: on the dense grid the l=m=4 mode
powers are +182% (scalar), +196% (EM), +199% (grav) against the
published-grid values. Every other mode in the grid shifts by ≤ 1.1%
(dominant grav l=m=2: +1.1%; its published-grid power is 1.07% below a
4000-point reference integration, 1.2931e-2 against 1.2793e-2).

## Results — a/M = 0.9 (control row)
| family | published | ω-grid shift | l≥5 tail share | corrected total | total correction |
|---|---|---|---|---|---|
| scalar | 1.0270e-4 | +0.02% | 1.14% | 1.0390e-4 | +1.17% |
| EM | 3.7393e-4 | +0.00% | 0.55% | 3.7600e-4 | +0.55% |
| grav | 2.0421e-3 | −0.00% | 0.51% | 2.0525e-3 | +0.51% |

At 0.9 the ω grid was already adequate (shifts ≤ 0.08% on any refined
grid). The l tail is bigger than the record's own published-grid
measurement (l=5 alone: 0.21% / 0.11% / 0.12%) because the l=5 spectra
are themselves under-resolved on the 55-point grid — measured on the
dense grid, l=5 alone is 0.90% / 0.44% / 0.43%. Total error at 0.9
stays ≲ 1.2%.

## Verdict on the published grid
- **a/M ≤ 0.9 rows: stand**, to about 1% — inside the record's stated
  truncation order in total, though the tail component alone is
  3–5× the record's estimate.
- **a/M = 0.99 row: does not stand at its quoted precision.** The
  measured corrections (+20% scalar, +10% EM, +7% grav) are one to two
  orders of magnitude larger than the assumed ~0.2%. The published
  values are best read as lower bounds: every correction measured here
  is positive. The record's own hedge for this row — "order-of-magnitude
  robust, digits as computed" — is exactly the status that survives:
  the orders of magnitude and the family ordering/growth story are
  unchanged (growth a=0 → 0.99 with corrected values: scalar ×3.0,
  EM ×63, grav ×9,280, against the published ×2.5, ×58, ×8,670); the
  five-digit values are not.
- Corrected a/M = 0.99 totals (dense ω grid, l ≤ 6, l≥7 ≤ 0.8%
  additional): **scalar 2.24e-4, EM 1.07e-3, grav 1.78e-2 per 1/M².**

## Honest limits
- Corrected totals carry the l≥7 bound above (≤ 0.8%) and the
  machinery's own greybody accuracy (~2e-3 cross-form spread at
  a/M = 0.99, see the companion greybody package); they are not
  five-digit numbers either — three significant figures is the honest
  quoting.
- The measurement changes grids and mode cuts only; the underlying
  greybody solver, flux factors and occupation factors are the record's,
  untouched. One reflection-form cross-check inside that machinery
  divides by a vanishing amplitude at isolated high-ω points
  (RuntimeWarning in the run log); the flux-form Γ used throughout is
  unaffected.
- Vacuum Kerr test fields only; no plasma, no back-reaction.

## Files
- `tail_measurement.py` — measurement code (actual commands, no placeholders)
- `compute_results.py` — builds `RESULTS_2026-12-26.json` (full per-mode
  breakdown, dense vs published grid)
- `test_tail_measurement.py` — **tests 5/5 PASS**, this build only
  (controls:
  published totals reproduced exactly; the record's a=0.9 next-l
  fractions reproduced on the published grid; l-tail convergence;
  dominant-mode dense-grid convergence)
- Master file not edited; no GitHub push, no Drive upload.
