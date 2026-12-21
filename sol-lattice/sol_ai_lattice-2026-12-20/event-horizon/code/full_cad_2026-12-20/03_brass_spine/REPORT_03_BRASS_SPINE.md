# Subsystem 03 — Brass Spine, 32 bays, full CAD (paper/CAD only)

Brian's standard (2026-12-20): highest-end CAD, build-the-part-from-the-file —
every line, every joint, every thing drawn and dimensioned; no placeholder
boxes; fasteners as full washer/head/shank/washer/nut stacks; welds as modelled
beads with sizes + symbols on the drawings. Nothing ordered, fabricated or
quoted. Negative-energy source untouched, stays OPEN.

Toolchain reused from `EVENT_HORIZON_CAD_SOLIDS_2026-12-20/` (CadQuery 2.8.0,
same params, same bolt-stack builder, same drawing/render style).
**B1 node gusset bracket (×256, of record) is imported unchanged and
referenced — not remodelled** (`S3B_B1_NODE_GUSSET_REF.step` is a re-export of
the record solid for this package's assemblies).

Built on the 2026-12-17 node/weld package of record
(`EVENT_HORIZON_ALL_THREE_2026-12-17`): 256 nodes, diagonal 12 mm fillet,
throat 4,798 mm², design 0.483 MN, stress 101 MPa, margin **1.39×**; longeron
full-pen butt 98 MPa, margin **1.43×**; Miner fatigue sum **0.0005**; longeron
buckling margin 1.96× and diagonal margin 1.74× (2026-12-17 everything-else
sheet); 32-bay paper requirement; brass envelope R14.955 m ± 1.00 m.

## Geometry of the lattice (from the record + stated defaults)

- Ring centreline R14,955 mm (Ø29.91 m), circumference 93,963.6 mm ÷ 32 bays
  = **bay pitch 2,936.36 mm arc** (record C1 used 2,936).
- 8 longeron lines on an octagon of circumradius 860 mm around the centreline;
  longeron OD 280 → outer face exactly at the ±1,000 mm envelope of record.
  32 stations × 8 = **256 nodes of record**.
- Longeron section OD 280 × ID 230.8 (wall 24.6): area **19,730 mm² — the
  record section area exactly**, so the record splice stress/margins reproduce
  (98 MPa, 1.43×).
- Diagonals Ø180 **of record**, one per lattice face per bay, Warren zig-zag;
  face struts at every station join adjacent longerons.

## Parts (unique, each with STEP + STL + parametric source + drawing)

| Part | Content | Mass (brass) |
|---|---|---|
| S1_LONGERON_SEGMENT | hollow chord segment, OD280×ID230.8, chord 3,101.1 (outer line; chords vary by line radius) | 520.1 kg (outer line) |
| S2_DIAGONAL | Ø180×8 tube, L≈3,009, **a12 fillet bead solids at both ends** | 117.0 kg |
| S2B_FACE_STRUT | Ø120×8 tube, L 659.2, a8 beads | 16.2 kg |
| S3_NODE_HUB | octagonal sleeve AF340×200, bore Ø284 over longeron, a12 beads both faces | 57.5 kg |
| S3B_B1_NODE_GUSSET_REF | **B1 of record, imported unchanged** (plate 400×400×12, boss, ribs, beads, 8× M20 stacks) | 25.0 kg |
| S5_LONGERON_SPLICE | full-pen butt groove weld + bead collar (record joint), 2 half-shell sleeves t16, ears, **8× M20 full stacks** | 238.6 kg (97.7 kg net of longeron stubs) |
| S7_POLE_HUB_FITTING | base 1600×1600×50, boss Ø640, flange Ø900 PCD Ø720 matching B3 of record, 4 ribs, **8× M24 full stacks** | 1,663.2 kg |
| S8_COPPER_INTERFACE | pad 700×700×50, radial arm 300×300×430 across the 0.555 m nominal brass–copper gap, contact pad, **4× M20 full stacks** | 632.2 kg |

Subassemblies:
- **SUBASSY_ONE_BAY** — bay 0 complete: 8 longerons, 8 diagonals + beads,
  8 face struts, 8 node hubs, 8× B1, 1× S5 splice.
- **SUBASSY_NODE_JOINT** — S3 hub + B1 mounted on its outer face.
- **SUBASSY_FULL_SPINE_32_BAYS** — all 32 bays from the same generator
  (`build_bay(k)`): 256 longeron segments, 256 diagonals + 512 a12 beads,
  256 face struts, 256 node hubs, 2× S7 pole fittings — 1,538 solids,
  STEP 32.5 MB. **Staged, plainly:** B1 plates/fasteners and S5 splices are
  instanced in the one-bay and node subassemblies, not repeated 256× in the
  full-spine file.

## Counts rolled up (×32 bays)

Longerons 256 · diagonals 256 · face struts 256 · node hubs 256 · B1 gussets
256 · splices 64 (1 per longeron line per 4 bays) · S7 ×2 (±Z poles) ·
S8 ×2 (±X stations) · splice bolts 512× M20 stacks · hub bolts 16× M24 stacks.

## Mass vs the 162.1 t record — delta stated plainly

| Line | kg |
|---|---|
| Longerons ×256 | 125,916.7 |
| Diagonals ×256 (incl. beads) | 28,659.9 |
| Face struts ×256 | 4,031.7 |
| Node hubs ×256 | 14,720.0 |
| B1 gussets ×256 (as built) | 6,400.0 |
| Splices ×64 (net of stubs) | 6,250.9 |
| S7 pole fittings ×2 | 3,326.4 |
| S8 copper interfaces ×2 | 1,264.4 |
| **TOTAL as modelled** | **190,570 kg = 190.57 t** |

**Delta vs record: +28.47 t (+17.6%).** Where it comes from, itemised: the
record's own core lattice — longerons + diagonals + face struts + the record
gusset allowance (256 × 16.0 kg = 4,096 kg) — closes at **162.7 t, within
0.6 t (+0.4%) of the 162.1 t record**. The remaining +27.9 t is joint hardware
the 162.1 t line never itemised: node hub blocks 14.72 t, splice sleeves/bolts
net 6.25 t, end fittings 4.59 t, and B1 content above its 16.0 kg/node
allowance (boss, ribs, fasteners) 2.30 t. No record figure was moved; the
extra mass is the price of drawing every joint for real.

## Tests — this subsystem only

**67/67 PASS** (`VERIFICATION_03_BRASS_SPINE.txt`): every STEP re-opens with
bounding box within 10 mm of build (max delta on machined parts ≤1 mm class),
all volumes > 0; record checks reproduced from the model parameters — bay
pitch 2,936.36, nodes 256, longeron area 19,738 mm² (record 19,730, 0.04%),
splice stress 97.9 MPa / margin 1.43×, weld throat 4,798 mm² / stress
100.7 MPa / margin 1.39×, diagonal tube stress 111.6 MPa < HAZ 140, envelope
860 + 140 = 1,000 mm; 8 drawing sheets SVG+PDF, 2 DXF (GA + S1), 12 renders
eye-checked (one-bay, splice, node joint, full ring inspected visually).

## Files

`step/` + `stl/` (8 parts + 3 subassemblies), `src/` (spine_params,
spine_parts, build_spine with the bay generator, spine_drawings,
spine_renders, verify_spine), `drawings/` (8 sheets SVG+PDF, DXF for GA and
S1), `renders/` (12 PNG), `build_results.json`, `verification.json`.
Not filed to Drive or GitHub.
