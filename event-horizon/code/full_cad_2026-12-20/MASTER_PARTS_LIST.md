# EVENT HORIZON 002 — MASTER PARTS LIST (FULL CAD, 2026-12-20)

Every part modelled at Brian's full-detail standard: every line, every joint,
fasteners as full washer/head/shank/nut stacks, welds as modelled beads,
true involute gear teeth, seals as modelled rings. STEP + STL + parametric
CadQuery source + dimensioned drawings per part in the subsystem folders.
Prior package parts (B1–B4, C1–C3, P-X/P-Y/P-Brass) are included by
reference where a subsystem uses them — not remodelled, not double-counted.

## 01 Gold rings X & Y — 1,199.0 t
| Part | Count | Material | Mass |
|---|---|---|---|
| GR1 hollow ribbed segment X | 10 | gold | 60,749.8 kg ea |
| GR1 hollow ribbed segment Y | 10 | gold | 53,696.9 kg ea |
| GR2 splice kit (52 full stacks) | 20 | steel/gold | 2,417.4 kg ea |
| GR3 track strip annulus X / Y | 1+1 | hardened steel | 951.7 / 803.8 kg |
| GR4 bearing balls X / Y (Ø120 Si3N4) | 419 / 354 | Si3N4 | 1,213.1 / 1,024.9 kg per ring |
| B4 crystal mount (prior pkg, placed) | 20 | per prior pkg | 1,103.6 kg per ring |
Ring X 634.9 t · Ring Y 564.1 t. NOTE: hollow-section CAD masses differ from
the record's solid-torus gyro-basis totals (X 2,160 t / Y 1,807.1 t) — NOT
folded into the record total; Brian's call (see consolidated report).

## 02 Copper Z ring — 431.7 t
| Part | Count | Mass ea |
|---|---|---|
| Z1 conductor segment (composite/Cu/Ag layered) | 24 | 16,383.0 kg |
| Z2 segment splice joint | 24 | 1,539.3 kg |
| Z3 track strip segment | 124 | 4.7 kg |
| Z4 bearing clip + Si3N4 balls | 24 | 6.8 kg |
| Z5 wobbler flange | 1 | 845.6 kg |
Built at the record diameter Ø25.00 m (centreline R12,500) — the tasking
brief's "Ø36.61 m class" is the Gold Y diameter; flagged in the subsystem
report, parametric one-line re-run if Brian rules otherwise.

## 03 Brass spine (32 bays) — 190.57 t
256 longerons · 256 diagonals · 256 face struts · 256 node hubs · 256 B1
brackets (prior pkg, by reference) · 64 splices (512 M20 stacks) · S7 pole
fittings ×2 · S8 copper fittings ×2. Record core lattice closes at 162.7 t
vs 162.1 t record; +27.9 t is joint hardware the record line never itemised
(itemised in the subsystem report).

## 04 Proton core + polar hubs — 3,174.3 t installed
D1 core shell Ø22,900 hollow (wall 250 DEFAULT) 3,165,653 kg · D2 fuel port
85.1 kg · D3 exhaust port 212.2 kg · D4 feedthroughs ×4, 11.7 kg ea · D5 hub
shafts ×2, 2,249.3 kg ea · D6 C-seals · D7 seal housings ×2, 230.3 kg ea ·
D8 spine adapters ×2, 758.6 kg ea · D9 ring flanges ×2, 693.4 kg ea · B3 hub
bracket (prior pkg) by reference. Record's 5,030.3 t core line is a
mean-density estimate incl. internals — non-conflicting, noted in report.

## 05 Gear train 3000:1 — 14.76 t
Stages 5:1 × 5:1 × 4:1 × 30:1 (final of record) = 3000:1 exactly;
1500 → 300 → 60 → 15 → 0.50 RPM. 9 true-involute gears (final pinions from
prior pkg by reference/regenerated identical), 4 shafts, 8 modelled bearings
(races + balls + cages), sectioned housing set. Total 14,763.8 kg.

## 06 Facets ×20 — fleet 38.05 t
Per facet: F1 plate (10×10 m × 10 mm carbon laminate) · F2 edge seal · F3
graded adjusters ×8 (EDGE 714.7 mm / CORNER 1,189.2 mm) · F6 seam clamps ×8 ·
F7 corner splices ×4 · 120 fastener stacks. Per facet 1,902.7 kg. Plate fleet
31.707 t vs 32.0 t record (−0.9%, groove/holes/chamfers). Mount fleet 4.73 t,
inside the record parametric 0.8–8.0 t.

## 07 Bus + fault cells — fleet 177.5 t
Per segment (×20): laminated bar set (6 Cu laminae 260×60, 93,600 mm²,
270.165 kA/segment), 2 joint kits, 4 lugs, 8 insulators, 1 breaker interface,
1 sealed cell. Segment 8,618.2 kg. Dump resistor (1.851 mΩ of record) 5,117.2
kg ×1. Fleet at full fastener detail 177,482 kg. Control unit modelled as
enclosure + board outline + connector faces, FLAGGED default D7-08 — no box
labelled "controller" anywhere in the package.

## 08 Wobbler + cradle
Wobbler (engine-side): W1 slew bearing 14,633.6 kg · W2 table+drive 25,128.0
kg · W3 yoke/housing 31,148.3 kg · W3A tilt bearings 2,458.8 kg · W4 copper-Z
flange 5,007.9 kg → subassembly 77.8 t.
Cradle (GROUND SUPPORT — beside the engine total, never inside it):
1,055.6 t; 48 m frame, 48 saddle stations (16/ring × X/Y/Copper), 48 modelled
load cells, never two-point support.

## Prior package (EVENT_HORIZON_CAD_SOLIDS_2026-12-20) — by reference
B1 node gusset (in spine counts) · B2/B2A track strip + balls (in gold/copper
counts) · B3 hub bracket (in core) · B4 crystal mount (in gold) · C1/C2/C3
cables 65.3 / 80.6 / 45.1 kg · pinions (in gear train).

## CAD mass roll-up vs the record
| Subsystem | CAD t |
|---|---|
| Gold rings | 1,199.0 |
| Copper Z | 431.7 |
| Brass spine | 190.6 |
| Core + hubs | 3,174.3 |
| Gear train | 14.8 |
| Facets | 38.1 |
| Bus + cells | 177.5 |
| Wobbler | 77.8 |
| **CAD total (engine)** | **5,303.7** |
| Record known total | 3,504.3 |
| **Delta** | **+1,799.4 t (+51%)** |
| Cradle (ground support, beside total) | 1,055.6 |

The record total STANDS until Brian rules. The delta is stated plainly, not
smoothed: the record total was built from parametric/mean-density lines
(core line alone is a 5,030.3 t estimate; gold gyro-basis is solid-torus),
while CAD masses are exact model volumes at the flagged defaults (core wall
250 mm default is the single biggest lever). See consolidated report §3.
