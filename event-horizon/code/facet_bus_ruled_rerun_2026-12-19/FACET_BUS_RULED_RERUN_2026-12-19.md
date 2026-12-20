# Event Horizon 002 — Facet + bus re-run at Brian's ruled values — 2026-12-19

Brian order 2026-12-19 19:51 CST: proceed with the ship coding —
re-run the bus and facet simulations against the values he ruled
the same evening (rulings sheet:
EVENT_HORIZON_FACET_BUS_RULINGS_2026-12-19). Paper/simulation
only. No design change beyond the rulings, nothing ordered,
quoted, fabricated, flashed, deployed or posted; no video (the
film stays held). Master file NOT edited — master note in this
package only. Code reuses the facet tolerance package and the
Kerr superradiance / tails / bus package; nothing was rewritten
from scratch.

Ruled configuration used: flat facet with graded
standoffs/adjusters; PRECISION tolerance class; carbon composite
10 mm plates; 8 mounts per facet (corners + edge midpoints);
bus fault clearing target 1 ms; dump R = 1.851 mΩ,
tau = 9.11–11.54 ms; sealed segmented arc containment.

## 1. Facet stack at the ruled configuration — facet_ruled_mc.py

Monte Carlo, 200,000 samples, seed 20261219 (same seed and
precision tolerances as the basis package: mount ±0.5 mm,
flatness ±0.3 mm, seat ±0.5 mm, thermal ±0.4 mm). Each sample
draws an independent length error at each of the 8 ruled mount
points, fits the least-squares seating plane (piston + two
tilts) through the 8 points, and adds the flatness, seat and
thermal sources as common terms, exactly as the basis model did.

| Quantity (99.7 pct unless noted) | Ruled 8-mount plane fit | Earlier precision point model |
|---|---|---|
| Gap / piston | 1.09 mm (sigma 0.420 mm) | 1.34 mm (sigma 0.50 mm) |
| Tilt | 0.00421° (max 0.00538°) | 0.005° |
| Corner gap | 1.37 mm | 1.49 mm |
| Worst mount residual after plane fit | 0.65 mm (max 0.77 mm) | n/a |

Checks: Monte Carlo piston sigma matches the analytic value
0.4208 mm within 0.2%; tilt RMS matches the analytic plane-fit
value within 2% (test-enforced). Paper criterion (gap within
±10 mm and tilt within 0.10° at the 99.7 percentile): PASS —
the ruled configuration meets it with roughly 9× margin on gap
and 24× on tilt. The 8-point plane fit tightens the stack
against the earlier single-point model because the mount error
enters the piston only through the average of 8 mounts; the
dominant residual sources are now the seat and thermal terms,
not the mounts. The graded adjusters still have to absorb the
0.6–1.1 m geometric sagitta take-up from ruling 1 — unchanged;
that is geometry, not tolerance.

## 2. Fleet mass at the ruled values — facet_ruled_mass.py

- Plates (ruled): carbon composite 1,600 kg/m³ at 10 mm =
  1.6 t per facet, 32.0 t for all 20 facets.
- Mounts (ruled count, parametric unit mass): 8 per facet,
  160 mounts fleet-wide. At the basis package's stated
  parametric unit-mass range of 5–50 kg per mount, the fleet
  mount mass is 0.8 t (5 kg), 1.6 t (10 kg), 4.0 t (25 kg),
  8.0 t (50 kg) — a 0.8–8.0 t range. No per-mount mass is
  invented; the range stands until Brian rules a unit mass.
- Facet system fleet total at the ruled values:
  32.8–40.0 t (plates 32.0 t + mounts 0.8–8.0 t).
- The 3,504.3 t known record total is UNCHANGED — no facet
  mass is added to it. Stated beside the record only: if the
  facet system were added, the total would sit at
  3,537.1–3,544.3 t.

FLAGGED DISCREPANCY (for Brian): the basis facet package's
prose, and the rulings sheet copying it, state a mount fleet
range of "8–160 t". The basis package's own code table
(facet_mass.py, RESULTS_2026-12-19.json) gives 0.8–8.0 t at
8 mounts per facet over the same 5–50 kg unit range — the
prose figures are 10–20× the code's. The code arithmetic is
the one that checks out (160 mounts × 5–50 kg = 0.8–8.0 t).
This package reports the code values and flags the prose; the
rulings sheet itself was not altered.

## 3. Bus fault timeline at the ruled values — bus_ruled_timeline.py

Record (unchanged): 10 kV bus, 54.03375 GW ledger, bus current
5,403.375 kA, stored energy 246.24–311.86 MJ, implied bus
inductance 16.87–21.36 µH.

- Fault feed: 54.03 MJ per ms. Energy fed in before the ruled
  1 ms clear: 54.03 MJ. Feed share of the event at clear:
  18.0% (low stored) / 14.8% (high stored) — the feed has not
  taken over; the 1 ms clear sits inside the stored window
  (stored alone sustains a full-power fault 4.56–5.77 ms).
- Total fault energy at the 1 ms clear: 300.27–365.89 MJ
  (stored + feed), matching the ruling basis figures.
- Dump after clear (ruled R = 1.851 mΩ at rated current):
  tau = 9.11–11.54 ms; initial dump power 54.03 GW at a peak
  of exactly 10,000 V — the peak is held at bus voltage, as
  ruled. Stored energy decays as exp(−2t/tau): 13.5% remains
  at t = tau; 1% remains at 20.99–26.58 ms; under 1 MJ by
  60 ms on both tau ends. Full curve in RESULTS_2026-12-19.json.
- Sealed segmented containment check: the containment event is
  bounded by the total at clear. Per-segment event energy,
  taking the faulted segment's share of stored energy
  (stored / N) plus the full 1 ms feed conservatively landing
  in that one segment:

  | Segments N | Per-segment event (MJ) |
  |---|---|
  | 1 (no segmentation benefit) | 300.27–365.89 |
  | 2 | 177.15–209.96 |
  | 4 | 115.59–132.00 |
  | 8 | 84.81–93.02 |
  | 20 (one per crystal) | 66.35–69.63 |

  The segment count N is NOT ruled — the table is parametric
  and the containment verdict below is taken on the bounding
  N = 1 case, so it does not depend on N.

## 4. Verdicts against the ruled targets

| Check | Result |
|---|---|
| Clear (1 ms) inside the stored window: feed 54.03 MJ < stored low 246.24 MJ | PASS |
| Feed below half the event energy at clear (max share 18.0%) | PASS |
| Dump peak held at bus voltage (10,000 V, 54.03 GW) | PASS |
| Containment: worst-case event 365.89 MJ inside the stored-window envelope 623.72 MJ | PASS |
| Event energy vs a 100 ms fault (5,649.61–5,715.23 MJ): 18.8× / 15.6× less | reported |

All four ruled-target checks PASS. Tests for this package:
18/18 PASS (test_ruled_rerun.py, this build only — not merged
with the basis packages' 15/15 and 23/23).

## Honest limits

Paper/simulation only. The facet model is a rigid-plate
least-squares seating model with independent uniform mount
errors; adjuster resolution, standoff grading steps, creep and
thermal gradients across a facet are not modelled. The bus
model is the basis package's lumped L/R model: the fault is a
bolted fault at full bus power, the dump is a single resistive
path at rated current, and the containment check is an energy
bound, not a pressure or arc-plasma simulation — no cell
pressure rating exists in the record to check against, and the
segment count is unruled. Facet and bus behaviour are computed,
not measured; the real cone and facet behaviour are unmeasured.
Negative-energy source OPEN (HOLD_SOURCE_OPEN); GATE_05 1.489×
unchanged; fabrication next, not done. Designs and rulings are
Brian's; Muse wrote code under his orders, open source under
his name.
