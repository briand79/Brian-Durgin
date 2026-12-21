# Subsystem 06 — FACETS ×20, full CAD — 2026-12-20

Brian's standard: highest-end CAD, build-the-part-from-the-file detail —
every line, every joint drawn and dimensioned, no placeholder boxes.
Paper/CAD only: nothing ordered, fabricated or quoted. Negative-energy
source untouched, stays OPEN. Not filed to Drive/GitHub.
Facet mounts modelled fresh per the facet package — NOT the B4 crystal
mount (different interface).

Toolchain: CadQuery 2.8.0 (src/params.py, parts.py, build_all.py,
drawings.py, renders.py, verify.py). Every STEP re-opened and verified:
**34/34 PASS, this subsystem only** (verification.txt).

## Of record (facet package 2026-12-19)

Facet C 100 m², 10.0 m square, **flat** facet; carbon composite plate
10 mm at 1,600 kg/m³; 20 facets (10 X-ring + 10 Y-ring), 2,000 m² total;
8 mounts/facet, corners + edge midpoints; precision tolerances mount
±0.5 / flatness 0.3 / seat ±0.5 / thermal ±0.4 mm, gap σ 0.50 mm,
piston 99.7 pct 1.09 mm; bubble R 23.0 m (46 m, engine only).

## Parts (per facet)

| Part | Content — all modelled | Per facet | Mass each |
|---|---|---|---|
| F1 FACET PLATE | laminate skin 3 / core 4 / skin 3 (section on drawing), 100 mm edge close-out band, 150 corner chamfers, perimeter seal groove 26×6, 32× Ø22 mount holes | 1 | 1,585.4 kg carbon |
| F2 EDGE SEAL | silicone cord 24×12 (6 mm proud of groove), full perimeter frame | 1 | 12.5 kg |
| F3 ADJUSTER — EDGE grade | standoff **714.7 mm**: alu foot 280×280×14 + steel boss Ø130×26, 4× M20 anchor stacks, M48 rod with **modelled helical thread** (pitch 12), jam nut + travelling nut AF75, alu sleeve Ø104/92, spherical washer pair Ø96, alu top pad 320×320×16, 4× M20 top stacks | 4 | 25.99 kg |
| F3 ADJUSTER — CORNER grade | same stack, standoff **1,189.2 mm** (longer rod/sleeve) | 4 | 33.18 kg |
| F5 FASTENER STACK M20 | hex head + washer / shank / washer + hex nut, fused unit, reused at every joint | (in counts) | 0.34 kg |
| F6 SEAM CLAMP BAR | alu 1400×90×10, 3× M16 stacks — inter-facet seam joint | 8 | ~4.6 kg |
| F7 CORNER SPLICE PLATE | alu 500×500×12, chamfer 120, 8× M20 stacks — inter-facet corner joint | 4 | ~10.5 kg |

Facet-to-ring joint = F3 foot pad + its 4× M20 anchor stacks (seat
tolerance ±0.5 of record). Graded standoffs: standoff = 250 base
(DEFAULT) + R − √(R²−r²), R = 23,000 (record bubble): edge-mount
r = 4,600 → +464.7; corner-mount r = 6,505.4 → +939.2; grades differ
by 474.5 mm. (Plate-corner take-up of record: edge 0.550 m / corner
1.114 m at the plate corners themselves.)

**Stacks per facet: 120** (32 top M20 + 32 anchor M20 + 24 clamp M16 +
32 splice M20). **Per-facet total: 1,902.7 kg**
(carbon 1,585.4 / steel 177.0 / alu 127.8 / silicone 12.5).

## Fleet roll-up ×20

| Item | Count | Mass |
|---|---|---|
| Facet plates F1 | 20 | **31.707 t** |
| Edge seals F2 | 20 | 0.250 t |
| Adjusters EDGE | 80 | 2.079 t |
| Adjusters CORNER | 80 | 2.654 t |
| Seam clamp bars F6 | 160 | 0.734 t |
| Corner splices F7 | 80 | 0.630 t |
| Fastener stacks (all sizes) | 2,400 | incl. above |
| **System total** | **20 facets** | **38.05 t** |

- **Plate fleet 31.707 t vs 32.0 t record: delta −0.293 t (−0.9 %)** —
  the seal groove, 32 mount holes and corner chamfers remove material
  from the ideal 10 mm slab; the laminate itself is exactly the record
  10 mm × 100 m² × 1,600 kg/m³.
- Mount fleet 4.73 t — inside the record parametric range 0.8–8.0 t.
- System fleet 38.05 t — inside the record range 32.8–40.0 t.
- Fleet placement STEP: 20 plates + seals tangent on the X ring
  (R 21.43 m) and Y ring (R 18.305 m), 10 each; verified spans
  43.87 / 36.64 / 42.89 m.

## Defaults register (stated, NOT in the record — Brian may rule)

1. **Mount unit mass stays PARAMETRIC 5–50 kg of record.** Modelled
   units land inside it (EDGE 25.99 kg, CORNER 33.18 kg) — reported as
   a consistency check only; the record value is NOT replaced.
2. Laminate split skin 3 / core 4 / skin 3 (record fixes only the
   10 mm total and the material/density).
3. Mount inset 400 mm from plate edges (9,200 mount pitch); base
   standoff 250 mm under the bubble sagitta grade.
4. Adjuster design: M48 rod, thread pitch 12, AF75 nuts, alu sleeve
   Ø104/92, top pad 320×320×16, foot 280×280×14, M20 stacks
   (AF = 1.5 d, washer Ø = 1.8 d standard ratios), M16 clamp stacks.
5. Seal groove 26×6 at 60 inset; silicone cord 24×12.
6. Seam clamp bars and corner splice plates (sizes/counts above) as
   the inter-facet joint hardware; splice plates shared with the
   neighbouring facet in installation, supplied 4 per facet.
7. Thread ridge mass uses a 0.62 outside-core factor for the helical
   ridge/core overlap (compound, no boolean union on the thread).

## Honest status

Geometry/tolerances are computed paper CAD, not measured hardware.
Facet behaviour, real cone and mount loads are unmeasured. Nothing
ordered, quoted, fabricated, flashed, deployed or posted.
Designs and rulings are Brian's; Muse wrote the code under his orders.
