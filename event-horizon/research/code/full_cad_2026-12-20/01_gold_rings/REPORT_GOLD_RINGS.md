# Subsystem 1 of 8 — Gold Rings X & Y, full CAD (paper/CAD only)

Brian's standard (2026-12-20): highest-end CAD, build-the-part-from-the-file
detail — every line, every joint drawn and dimensioned; no placeholder boxes.
Fasteners are full washer/head/shank/nut stacks; welds are modelled beads with
drawing symbols; true geometry throughout. **Paper/CAD only — nothing ordered,
fabricated, quoted or posted. Negative-energy source untouched, stays OPEN.**
Not filed to Drive/GitHub (coordinator consolidates).

Built on, not redoing: `EVENT_HORIZON_CAD_SOLIDS_2026-12-20/` — same CadQuery
2.8.0 toolchain, conventions and fastener-stack builder (copied verbatim).
**B2 track strip segment, B2A clip + Si₃N₄ balls and B4 crystal mount are
referenced, not remodelled**: B4 STEP solids are imported and placed ×10 per
ring in the assemblies; B2/B2A geometry and sizes are carried into GR3/GR4.

## Design of record used (master file / engine-ship topic — cited, not changed)

- Two gold rings X and Y, **pure gold**, hollow ribbed composite construction
  (lighter ruling 2026-12-16), spin **0.50 RPM**, precession 0.50 RPM.
- Centreline diameters: **X Ø42.86 m (R21,430 mm)**, **Y Ø36.61 m (R18,305 mm)**;
  ring tube radius **1,324 mm**. (Task brief said "Ø42.86 m class" for both;
  the record gives Y at Ø36.61 m — the record was followed.)
- **20 crystals total, 10 per gold ring at 36° spacing** (2026-12-19 record,
  superseding 12/ring and 16-total); ledger **54.03375 GW = 34.7 rings +
  19.334 crystals**, per-crystal 0.967 GW — unchanged.
- Crystals through-mounted (Amendment A2), between bearing balls; **balls
  only — no race, housing or loop metal**; hardened track strip in the bore
  (record fix: 12 mm strip, mechanical keying); balls ceramic **Si₃N₄** (A30).
- Coverage of record: **ship 1.0000 / bench 0.9703** (unchanged — geometry,
  stations and port axes held).
- Pair joined by shared polar axle hubs, spin as one locked pair (hubs
  themselves are subsystem 3; B3 hub bracket referenced, not remodelled).

## What was modelled

- **GR1 segment (×10 per ring):** hollow ribbed band segment, 36° — inner skin,
  outer skin and two side skins as separate revolved shells (t20, DEFAULT),
  **5 internal transverse ribs per segment modelled as full plates** (t15,
  every 6°, DEFAULT) with **modelled fillet weld beads at every rib foot**
  (20 beads per segment; symbol a6 DEFAULT on the drawing), crystal port
  sleeve OD560 / bore Ø440 at segment centre (through-wall, A2), and all
  splice bolt holes cut in the skins (8× Ø26 radial per end zone in
  inner/outer skins, 6× Ø22 axial per end zone in each side skin).
- **GR2 splice kit (×10 per ring):** bolted joint at every segment boundary —
  outer arc plate + inner arc plate (t25, 1600 arc) with **16× M24 radial
  full stacks**, two side plates with **36× M20 axial full stacks**;
  52 full washer/head/shank/nut stacks per kit, 264 solids per kit, every
  stack placement numerically checked inside the joint box (0 out of box).
- **GR3 track strip:** full annulus, B2 geometry (80 wide × 12 thick of
  record), hardened steel. Seat note: prior package placed the strip at
  R20,430 (bore = centreline −1.00 m, its stated default); in this hollow
  section the bore face is at centreline −1,324, so the strip is seated on
  the bore face (X: R20,094–20,106; Y: R16,969–16,981) — flagged DEFAULT
  deviation, B2 segment/clip parts themselves untouched.
- **GR4 ball complement:** every ball modelled — **X: 419 balls, Y: 354
  balls**, Si₃N₄ Ø120 (B2A), at the realised pitch X 301.3 mm / Y 300.4 mm
  (300 mm pitch DEFAULT, inferred from B2A's ±0.25-of-600 mm placement),
  seated on the strip face with B2A's +4 mm embed, in the bore between
  crystal bays, never over a crystal.
- **Crystal bays ×10 per ring:** GR1 port sleeve + **B4 crystal mount
  imported from the prior package and placed at each 36° station** (not
  remodelled; mass carried at the prior package's 110.36 kg each).
- **Assemblies:** RING_X (3,370 solids), RING_Y (3,305 solids), GOLD_PAIR
  (6,675 solids; X in XZ plane, Y rotated into XY plane, perpendicular,
  shared centre).

## Part list, counts, material, mass (CAD volumes × record densities)

| Part | Per ring | Material | Mass each | Mass per ring |
|---|---|---|---|---|
| GR1_SEGMENT_X | 10 | pure gold 19,320 | 60,749.8 kg | 607,498 kg |
| GR2_SPLICE_KIT_X | 10 | steel 7,850 (DEFAULT mat.) | 2,417.4 kg | 24,174 kg |
| GR3_TRACK_STRIP_FULL_X | 1 | hardened steel 7,850 | 951.7 kg | 951.7 kg |
| GR4_BALL_COMPLEMENT_X | 1 (419 balls) | Si₃N₄ 3,200 | 1,213.1 kg | 1,213.1 kg |
| B4_CRYSTAL_MOUNT (referenced) | 10 | brass basis (prior pkg) | 110.36 kg | 1,103.6 kg |
| **RING X TOTAL** | | | | **634,940.1 kg (634.9 t)** |
| GR1_SEGMENT_Y | 10 | pure gold 19,320 | 53,696.9 kg | 536,969 kg |
| GR2_SPLICE_KIT_Y | 10 | steel 7,850 (DEFAULT mat.) | 2,417.4 kg | 24,174 kg |
| GR3_TRACK_STRIP_FULL_Y | 1 | hardened steel 7,850 | 803.8 kg | 803.8 kg |
| GR4_BALL_COMPLEMENT_Y | 1 (354 balls) | Si₃N₄ 3,200 | 1,024.9 kg | 1,024.9 kg |
| B4_CRYSTAL_MOUNT (referenced) | 10 | brass basis (prior pkg) | 110.36 kg | 1,103.6 kg |
| **RING Y TOTAL** | | | | **564,075.7 kg (564.1 t)** |
| **SUBSYSTEM 1 TOTAL (both rings)** | | | | **1,199,015.8 kg (1,199.0 t)** |

Mass note (honest): these are the hollow-section CAD masses. They are **not**
the record's gyro-basis ring totals (X 2,160.0 t / Y 1,807.1 t, which were
sized as solid composite torus bodies at 1,600 kg/m³ plus pads/crystals/hub
allowance), nor part of the 3,504.3 t known-mass record — the hollow ribbed
construction of the 2026-12-16 lighter ruling replaces the solid body, so a
lower structural mass is expected. Reconciling the CAD mass into the master
ledger is the coordinator's/Brian's call; nothing in the record was overwritten.

## Files

- `src/` — params.py, parts.py, build_all.py, drawings.py, renders.py, verify.py
- `step/` + `stl/` — GR1_SEGMENT_X/Y, GR2_SPLICE_KIT_X/Y,
  GR3_TRACK_STRIP_FULL_X/Y, GR4_BALL_COMPLEMENT_X/Y, RING_X_ASSEMBLY,
  RING_Y_ASSEMBLY, GOLD_PAIR_ASSEMBLY (11 STEP + 11 STL). STEP is primary and
  exact; assembly STLs are coarse-tessellation (8 mm / 0.6 rad export
  settings to keep files usable) — use the STEP for measurement.
- `drawings/` — 7 sheets, SVG + PDF: GR1 segment X/Y, GR2 splice kit X/Y,
  GR3/GR4 strip+balls X/Y, gold pair assembly. (DXF not produced: the
  toolchain's SVG→PDF path was used, as in the prior package; no DXF
  exporter was available in it.)
- `renders/` — 7 eye-checked PNGs. Pair render shows both perpendicular
  rings; segment render shows the hollow arc segment; splice-kit stacks
  verified numerically (render facets make small stacks look detached —
  centre check: 264/264 solids inside the joint box).
- `build_results.json`, `verification.json`, `VERIFICATION_GOLD_RINGS.txt`.

## Defaults register — every size NOT pinned by the record (nothing hidden)

1. Band axial width 2000 mm (half 1000) — inside the ±1324 envelope; record
   pins only the tube radius.
2. Skin thickness 20 mm; side skin 20 mm (pure gold).
3. Rib thickness 15 mm; rib pitch 6° (5 internal ribs per 36° segment).
4. Weld bead size: rib-to-skin fillet a6 class (17 mm leg bars modelled);
   weld sizes for gold segment joints are not in the record.
5. Port sleeve OD 560 mm (B4 bezel family); bore Ø440 carried from B4.
6. Splice plates: thickness 25 mm, arc length 1600 mm, steel material;
   bolt pattern M24 radial ×16 + M20 axial ×36 per joint; grip = plate +
   skin. Splice design itself is not in the record (task required bolted
   splice plates; sizes are defaults).
7. Ball pitch 300 mm (inferred from B2A placement in the prior package,
   where ball Ø120 was itself a flagged default).
8. Track strip seat radius at the hollow-section bore face (see GR3 note) —
   deviates from the prior package's R20,430 placement default.
9. General tolerance ISO 2768-mK; splice torque/finish callouts not
   specified (no fabrication implied).
10. B4 mount mass carried at prior package's brass-basis 110.36 kg.

## Tests

Verification for **this subsystem only: 84/84 PASS** (see
`VERIFICATION_GOLD_RINGS.txt`). Every STEP was re-opened after export in the
build and again in verify. Parts agree within 30 mm on re-import (in-memory
compound bounds overstate curved faces — re-imported bounds are the tighter
true values, e.g. strip width exactly 80.0, ball height exactly 120.0).
Assemblies are checked against analytic extents, all matched within 15 mm:
RING_X re-imported 45,508 × 2,092 × 45,603 mm (diameter across outer skins /
axial splice extent / diameter including the 90° joint's stacks), RING_Y
39,258 × 2,092 × 39,353 mm, GOLD_PAIR 45,508 × 39,353 × 45,603 mm.

Honest status: design/CAD on paper, complete for this subsystem as scoped;
fabrication next and not started. Nothing ordered, fabricated, quoted,
posted, or filed to Drive/GitHub.
