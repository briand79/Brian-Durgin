# Event Horizon — Subsystem 07: 10 kV bus + fault cells, full CAD (paper/CAD only)

Brian's standard (2026-12-20): highest-end CAD, build-the-part-from-the-file detail —
every line, every joint drawn and dimensioned; no placeholder boxes; electrical parts as
real geometry with terminals; fasteners as full stacks; insulators as modelled parts.
The one control unit is modelled as enclosure + board outline + connector faces at
stated-default detail and flagged (D7-08). Paper/CAD only: nothing ordered, fabricated
or quoted. Negative-energy source untouched, stays OPEN. Not filed to Drive/GitHub.

Toolchain: CadQuery 2.8.0 parametric Python (src/), same toolchain/conventions as the
2026-12-20 CAD solids package. Every part exports STEP (primary), STL, parametric
source, and a dimensioned drawing (SVG + PDF + DXF outline). Every STEP was re-opened
and its bounding box verified. Verification: **46/46 PASS, this subsystem only**
(VERIFICATION_07.txt).

## Record this subsystem is built on

10 kV bus; total current 5,403.3 kA; N = 20 segments, one per crystal feed (ruled
2026-12-19); stored energy 246.24–311.86 MJ; fault clearing target 1 ms (ruled);
dump resistor R = 1.851 mΩ, τ = 9.11–11.54 ms, peak dump power 54.03 GW at bus
voltage; sealed segmented arc containment, vented outward away from crystals and
core (ruled); per-segment fault event 66.35–69.63 MJ; total fault energy at 1 ms
300.27–365.89 MJ.

## Sizing arithmetic (shown in full)

- Per-segment current: I_seg = 5,403,300 A / 20 = **270,165 A (270.165 kA)**.
- Conductor area at the D7-01 design density J = 3.0 A/mm²:
  A_req = 270,165 / 3.0 = **90,055 mm²**. Chosen (D7-02): 6 copper laminae
  260 × 60 mm = **93,600 mm²** → working J = 270,165 / 93,600 = **2.886 A/mm²**.
  Stack height 6×60 + 5×3 gaps = 375 mm.
- Bar resistance (ρ_Cu = 1.72e-8 Ω·m, L = 3.0 m): R = ρL/A = **0.551 µΩ** per bar;
  positive+return loop 1.103 µΩ; loop voltage drop **0.298 V** at segment current.
- Joule loss: I²R = 270,165² × 1.103e-6 = **80.5 kW per segment pair**;
  fleet 20 × 80.5 = **1.61 MW = 0.00298 %** of the 54.033 GW ledger.
- Dump check: V = I·R = 5,403,300 × 1.851e-3 = **10,001.5 V ≈ 10 kV of record** ✓;
  peak power V·I = **54.03 GW** ✓. Implied loop inductance from τ: L = R·τ =
  **16.86–21.36 µH**.
- Per-segment fault event reproduced: stored share + full-bus feed for 1 ms
  (the faulted segment draws the whole feed, per the ruled re-run):
  246.24/20 + 54.03 = **66.34 MJ** and 311.86/20 + 54.03 = **69.62 MJ** vs record
  66.35–69.63 MJ (record rounding) ✓. Total at 1 ms: 246.24 + 54.03 = 300.27 MJ
  to 311.86 + 54.03 = 365.89 MJ ✓.
- Dump resistor thermal mass: 30 stainless plates 1,500 × 1,000 × 8 mm =
  94.8 kg each, **2,844 kg** of plate; at cp 500 J/(kg·K) the worst event
  (365.89 MJ) gives ΔT = 365.89e6 / (2,844 × 500) = **257 K** — inside a
  300 K single-shot allowance with margin.
- Breaker share: 270,165 / 6 bottles = **45.03 kA per bottle** (D7-07).
- Cell free volume from the model: internal 3,376 × 1,276 × 876 mm ≈ 3.77 m³
  less ≈ 0.56 m³ of bar pair ≈ **3.2 m³** per cell; vent/disc sizing is D7-04
  default geometry on the record's sealed, outward-vented concept.

## Parts (STEP/STL/drawing per part; masses at register densities)

| Part | Content | BBox mm | Mass kg |
|---|---|---|---|
| BUS1_SEGMENT_BAR_STACK | 6 Cu laminae 260×60, 3 clamp channels, 12× M16 stacks | 3000×323×439 | 2,571.4 |
| BUS2_JOINT_SPLICE_KIT | Contact plates 760×280×14 top/bottom (Ag face), 2 fishplates, 12× M24 stacks, bar stubs | 1040×284×452 | 966.1 |
| BUS3_STANDOFF_INSULATOR | Shed-profile body (core Ø68, 3 sheds Ø172, base Ø116), saddle, M20 stud, 4× M16 stacks | 323×360×285 | 31.0 |
| BUS4_TERMINAL_LUG | Twin palms 560×280×25, 2× Ø26 holes/palm, 8× M24 clamp stacks | 560×280×474 | 87.1 |
| BUS5_DUMP_RESISTOR | 30 stainless plates, 3 tie rods + epoxy spacers, serpentine straps, 20-tap terminal plates, vented guards | 1550×1700×1280 | 5,117.2 |
| BUS6_CELL_ENCLOSURE | Floor/walls/flange, closed gasket ring, lid + 26× M16 stacks, Ø400 vent duct + scored Ø392 rupture disc | 3728×1420×937 | 2,131.2 |
| BUS7_BREAKER_INTERFACE | 6 bottles Ø184×560 + shed rings, Cu terminals, push rods, drive shaft, spring housing, 2 main palms | 1680×560×790 | 657.0 |
| BUS8_CONTROL_UNIT | **Flagged default D7-08**: enclosure + board outline + connector faces | 600×227×400 | 60.7 |
| ASM_ONE_SEGMENT | Cell + bar pair (1400+joint+1400 per polarity) + 4 lugs + 8 insulators + breaker + control | 4940×1597×937 | 8,618.2 |
| ASM_20_SEGMENT_ROLLUP | 20 segments at 4,600 pitch + dump resistor at feed end | 95,775×1,737×1,280 | 173,988.4 (lite) |

## Fleet counts and totals

Per segment: bar runs 2 polarities (each 1,400 + joint + 1,400), joints 2, lugs 4,
insulators 8, breaker interfaces 1, control units 1, cells 1.
Fleet (×20): bar half-runs 80, joints 40, lugs 80, insulators 160, breakers 20,
control units 20, cells 20, dump resistor 1.

**Fleet mass at full fastener detail: 20 × 8,618.2 + 5,117.2 = 177,482 kg ≈ 177.5 t.**
The roll-up STEP itself (ASM_20_SEGMENT_ROLLUP) omits repeated small fastener stacks
for file size and masses 173,988 kg; the difference (3,494 kg) is exactly those
stacks, which are fully modelled in ASM_ONE_SEGMENT. The roll-up STL is a decimated
instanced visualisation mesh (src/make_rollup_stl.py); the STEP is authoritative.
Roll-up overall length 95.8 m is the CAD row layout at 4,600 pitch (D7-03), a
drawing arrangement, not a ship-layout ruling.

## Joints

J-B1 bar → clamp channel: M16 stacks ×4 per channel. J-B2 segment joint: contact
plates + fishplates, 12× M24 stacks, grip 403. J-B3 lug → bar end: 8× M24 stacks,
grip 425; external connection at 2× Ø26 palm holes. J-B4 insulator → cell floor:
saddle 4× M16 stacks; bar stack rests on saddle at 265 mm. J-B5 cell lid: 26× M16
stacks on the flange, gasket ring compressed between flange and lid. J-B6 breaker
→ segment: main palms 300×300×30 bolt to the +X end lugs (interface geometry).
J-B7 dump taps: 20 segment feeds land on the two 20-tap terminal plates.

## Files

step/ + stl/ (8 parts + 2 assemblies), drawings/ (9 sheets × SVG + PDF + DXF),
renders/ (10 PNG, eye-checked: laminae, sheds, plates, vent and breaker bottles all
read correctly; the roll-up render is a labelled crop of the first 3 segments +
dump), src/ (params_bus, parts_bus, build_all, make_rollup_stl, drawings, renders,
verify), build_results.json, verification.json, VERIFICATION_07.txt,
DEFAULTS_REGISTER_07.md.

Honest status: design, formulas and CAD held and complete on paper; fabrication
next and not started. Nothing ordered, fabricated, quoted, posted, or filed to
Drive/GitHub.
