# Event Horizon 002 — Facet C mounts, tolerances, sagitta — 2026-12-19

Brian order 2026-12-19 19:17 CST: engine facet coding alongside the film.
Paper/simulation only. No design change, no master-file edit, nothing
ordered, quoted, fabricated, flashed or posted. Designs and rulings are
Brian's; code by Muse under his orders. Negative-energy source OPEN
(HOLD_SOURCE_OPEN); fabrication next, not done.

## Record used (not changed)

- Facet C: 100 m² per crystal, 10.0 m square side, flux 9.67×10⁶ W/m²
  (recomputed 9.666875×10⁶ from 0.9666875 GW per crystal).
- 20 crystals, 10 per ring, total facet area 2,000 m².
- X ring Ø42.86 m (R 21.43 m), Y ring Ø36.61 m (R 18.305 m),
  bubble Ø46 m (R 23 m), engine only.
- Fit margins reproduced: Y ring arc margin 1.501 m, chord margin
  1.313 m; X ring arc margin 3.465 m, chord margin 3.244 m.

## 1. Sagitta and gap geometry — facet_geometry.py

A flat 10 m facet tangent at its centre against the curved surface:

| Surface | Edge-midpoint sagitta | Corner sagitta |
|---|---|---|
| X ring (cylinder, R 21.43 m) | 0.591 m | 0.591 m on the ring cylinder; 1.200 m sphere-equivalent upper bound |
| Y ring (cylinder, R 18.305 m) | 0.696 m | 0.696 m on the ring cylinder; 1.421 m sphere-equivalent upper bound |
| Bubble sphere (R 23 m) | 0.550 m | 1.114 m |

- Required mount take-up for a flat facet: 0.55 m at bubble edge
  midpoints up to 1.11 m at bubble corners; on the rings themselves
  0.59 m (X) and 0.70 m (Y) across the curved direction.
- Full 41×41 gap map over the facet for the bubble sphere is in
  RESULTS_2026-12-19.json: gap is zero at the tangent centre and rises
  smoothly to 1.114 m at the corners.
- A flat facet therefore cannot sit flush: the mount system must
  absorb roughly 0.6–1.1 m of geometric take-up (shim/adjuster travel
  or standoff grading), or the facet must be curved or segmented.
  That choice is Brian's — see decisions flagged below.

## 2. Mount tolerance stack-up — facet_tolerance_mc.py

Monte Carlo, 200,000 samples per class, seed 20261219, four independent
uniform error sources. These are paper assumptions, not rulings:
mount length, facet flatness, ring seat runout, thermal mismatch
allowance (all in mm, ± values).

| Class | Mount | Flatness | Seat | Thermal | Gap σ | Gap 99.7 pct | Worst case | Tilt 99.7 pct | Meets paper criterion |
|---|---|---|---|---|---|---|---|---|---|
| Coarse | 5.0 | 3.0 | 5.0 | 4.0 | 5.01 mm | 13.38 mm | 17.0 mm | 0.054° | No |
| Standard | 2.0 | 1.0 | 2.0 | 1.5 | 1.94 mm | 5.14 mm | 6.5 mm | 0.022° | Yes |
| Precision | 0.5 | 0.3 | 0.5 | 0.4 | 0.50 mm | 1.34 mm | 1.7 mm | 0.005° | Yes |

Paper criterion used for the verdict column only (not a ruling):
residual centre gap within ±10 mm and tilt within 0.10°, both at the
99.7 percentile. Monte Carlo σ matches the analytic root-sum-square
to under 2 percent for every class (checked in tests). Corner gap at
99.7 pct, including tilt across the 10 m baseline: coarse 14.92 mm,
standard 5.79 mm, precision 1.49 mm.

Reading: the standard class already keeps residual gaps near 5 mm —
small next to the 0.6–1.1 m geometric take-up, so adjuster travel,
not machining precision, is the dominant mount requirement. Coarse
fails the paper criterion on gap alone.

## 3. Facet and mount mass — facet_mass.py, parametric only

Plate mass per facet = density × thickness × 100 m²; fleet = 20 facets.
Materials are variables, not a material ruling. Examples (all 20 facets,
plate only): carbon composite 1,600 kg/m³ at 10 mm = 32 t; sapphire
3,980 kg/m³ at 10 mm = 79.6 t, at 50 mm = 398 t; titanium 4,430 kg/m³
at 10 mm = 88.6 t. Mounts parametric: 4/6/8 mounts per facet at
5–50 kg per mount gives 0.4–8.0 t per facet, 8–160 t for 20 facets.

No facet or mount mass is added to the 3,504.3 t known record.
The full tables are in RESULTS_2026-12-19.json.

## Decisions flagged for Brian (not decided here)

1. Mount concept: flat facet with graded standoffs/adjusters absorbing
   0.6–1.1 m take-up, versus curved facet, versus segmented facet.
2. Tolerance class to design to: coarse fails the paper criterion;
   standard and precision pass. Class choice is Brian's ruling.
3. Facet material and thickness: mass swings from tens to hundreds
   of tonnes across the parametric table; unruled.

## Tests

15/15 PASS in this package only (test_facet_tolerance.py), covering
flux, fit margins, sagitta values and monotonicity, gap-map centre and
corner, Monte Carlo reproducibility, analytic RSS agreement, class
ordering, worst-case stack sums, criterion verdicts, and mass scaling.

## Honest status

Paper/simulation only. Facet geometry and tolerance behaviour are
computed, not measured; the real cone and facet behaviour are
unmeasured. Negative-energy source OPEN, GATE_05 1.489× stands as
recorded, fabrication next and not done.
