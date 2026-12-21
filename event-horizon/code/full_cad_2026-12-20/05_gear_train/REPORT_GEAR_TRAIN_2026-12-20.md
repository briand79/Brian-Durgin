# Subsystem 5 of 8 — Gear Train 3000:1, every stage, full CAD (paper/CAD only)

Brian's CAD standard (2026-12-20): build-the-part-from-the-file detail — every
line, joint and tooth drawn and dimensioned, no placeholder boxes. Negative-energy
source untouched, stays OPEN. Nothing ordered, fabricated, quoted, filed to
Drive/GitHub, or posted.

Toolchain: CadQuery 2.8.0 parametric Python (src/), same involute generator and
conventions as the existing pinion package
(`EVENT_HORIZON_CAD_SOLIDS_2026-12-20/`). Every part: STEP + STL + source.
Verification: **55/55 PASS, this subsystem only** (VERIFICATION_GEAR_TRAIN.txt).

## Ratio — exact 3000:1, shown in full

| Stage | Pinion | Wheel / ring | Ratio | Shaft in → out (RPM) |
|---|---|---|---|---|
| A | 20T, m10, pitch Ø200 | 100T, m10, pitch Ø1000 | 100/20 = **5:1** | 1500 → 300 |
| B | 20T, m10, pitch Ø200 | 100T, m10, pitch Ø1000 | 100/20 = **5:1** | 300 → 60 |
| C | 25T, m10, pitch Ø250 | 100T, m10, pitch Ø1000 | 100/25 = **4:1** | 60 → 15 |
| Final (of record) | P-X 28T / P-Y 24T / P-Brass 20T | rings 840T / 720T / 600T | 840/28 = 720/24 = 600/20 = **30:1** | 15 → **0.50** |

**Multiplication: 5 × 5 × 4 × 30 = 3000 exactly.** Input 1500 RPM is derived:
0.50 RPM (of record) × 3000. RPM chain verified: 1500 → 300 → 60 → 15 → 0.50.

The final stage is the existing package's pinions (P-X 28T m51.02, P-Y 24T
m50.85, P-Brass 20T m49.85, face 400, bores 300/300/240) — regenerated here
from the identical record parameters with the identical involute code and
exported as `P_*_PINION_FINAL_STAGE_REF`; the originals in
`EVENT_HORIZON_CAD_SOLIDS_2026-12-20/step/` are untouched and remain of record.
In this train, shaft 3 carries all three final pinions stacked outboard of the
gearbox case (z 420 / 860 / 1300, face 400 each), on its Ø300 sections (X, Y)
and stepped Ø240 section (Brass, matching the bore of record).

## What was modelled — no placeholders

- **Gears (9):** TRUE INVOLUTE teeth computed point-by-point (20° PA, addendum
  1.00 m, dedendum 1.25 m), bores H7, DIN 6885-style keyways, hub bosses on
  wheels (+25) and final pinions (+60); 100T wheels get 6 lightening pockets
  clear of hub and rim.
- **Shafts (4):** stepped — input stub Ø70 (shaft 0), bearing shoulders,
  Ø+24 collars, parallel keys at every gear station, retaining-ring grooves
  past every gear. Shaft 3 is stepped Ø300 → Ø240 → Ø220 for the Brass pinion.
- **Bearings (4 sizes × 2 per shaft = 8 in the train):** modelled inner race,
  outer race, race grooves cut in both races, loose balls (9/10/12/14 per
  size, Ø21.6/34.2/50.4/64.8) and 2 cage rings — not a ring labelled "bearing".
- **Housing:** cast-iron case 1880×1880×500, wall 35, cavity, back-wall
  bearing bores at all four shaft positions — exported FULL and SECTIONED
  (quarter wedge removed); cover plate 30 + bearing bosses, sectioned
  inspection cutout; blind-seat end cap; lip seals at input Ø80 and output
  Ø300 (ring + lip cone modelled); cover fasteners = 12× M16 full stacks
  (shank, washer, hex head, washer, hex nut).
- **Mesh/assembly:** shaft centres placed at exactly the pitch-radii sums
  (A 600, B 600, C 625 mm — verified); wheels phased half a pitch for mesh.
  Subassembly STEP: 25 solids, bbox 2030×2005×2040 mm.

## Parts, materials, masses

| Group | Mass |
|---|---|
| Stage A–C gears (6, steel) | 1,041.6 kg |
| Final pinions (3, steel) | 10,413.2 kg |
| Shafts 0–3 (steel) | 1,167.7 kg |
| Bearings ×8 (bearing steel) | 129.0 kg |
| Housing set (sectioned case 1,381.9 + cover 596.2 + end cap 7.5 + seals 24.1 + M16 set 2.6; cast iron / steel) | 2,012.3 kg |
| **Total installed train** | **14,763.8 kg** |

Per-part volumes/bboxes: build_results.json. The unsectioned case
(HOUSING_CASE_FULL, 1,695.2 kg) is an alternative export, not additive.

## Tests — this subsystem only (55/55 PASS)

Ratio product A·B·C = 100 and total = 3000; all three final ratios = 30;
RPM chain 1500/300/60/15/0.50; centre distances 600/600/625 mm match shaft
spacing; pitch = module × teeth and tip > pitch > root for all 9 gears;
bearing ball counts/diameters; **every STEP re-opened with bounding box
matching the build record (≤2 mm)**, including the subassembly.

## Eye-check note (honest)

Individual renders were eye-checked and are clean: S1 wheel (involute teeth,
hub, pockets), D120 bearing (both races + balls in the groove visible), gears,
shafts, housings. The two full-assembly renders use the matplotlib painter's
sort carried over from the existing package and look tangled where parts
overlap — that is a render-sort artefact, not geometry: STL vertex bounds and
STEP re-open checks all pass (55/55). RENDER_GEAR_TRAIN_OPEN_NO_HOUSING.png
(gears/shafts/bearings only, no case) is the readable assembly view.

## Defaults register — NOT in the record, flagged for Brian's ruling

Stage A–C module 10; face widths 50/60/70; gear bores 80/120/200/300 and
keyways (22×9, 32×11, 50×19, 70×18); shaft diameters 80/120/200 (shaft 3 Ø300
follows the final-pinion bore of record); bearing sizes (140×33, 215×40,
340×55, 480×70) and ball counts; wheel hub +25 and 6 lightening pockets;
housing envelope 1880×1880×500, wall 35, cover 30, M16×12 perimeter pattern;
end-cap and lip-seal dimensions; input stub Ø70; general tolerance
ISO 2768-mK; finishes Ra 0.8 flanks / 1.6 bores / 3.2 general. Of record and
NOT defaults: total 3000:1, final stage 30:1 with its modules/teeth/bores,
output 0.50 RPM, face 400 on final pinions.

## Files

step/ (24 part STEPs + GEAR_TRAIN_SUBASSEMBLY.step), stl/ (same +
GEAR_TRAIN_OPEN_NO_HOUSING.stl, render-only), src/ (params_gt, build_gear_train,
assembly_gt, open_train_stl, drawings_gt, renders_gt, verify_gt), drawings/
(16 sheets, SVG + PDF; DXF not produced — the toolchain's SVG→PDF path
(cairosvg) has no DXF writer), renders/ (26 PNG), build_results.json,
assembly_results.json, verification.json, VERIFICATION_GEAR_TRAIN.txt.

Honest status: design and CAD held and complete on paper; fabrication next
and not started.
