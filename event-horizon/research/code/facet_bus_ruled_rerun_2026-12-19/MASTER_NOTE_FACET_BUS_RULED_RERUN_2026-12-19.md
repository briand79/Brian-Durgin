# Master note — facet + bus ruled-values re-run, 2026-12-19

For the master file; NOT inserted (master not edited by this
package). Summary of EVENT_HORIZON_FACET_BUS_RULED_RERUN_2026-12-19,
the re-run of the facet tolerance and bus fault/dump simulations
at the seven facet + bus rulings Brian gave on 2026-12-19
(19:36–19:41 CST).

- Facet stack at ruled configuration (precision class, flat
  facet, 8 mounts at corners + edge midpoints, least-squares
  seating plane, 200,000-sample MC, seed 20261219): piston
  99.7 pct 1.09 mm (sigma 0.420 mm), tilt 99.7 pct 0.00421°,
  corner gap 99.7 pct 1.37 mm, worst mount residual after
  plane fit 0.65 mm at 99.7 pct. Paper criterion PASS.
- Fleet mass at ruled values: carbon composite 10 mm plates
  32.0 t fleet (ruled); mounts 0.8–8.0 t fleet at the
  parametric 5–50 kg per mount (count ruled at 8/facet, unit
  mass unruled); facet system 32.8–40.0 t. Record total
  3,504.3 t unchanged; beside-record range 3,537.1–3,544.3 t.
- NOTE for a future master edit: the facet basis package prose
  and the 2026-12-19 rulings sheet state a mount fleet range
  of 8–160 t; the source code table gives 0.8–8.0 t. Flagged
  in the re-run report; rulings sheet not altered.
- Bus at ruled values (1 ms clear, R = 1.851 mΩ,
  tau 9.11–11.54 ms): feed before clear 54.03 MJ (18.0/14.8%
  of event), total at clear 300.27–365.89 MJ, dump peak
  54.03 GW at exactly 10 kV, energy to 1% at 20.99–26.58 ms.
  Sealed segmented containment: worst-case (N = 1) event
  365.89 MJ inside the stored-window envelope 623.72 MJ;
  per-segment table parametric (N unruled). All four
  ruled-target checks PASS. Tests 18/18, this build only.
- Status: paper/simulation only; source OPEN
  (HOLD_SOURCE_OPEN); GATE_05 1.489× unchanged; fabrication
  next, not done.
