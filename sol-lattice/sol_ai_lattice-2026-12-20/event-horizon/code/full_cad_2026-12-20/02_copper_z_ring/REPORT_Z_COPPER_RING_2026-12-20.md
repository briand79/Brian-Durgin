# Event Horizon 002 — SUBSYSTEM 2: COPPER Z RING, full CAD (paper CAD only)

Brian's standard (2026-12-20): highest-end CAD, build-the-part-from-the-file
detail — every line, every joint drawn and dimensioned; no placeholder boxes.
Fasteners are full washer/head/shank/washer/nut stacks; brazes are modelled
beads with sizes and drawing symbols. Paper/CAD only: nothing ordered,
fabricated, quoted or posted. Negative-energy source untouched, stays OPEN.

Built on (not redoing) `EVENT_HORIZON_CAD_SOLIDS_2026-12-20/`: same CadQuery
2.8.0 toolchain/venv, same `bolt_stack` fastener builder, same drawing-sheet
and STL-render code, same materials/densities and flagged-default convention.

## ⚠ Size discrepancy flagged, built to the record

The subsystem brief said "Ø36.61 m class". **Ø36.61 m is the GOLD Y ring
diameter of record. The copper Z ring of record is Ø25.00 m** (Rev G:
copper Ø25.00 · brass Ø29.91 · gold Y Ø36.61 · gold X Ø42.86; centreline
R12,500 mm, envelope ±900 mm). This subsystem is built at the record size.
If Brian rules the copper ring to Ø36.61 m, the parametric source re-runs at
the new R_CL in one line (`src/params_z.py`).

## Design of record carried

- Silver-clad copper Z ring (A7, 2026-11-27): **copper remains the conductor
  path**; silver cladding is an addition (~6% better conduction, inductance
  unchanged, no ledger change, no negative-energy implication). Modelled as
  **real layered geometry**: composite former / copper conductor / silver
  cladding + silver axial caps + silver end plates — see Section A-A on
  drawing Z1.
- Copper **composite former** (lighter-machine ruling 2026-12-16).
- Holds the assembly together; **connects to the 360° wobbler** (002 bench of
  record: copper Z to wobbler, rings + wobbler 360°, gearing 3000:1 to
  0.50 RPM).
- Its own track/bearing interface: **hardened track strip 12 mm of record**,
  **bearing balls only, no race/housing**, Si₃N₄ balls (A30), retention by
  **mechanical keying of record**. (The older gold-only bearing note is
  superseded for 002 by the 002 bench ruling "bearings X/Y/Z" — flagged in
  the register.)

## Parts (STEP primary + STL + parametric source each; every STEP re-opened)

| Part | Content | Solids | Mass each | Fleet | Fleet mass |
|---|---|---|---|---|---|
| Z1_CONDUCTOR_SEGMENT | composite former R11800–12700 ×1000 ax; Cu conductor R12700–13000 ×1120 ax, 2 sealed coolant channels 180×45; Ag cladding R13000–13040; Ag caps t40 ×2; Ag end plates t3 ×2 | 7 | 16,383.0 kg (Cu 9,372.0 / Ag 2,516.1 / composite 4,495.0) | 24 | 393,192 kg |
| Z2_SEGMENT_SPLICE_JOINT | 2× Cu end flanges t40, Ag shim t4, 8× M24 stacks (grip 84), outer Cu strap + Ag skin t8 + a12 braze beads + 8× M16, inner strap + beads + 6× M16 | 124 | 1,539.3 kg | 24 | 36,943 kg |
| Z3_TRACK_STRIP_SEGMENT | hardened strip 600 arc × 80 wide × 12 thick (record), 3 keying tabs | 4 | 4.7 kg | 124 | 584 kg |
| Z4_BEARING_CLIP_BALLS | clip face + 2 side plates, 2× M12 stacks, 2× Si₃N₄ balls Ø120 on strip face | 15 | 6.8 kg | 24 | 163 kg |
| Z5_WOBBLER_FLANGE | foot 1100×1100×40 + 8× M20, boss Ø720×90, braze bead a12 torus, disc Ø1100×45, bore Ø480 H7 + keyway 110×26, 12× Ø33 on PCD Ø920 + 12× M30 stacks, 6 gusset ribs | 110 | 845.6 kg | 1 | 846 kg |
| Z_SUBASSEMBLY_SEGMENT_STATION | Z1 + Z2 at +7.5° + Z3 + Z4 + Z5 on +axial face | 260 | 18,779.5 kg | — | — |

**SUBSYSTEM TOTAL (fleet): 431,729 kg ≈ 431.7 t.**
Masses are summed solid volumes × record densities (Cu 8960, Ag 10490,
steel/hardened steel 7850, Si₃N₄ 3200, composite 1600 DEFAULT); small
overlaps at beads/tabs/end plates are included, as in the prior package.

## Joints

- **JZ1 segment → splice flange:** braze, a12 perimeter bead (DEFAULT size),
  flange t40 Cu against segment end face + Ag end plate t3 contact face.
- **JZ2 flange → flange:** Ag shim t4 (conductor zone 300×1120) clamped by
  8× M24 full stacks, grip 84, AF36, radial rows at ±150/±450 from section
  centre, axial ±400.
- **JZ3 outer strap → segments:** Cu strap 520×940 + Ag skin t8 spanning the
  joint on the outer (cladding) face, braze a12 beads on all long edges
  (modelled triangular prisms), plus 8× M16 radial stacks.
- **JZ4 inner strap → segments:** Cu strap 440×800, braze a12 beads, 6× M16
  radial stacks.
- **JZ5 strip → segment inner face:** mechanical keying, 3 tabs 40×20×10 per
  600 mm segment (record — no fasteners).
- **JZ6 clip → strip:** 2× M12 stacks; balls Ø120 tangent on strip face
  R11788, +4 embed — balls only, no race/housing (record).
- **JZ7 wobbler flange → segment axial face:** foot 1100×1100×40, 8× M20
  stacks on 760 pitch; flange disc Ø1100, bore Ø480 H7 + DIN 6885 keyway,
  12× M30 stacks on PCD Ø920 to the wobbler side (interface geometry DEFAULT,
  connection of record).

## Envelope verification (record band R11600–R13400, axial ±900)

- Segment outer R13040 ≤ R13400 ✓; inner R11800 ≥ R11600 ✓; axial ±600 ✓.
- Ball innermost extent R11672 ≥ R11600 ✓.
- Wobbler flange: foot at axial +600, disc top at +775 ≤ +900 ✓; disc radial
  extent R11950–R13050 inside band ✓.
- Ring closure: 24 segments × 15° pitch = 360°; span 14.6° + 0.4° splice
  gap (87 mm at centreline) = pitch ✓.

## Tests — THIS SUBSYSTEM ONLY

**51/51 PASS** (`VERIFICATION_Z_2026-12-20.txt`, `verification.json`):
per-part STEP/STL existence, STEP re-open with bbox delta ≤10 mm (max
5.88 mm on Z1 — compound-bbox control-point inflation on revolved faces, same
behaviour recorded in the prior package; STEP bbox is authoritative),
volumes/masses > 0, record checks (R12500, closure, layer stack 900+300+40,
axial stack 1120+2×40), envelope checks, fleet arithmetic, drawings and
renders present. No tests from other subsystems are claimed here.

## Files

`src/` (params_z, parts_z, build_z, drawings_z, renders_z, verify_z),
`step/` + `stl/` (5 parts + subassembly), `drawings/` (5 sheets SVG+PDF:
Z1 with Section A-A layer stack, Z2 splice, Z3/Z4 track & bearing, Z5
wobbler flange, Z subassembly/ring), `renders/` (6 PNG, eye-checked),
`build_results.json`, `verification.json`, `DEFAULTS_REGISTER_Z.md`.

Honest status: design/CAD on paper, held and complete for this subsystem;
fabrication next and not started. Nothing filed to Drive/GitHub — the
coordinator consolidates.
