# Kerr Hawking Emission — m-Resolved Totals Grid (Follow-On)

Brian Durgin · 2026-12-19 · **Paper / simulation only.** Nothing posted, no video.
Negative-energy source remains **open (HOLD_SOURCE_OPEN)**; manufacturing remains **closed**.
Standard physics tooling; moves no Event Horizon formula or design, and is
**not** a negative-energy source — Hawking emission carries energy away from
the hole, it does not supply the negative-energy density the bubble needs.

## What this closes
The base package (`EVENT_HORIZON_KERR_HAWKING_EM_GRAV_2026-12-19`) computed
Schwarzschild totals and the Kerr **dominant corotating mode only**, and named
the m-resolved Kerr totals grid as the follow-on. This package builds that
grid: for scalar s=0, EM s=−1 and gravitational s=−2, the greybody-weighted
Planck emission is summed over **every** (l, m) mode with −l ≤ m ≤ l,
l ≤ 4, on the spin grid a/M = 0, 0.3, 0.5, 0.7, 0.9, 0.99, giving true Kerr
totals per family in 1/M²:

P_family(a) = Σ_l Σ_m (1/2π) ∫ Γ_{lm}(ω) · ω / (exp((ω − mΩ_H)/T_H) − 1) dω,
T_H = √(1−a²) / (4π r₊),  Ω_H = a / (2 r₊).

## Method
- Scalar Kerr greybody: Teukolsky s=0 radial integration in the tortoise
  coordinate, vectorised over ω, spin-weighted spheroidal eigenvalue per
  (l, m, ω), asymptotic extraction with the **corrected** series coefficient
  b2 = (−2amω − λ)/(2q) (the b2 correction of record), Γ = 1 − |A_out/A_in|².
- EM / grav Kerr greybody: the validated Teukolsky amplitude machinery of
  `EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19` generalised from
  m = l to arbitrary m (series coefficients, segment integration and the
  Sasaki–Nakamura-style flux factors all carry m explicitly);
  Γ = flux_ratio / (1 + flux_ratio), identical to the base machinery at m = l.
- Superradiant modes: inside 0 < ω < mΩ_H, Γ < 0 and the occupation factor
  1/(exp((ω − mΩ_H)/T_H) − 1) is also negative, so the mode contributes
  positive emitted power — handled with the signed product throughout,
  never with absolute values.

## Validation (tests 7/7 PASS, this build only)
- Scalar at a=0 matches the Regge–Wheeler solver Γ to < 2×10⁻³ for l = 0–3.
- Scalar Kerr l=m=1 at a/M=0.9 reproduces the b2-corrected anchors of record
  (−3.87490e-5, −2.49573e-4, −1.34412e-3, −1.34137e-3, 0.932811) to < 2%.
- EM/grav at a=0: Γ is m-independent and matches the Regge–Wheeler solver to
  < 2×10⁻³ for every m in l = 1, 2 (EM) and l = 2, 3 (grav).
- **a=0 totals reproduce the Schwarzschild record totals**: scalar
  7.4040e-5 vs 7.4382e-5 (−0.46%), EM 1.6838e-5 vs 1.6819e-5 (+0.11%),
  grav 1.9165e-6 vs 1.9184e-6 (−0.10%). Ordering scalar > EM > grav holds.
- Superradiance signs: scalar Γ < 0 exactly inside ω < mΩ_H and > 0 outside;
  grav l=m=2 at a/M=0.99 has Γ_min < 0 while the counter-rotating m=−2 mode
  has Γ ≥ 0 everywhere.
- Dominant-mode cross-check against the base package at a/M=0.99: EM and
  grav l=m mode powers agree to < 5% (different ω grids).
- Convergence: adding the next l (l = 5) at a/M=0.9 would add 0.21% (scalar),
  0.11% (EM), 0.12% (grav) — at a=0 the next-l fraction is < 1e-6. Doubling
  the ω-grid density at a/M=0.9 moves every total by < 0.05%.

## Results — true Kerr totals per family, P in 1/M²
| a/M | scalar | EM | grav |
|---|---|---|---|
| 0.00 | 7.4040e-5 | 1.6838e-5 | 1.9165e-6 |
| 0.30 | 7.2050e-5 | 2.7660e-5 | 7.4698e-6 |
| 0.50 | 6.9731e-5 | 5.4038e-5 | 3.4101e-5 |
| 0.70 | 7.1378e-5 | 1.2243e-4 | 1.9524e-4 |
| 0.90 | 1.0270e-4 | 3.7393e-4 | 2.0421e-3 |
| 0.99 | 1.8609e-4 | 9.7192e-4 | 1.6620e-2 |
Superseded at a/M=0.99 — see CORRECTION_NOTE_2026-12-26: corrected totals scalar 2.24e-4, EM 1.07e-3, grav 1.78e-2 per 1/M²

Reading: the scalar total dips slightly then rises ×2.5 by a/M=0.99; the EM
total grows ×58 and the grav total ×8,670 over the same range, overtaking
the scalar total between a/M=0.5 and 0.7. The growth is driven by the
corotating superradiant modes through the mΩ_H occupation shift while T_H
falls — rotational energy extraction, not a negative-energy source.

## Dominant-mode share of the family total
| a/M | scalar dominant | EM dominant | grav dominant |
|---|---|---|---|
| 0.00 | l=m=0, 90.0% | l=1 (m-degenerate), 32.7% per m | l=2 (m-degenerate), 19.8% per m |
| 0.50 | l=m=0, 71.6% | l=m=1, 86.2% | l=m=2, 88.6% |
| 0.90 | l=m=1, 48.3% | l=m=1, 67.4% | l=m=2, 84.4% |
| 0.99 | l=m=2, 39.0% | l=m=1, 47.2% | l=m=2, 77.0% |

(Full per-spin dominant rows for all six spins are in
`RESULTS_2026-12-19.json`. At a=0 the dominant EM/grav modes are the whole
m-degenerate l multiplet; the share quoted is per single m.)

## Honest limits
- Mode truncation l ≤ 4: measured next-l tail < 0.22% at a/M=0.9 and
  < 1e-6 at a=0, so totals carry a truncation error of that order; the
  a/M=0.99 tail was not separately measured and is assumed of the same
  order, not proven.
- ω grid: 55 points, 0.02–1.60; refinement to 102 points over 0.015–1.80
  moves totals < 0.05% at a/M=0.9.
- Near-extremal values remain the most model-sensitive (T_H → 0 while the
  mΩ_H shift stays finite); treat the a/M=0.99 row as order-of-magnitude
  robust, digits as computed.
- Vacuum Kerr test fields only; no plasma, no back-reaction, no coupling
  to the engine, rings or crystals.

## Files
- `kerr_hawking_totals.py` — solver (actual commands, no placeholders)
- `compute_results.py` — builds `RESULTS_2026-12-19.json` (full mode grid)
- `test_kerr_hawking_totals.py` — **tests 7/7 PASS**
- `make_cheat_sheet.py`, `CHEAT_SHEET_KERR_HAWKING_TOTALS_2026-12-19.png` (eye-checked)
- `MASTER_NOTE_KERR_HAWKING_TOTALS_2026-12-19.md` — note for master file (master not edited)
