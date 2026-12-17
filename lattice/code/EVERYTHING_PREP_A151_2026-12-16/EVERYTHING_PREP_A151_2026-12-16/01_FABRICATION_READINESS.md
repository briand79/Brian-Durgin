# Fabrication Readiness — Adapter PCB — Paper Prep Only

Status: READY TO QUOTE WHEN BRIAN REOPENS QUOTING. Quotes are paused by
Brian's order (2026-12-15). Nothing submitted, ordered, purchased or paid.
No pricing in this package.

## Board of record
- Galactus adapter Rev2, routed: 150.1 x 112.1 mm, 4 layers, 1.6 mm FR4,
  1 oz copper. Stack F.Cu / In1.Cu GND / In2.Cu +3V3 / B.Cu.
- DRC: 0 unconnected, 0 clearance/hole/track-width violations;
  3,425 segments, 548 vias, drill 0.25-3.2 mm.
- 294 pre-existing silkscreen warnings only; fab clips silk, not electrical.
- No schematic exists, so ERC cannot run; netlist is electrical source.
  First-article prototype, not production.
- Files verified 2026-12-16: GERBERS_ONLY.zip MD5
  d299bb69112a2a693f8892e7323da589 (13 files);
  ASSEMBLY_PACKAGE.zip MD5 7f477115bd82f78dd8d3cada83a73f63
  (gerbers + BOM 41 lines/170 fitted/5 DNP + CPL 170 placements, top side).

## Brian decisions still needed before any order
1. Confirm in plain words the routed-board ruling: In2.Cu +3V3 plane and
   0.09 mm minimum track (was 0.127 mm). It was filed from a fragmented
   exchange and is not treated as cleanly confirmed until Brian says so.
   Alternative: reroute without the plane change at 0.127 mm.
2. Finish: ENIG recommended (fine-pitch TQFP-144/USON-10/0.5 mm);
   lead-free HASL fallback. Mask/silk fab default unless Brian picks.
3. Quantity/shape: recommended 5 bare, assemble 2. SMT-only assembly
   leaves about 32 through-hole parts to hand-solder; turnkey covers all.
4. U9 (LCMXO2-4000HC-4TG144C MachXO2 bridge) sourcing must be confirmed
   when quoting reopens; fallback bare boards + consigned/Brian-sourced U9.
   Adapter only: this does not fabricate the Quantum Nine Prime chip.
5. At quote time only: match every BOM line to fab part numbers and
   eyeball CPL origin/rotation in preview, especially U9, J1/J2, ESD
   arrays. Do not submit blind. Show Brian landed total, then payment
   and shipping address approval, before any submission.
6. Mandatory setup note: EVAL-AD7606SDZ link LK3 = position A (3.3 V).

## Pre-order checklist (all paper until Brian reopens quotes)
- [ ] Ruling (item 1) confirmed by Brian
- [ ] Finish, mask, quantity, assembly shape chosen
- [ ] U9 sourcing confirmed
- [ ] BOM/CPL preview checked line by line
- [ ] Landed total shown to Brian; payment/address approved by Brian
- [ ] First-article test plan ready (power rails, shorts, JTAG ID,
      bridge loopback, ADC/DAC path, tamper/all-stop inputs)
