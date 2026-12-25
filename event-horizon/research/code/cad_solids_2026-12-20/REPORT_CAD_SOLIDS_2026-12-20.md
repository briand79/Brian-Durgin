# Event Horizon 002 — CAD solids: brackets, cables, pinions (paper CAD only)

> This is a historical report, not fabrication approval. See `README.md` for
> the current generator, its checks, and their limitations. The historical
> STEP bounding-box measurements below used cached triangulation and are not
> directly comparable to the current geometry-based measurements.

Brian's orders 2026-12-20 17:15–17:16 CST: build the CAD solids the 2026-12-17
clearance sweep left open, at the highest-end CAD standard — dimensioned well
enough to look up and build the part from — and draw every line, every joint,
every thing; no placeholder boxes. Paper/CAD only: nothing ordered, fabricated
or quoted. Negative-energy source untouched, stays OPEN.

Toolchain: CadQuery 2.8.0 parametric Python (src/). Every part exports STEP
(primary), STL, and its parametric source. Every STEP was re-opened and its
bounding box verified (max delta 6.1 mm on multi-metre cable assemblies,
≤1 mm on machined parts). Verification: **75/75 PASS, this package only**
(VERIFICATION_CAD_SOLIDS_2026-12-20.txt).

## What the sweep assumed — and what was modelled

The 2026-12-17 sweep named no specific brackets; it bounded everything inside
torus envelope half-thicknesses (Gold X ±1.30 m, Gold Y ±1.20, Brass ±1.00,
Copper ±0.90 around centrelines R21.43 / 18.305 / 14.955 / 12.50 m). The parts
below are the bracket/cable/pinion set from the interfaces of record (spine
nodes, track strip, polar hubs, crystal through-mounts, 3000:1 final-stage
drives). Anything not in the record is a **stated default**, flagged (DEFAULT)
— Brian can rule on any of them; none is hidden.

## Part list (bounding box, volume, mass at record material)

| Part | Solids content | BBox mm | Mass |
|---|---|---|---|
| B1_NODE_GUSSET_BRACKET | plate + boss + 4 ribs + 4 weld beads + 8× M20 stacks | 466×466×110 | 25.0 kg brass |
| B2_TRACK_STRIP_SEGMENT | 600 mm arc strip + 3 keying tabs | — | 4.7 kg hardened steel |
| B2A_TRACK_STRIP_CLIP_BALLS | U-clip + 2× M12 stacks + 2× Si₃N₄ balls | — | 15.1 kg |
| B3_HUB_BRACKET | flange + boss + weld torus + 8× M24 stacks | Ø900 class | 223.4 kg steel |
| B4_CRYSTAL_MOUNT | flange + bezel + retaining ring + ribs + M16×4 + M12×8 | 700×700×~110 | 110.4 kg |
| C1_SPINE_CABLE_BAY_RUN | cable + 2 connectors + 3 P-clamps (all fittings modelled) | 3376 long | 65.3 kg |
| C2_CRYSTAL_FEED_CABLE_ARC | 36° arc cable + 2 connectors + 3 P-clamps | 4092×78×12253 | 80.6 kg |
| C3_PINION_DRIVE_CABLE | bent run, 2× R300 elbows + 2 connectors + 2 clamps | 2106×1192×2399 | 45.1 kg |
| P_X_PINION | 28T involute + hub + set screw | Ø1531×460 | 4,777 kg steel |
| P_Y_PINION | 24T involute + hub + set screw | Ø1323×460 | 3,424 kg steel |
| P_BRASS_PINION | 20T involute + hub + set screw | Ø1097×460 | 2,287 kg steel |

Full per-part dimensions are on the 9 drawing sheets (drawings/, SVG + PDF)
and in the parametric sources (src/params.py, parts.py, cables.py, pinions.py).

## Key dimensions and joints

- **B1 (J1, J-weld):** plate 400×400×12 **of record**; boss Ø160×30, pilot bore
  Ø124 (DEFAULT); 4 gusset ribs 180×120×t10 at the diagonals; **12 mm fillet
  weld beads of record** modelled at every rib foot and called out on the
  drawing; 8× M20 holes Ø22 on 300 pitch, full washer/head/shank/washer/nut
  stacks modelled. Node count of record: 256 — fleet = 256 × B1.
- **B2 (J2, J3):** strip 12 thick **of record**, width 80 (DEFAULT), arc radius
  = gold bore R20430 (DEFAULT: centreline −1.00 m); retention by **mechanical
  keying of record** — 3 tabs 40×20×10 per 600 mm segment; U-clip 110 wide with
  2× M12 stacks; Si₃N₄ balls Ø120 (DEFAULT size; material of record A30) seated
  tangent on the strip face, +4 embed — balls only, no race/housing (record).
- **B3 (J4):** flange Ø900 (DEFAULT) t40, boss Ø520×60 with a9 weld torus,
  bore Ø360 H7 (DEFAULT) + DIN 6885 keyway 90×21, 8× Ø26 on PCD Ø720 with
  M24 stacks. Sits at the pole hub — intended contact zone, as the sweep ruled.
- **B4 (J5):** flange 700×700×25, bore Ø440, crystal Ø420 (DEFAULT) through-
  mounted (record A2); steel bezel Ø560/Ø420×30 + retaining ring, 8× M12 on
  PCD Ø500; flange 4× M16 on 620 pitch; 4 gusset ribs 130×90×t8.
- **Cables (J6, J7):** every connector modelled — gland taper, body, hex nut,
  two coupling rings, contact face. C1: Ø64 (DEFAULT), one bay 2936 **of
  record**, clamps at 500/1468/2436. C2: Ø40 (DEFAULT), 36° station arc at
  10 crystals/ring **of record**, route radius R20580 in-bore (DEFAULT).
  C3: Ø50 (DEFAULT), straights 900/700/800, bend radius R300 = 6×Ø (≥5×Ø rule).
  P-clamps modelled complete: band, leg, M12 bolt + nut.
- **Pinions (J8, J9):** true involute profiles computed point-by-point
  (20° pressure angle, addendum 1.00 m, dedendum 1.25 m), from the gearing of
  record — X: 28T × module 51.02, pitch Ø1428.56, ring 840T; Y: 24T × 50.85,
  Ø1220.40, ring 720T; Brass: 20T × 49.85, Ø997.00, ring 600T; every stage
  exactly 30:1, total 3000:1 **of record**. Face width 400 (DEFAULT — the
  record Lewis check brackets it: ~35 MPa at 200 face, ~14 MPa at 500, so 400
  sits at ~17 MPa by the same formula). Bore Ø300/Ø300/Ø240 H7 (DEFAULT),
  DIN 6885 keyways 70×18 / 70×18 / 56×15, set screw M24/M24/M20 over the
  keyway, retaining groove, hub boss 60. Backlash 0.5 mm at rim (record
  default). Fit: bore H7 / shaft k6 press-light (DEFAULT callout).

## Joint-by-joint assembly list

J1 node plate → spine node: 8× M20 stacks, grip 12, torque to standard VDI
2230 for M20 brass/steel (DEFAULT practice). J2 strip → bore: keying tabs,
no fasteners (record). J3 clip → strip edge: 2× M12. J4 hub bracket → pole
hub: 8× M24. J5 crystal mount → ring wall: 4× M16 + bezel 8× M12. J6 cable
connectors: threaded coupling rings, hand-tight + lock ring (DEFAULT). J7
P-clamps → structure: M12 each. J8 pinion → shaft: H7/k6 + parallel key +
set screw. J9 pinion → ring gear: external mesh at rim, centre distances
X 22,142.7 / Y 18,915.2 / Brass 15,453.5 mm. Welds: B1 rib feet + boss a12
fillet (record size); B3 boss a9 (DEFAULT); B4 ribs a6 (DEFAULT, drawn).

## Clearance re-verification — with the real solids in place

Method: solids placed at their mounted/routed positions (ASSEMBLY_ALL_PARTS
.step); radial extents measured from tessellation vertices against the sweep's
envelope bands; pinions cross-checked against the neighbouring ring tori by
720-point sampling. Results (clearance_results.json):

- B1, B2, B2A, B4, C1, C2 all **inside** their host envelope bands.
- B3 is in the pole hub zone — intended contact, excluded by the sweep's own
  rule, same as the poles in 2026-12-17.
- Pinion free gaps: P-X vs Brass 5.422 m; P-Y vs Gold X **0.554 m** (smallest);
  P-Brass vs Gold X 4.128 m; P-Brass vs Copper 1.505 m — all positive.
- **Sweep worst gaps HOLD with the solids in place: X–Y 0.499 m, Y–Brass
  1.025 m, Brass–Copper 0.429 m — all above the 0.40 m floor.** The CAD-solids
  tail of the 2026-12-17 sweep is CLOSED on paper.

## Defaults flagged for Brian's ruling (not in the record)

Gear face width 400; pinion bores/keyways/set screws; hub flange Ø900/PCD
Ø720/bore Ø360; gold bore radius R20430; strip width 80; ball Ø120; crystal
Ø420 and mount bolt pattern; all cable diameters, connector sizes, C2 route
radius R20580, C3 path dimensions; cable composite density 4500; B1 pilot
bore Ø124; B3 weld a9; B4 weld a6; general tolerance ISO 2768-mK; finishes
Ra 3.2 / flanks Ra 0.8. Everything else is of record as cited.

## Files

step/ (11 parts + assembly), stl/ (same), src/ (params, parts, cables,
pinions, build_all, assembly_clearance, drawings, renders, verify,
cheat_sheet), drawings/ (9 sheets SVG + PDF), renders/ (13 PNG),
build_results.json, clearance_results.json, verification.json,
VERIFICATION_CAD_SOLIDS_2026-12-20.txt, CHEAT_SHEET_CAD_SOLIDS_2026-12-20.png.

Honest status: design, formulas and simulation held and complete on paper;
fabrication next and not started. Nothing ordered, fabricated, quoted or
posted.
