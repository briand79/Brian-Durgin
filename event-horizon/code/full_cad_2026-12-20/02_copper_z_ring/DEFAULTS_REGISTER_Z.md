# DEFAULTS REGISTER — Subsystem 2, Copper Z Ring (2026-12-20)

Everything not in the record is listed here, flagged, nothing hidden.
Brian can rule on any entry; the parametric source (`src/params_z.py`)
re-runs with ruled values.

## Flagged discrepancy (not a default — a conflict, resolved to the record)

- **Brief size Ø36.61 m vs record Ø25.00 m:** Ø36.61 m is the Gold Y diameter
  of record; the copper Z ring of record is Ø25.00 m centreline (Rev G).
  Built at Ø25.00 m. Coordinator/Brian to confirm no change intended.

## Of record (no ruling needed)

Centreline R12,500 mm; envelope ±900 mm; silver cladding on copper with
copper remaining the conductor path (A7); copper composite former (lighter
ruling); copper Z to 360° wobbler, 0.50 RPM via 3000:1 (002); hardened track
strip 12 mm; Si₃N₄ bearing balls, balls only/no race; mechanical keying
retention; densities Cu 8960 / Ag 10490 / steel 7850 / Si₃N₄ 3200.

## Defaults (Brian may rule)

1. Segment count 24 (pitch 15°), segment span 14.6°, splice gap 0.4° (87 mm).
2. Radial stack: inner R11,800; composite former 900 thick (R11,800–12,700),
   axial 1000; copper conductor 300 thick (R12,700–13,000), axial 1120;
   total axial 1200.
3. Silver cladding thickness 40 (outer radial), axial cap plates t40,
   end contact plates t3.
4. Coolant channel in each copper axial face: 180 wide × 45 deep, sealed by
   the silver cap (feature itself is a default — no channel in the record).
5. Composite former density 1600 kg/m³ (mass only).
6. Splice design: end flanges t40 brazed a12 perimeter; Ag shim t4;
   8× M24 grip 84 AF36; outer strap 520×940, Ag skin t8, braze a12,
   8× M16; inner strap 440×800, braze a12, 6× M16. All sizes default.
7. Track strip width 80 and ball Ø120 (carried from the prior CAD package's
   stated defaults); strip segment 600 arc; fleet 124 (computed, last
   trimmed); clip+balls sets 24 (1 per segment).
8. Wobbler flange, all geometry default (connection itself of record):
   foot 1100×1100×40, 8× M20 on 760 pitch; boss Ø720×90; braze bead a12;
   disc Ø1100×45; bore Ø480 H7; keyway 110×26 DIN 6885; 12× Ø33 on
   PCD Ø920; 12× M30 stacks; 6 ribs 245×90 t16; steel material; count 1,
   mounted on a segment axial face at segment centre.
9. General tolerance ISO 2768-mK; finishes Ra 3.2 general, Ag outer Ra 1.6,
   strip face Ra 0.4 (carried conventions).

## Record tension flagged

- Engine record elsewhere says bearing balls sit on the gold rings only
  ("no bearings on the copper coil-work"); the 002 bench of record says
  bearings X/Y/Z with copper Z to the wobbler. This subsystem follows the
  brief + 002 bench ruling and models the copper Z track/bearing interface
  (Z3/Z4). If Brian rules gold-only, Z3/Z4 delete without touching Z1/Z2/Z5.
