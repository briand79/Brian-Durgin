# Event Horizon 002 — Facet and bus rulings — 2026-12-19

Seven rulings given by Brian one at a time on the evening call of
2026-12-19 (from 19:35 CST; the seventh followed at 19:41 CST).
They close the decisions flagged open by two packages of the
same day:

- Facet basis: EVENT_HORIZON_FACET_TOLERANCE_2026-12-19
  (Facet C mounts / tolerances / sagitta, tests 15/15 PASS).
- Bus basis: EVENT_HORIZON_KERR_SUPERRADIANCE_TAILS_BUS_2026-12-19
  (10 kV bus fault / arc / dump paper simulation, tests 23/23 PASS).

Each ruling is marked: BRIAN DIRECT (his own pick), DELEGATED
(Muse ruled on Brian's stated criterion; overturnable with one
word), or ACCEPTED RECOMMENDATION (Brian adopted the recommended
option). Paper only throughout.

## Facet rulings

### 1. Facet mount concept — FLAT facet with graded standoffs/adjusters
BRIAN DIRECT. Ruled by Brian 19:36 CST: "Let's go with the flat one."
Basis: a flat 10 m facet tangent at its centre leaves a sagitta
gap of 0.591 m at the X ring (R 21.43 m), 0.696 m at the Y ring
(R 18.305 m), 0.550 m at the bubble sphere edge midpoints and
1.114 m at the bubble corners (R 23 m); the mount system absorbs
roughly 0.6–1.1 m of geometric take-up through graded standoffs
and adjuster travel. Curved and segmented facet concepts not
adopted. Record used: Facet C 100 m² per crystal, 10.0 m square
side, flux 9.666875×10⁶ W/m², 20 crystals (10 per ring), total
facet area 2,000 m²; fit margins Y ring arc 1.501 m / chord
1.313 m, X ring arc 3.465 m / chord 3.244 m.

### 2. Facet tolerance class — PRECISION
BRIAN DIRECT. Ruled by Brian 19:37 CST: "Let's go with precision" —
chosen over the standard-class recommendation. Precision figures
(Monte Carlo, 200,000 samples per class, seed 20261219; sources
mount ±0.5 mm, flatness ±0.3 mm, seat ±0.5 mm, thermal ±0.4 mm):
gap sigma 0.50 mm, gap 99.7 pct 1.34 mm, worst case 1.7 mm,
tilt 99.7 pct 0.005°, corner gap 99.7 pct 1.49 mm. Paper criterion
(gap within ±10 mm and tilt within 0.10° at the 99.7 percentile):
precision passes; standard also passed (gap sigma 1.94 mm, 99.7
pct 5.14 mm) but was not chosen; coarse fails (99.7 pct 13.38 mm).
Monte Carlo sigma matches analytic root-sum-square within 2%.

### 3. Facet material and thickness — CARBON COMPOSITE, 10 mm
DELEGATED. Brian 19:37 CST: "Whatever makes the lightest and
works with the formulas." On that criterion Muse ruled carbon
composite (density 1,600 kg/m³) at 10 mm — the lightest entry in
the parametric table that carries the Facet C geometry/flux
record. Plate mass 1.6 t per facet, 32 t for all 20 facets.
Rejected on mass: sapphire 10 mm (79.6 t fleet), sapphire 50 mm
(398 t), titanium 10 mm (88.6 t). Overturnable by Brian with one
word. The 32 t plate mass is now a ruled-material computed value;
mount count was ruled separately (ruling 7 below) while
per-mount mass stays parametric, so the 3,504.3 t known record
total is unchanged.

### 7. Facet mount count — 8 mounts per facet
BRIAN DIRECT. Ruled by Brian 19:41 CST: "Alright let's do eight
then." Eight mounts per facet, placed at the corners plus the
edge midpoints, for grading control under the precision class
(ruling 2) on the flat facet with graded standoffs/adjusters
(ruling 1). Mount mass is now bounded: 8 mounts per facet × 20
facets at the parametric 5–50 kg per mount leaves the 0.8–8.0 t
fleet range still open on per-mount mass; the plate mass stands
ruled at 32 t (ruling 3). Because per-mount mass is not yet
ruled, no mount mass is added to the 3,504.3 t known record
total.

## Bus rulings

Record used (not changed): 10 kV bus, ledger 54.03375 GW
(54.033 GW record, 20 crystals), bus current 5,403.375 kA,
stored energy 246.24–311.86 MJ, implied bus inductance
16.87–21.36 µH.

### 4. Bus fault clearing-time target — 1 ms
BRIAN DIRECT. Ruled by Brian 19:38 CST: "Let's go with the one
millisecond then" — matching the recommendation. Basis: a bolted
fault is fed at the full bus power, 54.03 MJ per ms, on top of
the stored energy; stored energy alone sustains a full-power
fault for 4.56–5.77 ms, and total fault energy including feed is
300.27–365.89 MJ at 1 ms but 5,649.61–5,715.23 MJ at 100 ms —
the feed dominates past about 5 ms, so a 1 ms clear sits inside
the stored window before the feed dominates.

### 5. Bus dump resistor / tau — AS COMPUTED
ACCEPTED RECOMMENDATION. Brian 19:39 CST: "Let's go ahead and go
with your recommendation." Resistive dump at rated current:
R = 1.851 mΩ, tau = L/R = 9.11–11.54 ms, peak dump power
54.03 GW at bus voltage, decaying as exp(−2t/tau); energy
remaining at t = tau is e^−2 = 13.5%. The 10 kV record is held:
a faster dump was rejected because it would push the peak
voltage to roughly ten times the bus.

### 6. Bus arc containment — SEALED SEGMENTED containment
ACCEPTED RECOMMENDATION. Brian 19:39 CST: "Go ahead and do with
your recommendation." Each bus section sits in its own sealed
cell; pressure relief is vented outward, away from the crystals
and the core; the faulted section is isolated — paired with the
1 ms clearing target of ruling 4. Open arc chutes not adopted.

## Honest status

Paper/simulation only. Nothing ordered, quoted, fabricated,
flashed, deployed or posted; no video (the film stays held).
Negative-energy source OPEN (HOLD_SOURCE_OPEN); fabrication
next, not done. The 10 kV bus record and the 54.033 GW ledger
are unchanged by these rulings. Facet plate mass 32 t is now a
ruled-material computed value (ruling 3); mount count is ruled
at 8 per facet (ruling 7) but per-mount mass remains parametric
(0.8–8.0 t fleet range still open), so the 3,504.3 t known record
total is unchanged.
CORRECTION (2026-12-19): the mount fleet range in this sheet
originally read 8–160 t, copied from the facet tolerance report's
prose; corrected to 0.8–8.0 t per that package's own code table
(facet_mass.py: 160 mounts × 5–50 kg = 0.8–8.0 t).
Facet geometry and tolerance behaviour are computed, not
measured; the real cone and facet behaviour are unmeasured.
GATE_05 1.489× stands as recorded. Designs and rulings are
Brian's; Muse wrote code under his orders, open source under
his name.

Source of record for the ruling session:
RULINGS_IN_PROGRESS.md in this folder. Basis packages:
EVENT_HORIZON_FACET_TOLERANCE_2026-12-19 and
EVENT_HORIZON_KERR_SUPERRADIANCE_TAILS_BUS_2026-12-19
(Drive EVENT HORIZON, GitHub event-horizon/code/).
