# CONSOLIDATED DEFAULTS REGISTER — FULL CAD (2026-12-20)
Every size NOT pinned by Brian's record, in one place. Nothing hidden:
each entry is a stated engineering default Brian can rule on. Full detail
in each subsystem report/register.

---
## From 02_copper_z_ring/DEFAULTS_REGISTER_Z.md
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

---
## From 03_brass_spine/DEFAULTS_REGISTER_03.md
# Subsystem 03 — Defaults register (stated defaults, Brian may rule)

Everything not listed here is of record (cited in the report). Each default
was chosen to reproduce a record number where one exists.

| # | Default | Value | Basis |
|---|---|---|---|
| D03-1 | Longeron tube section | OD 280 × ID 230.8 (wall 24.6) | Sized so area = 19,730 mm² record area exactly |
| D03-2 | Longeron octagon circumradius | 860 mm | 860 + OD/2 140 = 1,000 mm envelope half-thickness of record |
| D03-3 | Diagonal pattern | 1 per face per bay, Warren zig-zag alternating | Record fixes count only via 256 nodes / Ø180 / loads |
| D03-4 | Diagonal wall | 8 mm (ID 164) | Tube stress 111.6 MPa < HAZ 140 at record load |
| D03-5 | Face strut | Ø120 × 8, a8 beads | No record size; station hoop completing the lattice faces |
| D03-6 | Node hub block | Octagon AF340 × 200 long, bore Ø284 | Node geometry around B1; record priced gusset only (16.0 kg/node) |
| D03-7 | Fillet bead model | Cone shell, leg 17 → throat 12.0 (a12) | Matches record throat area 4,798 mm² on Ø180 |
| D03-8 | Splice detailing | Half-shell sleeves t16 × 600, ears, 8× M20 stacks | Record joint is the full-pen butt weld (1.43×); sleeves are the bolted fitting the task required |
| D03-9 | Splice spacing | 1 per longeron line per 4 bays (64 total) | No record spacing |
| D03-10 | S7 pole fitting size | Base 1600×1600×50, boss Ø640×120 | Flange Ø900 / PCD Ø720 / M24 are B3 interface of record; base is default |
| D03-11 | S8 copper interface type | Pad + 300×300 radial arm + contact pad, 4× M20 | Record fixes only the gap (0.555 nominal / 0.429 worst); arm shimmed at fit |
| D03-12 | Brass ring plane | XZ plane (axis Y); S7 at ±Z stations, S8 at ±X stations | Brass passes both Z poles (carries gold-pair hubs of record) |
| D03-13 | General tolerance / finish | ISO 2768-mK, break edges 0.5 | Same convention as CAD solids package |

---
## From 07_bus_cells/DEFAULTS_REGISTER_07.md
# Subsystem 07 — Defaults register (stated defaults, NOT of record — Brian may rule)

Everything below is an engineering default chosen to build the CAD where the record is
silent. Each entry is flagged (DEFAULT D7-xx) on the drawings and in the report.

| ID | Default | Value / choice |
|---|---|---|
| D7-01 | Copper bus design current density | 3.0 A/mm² (forced-cooled laminated bus practice) |
| D7-02 | Lamina geometry | 6 laminae 260 × 60 mm, 3 mm inter-lamina gaps, steel clamp channels at 3 stations, 4× M16 stacks per channel |
| D7-03 | Bar run / segment layout | 3,000 mm standalone run; assembly = 1,400 + centre joint + 1,400 per polarity; roll-up pitch 4,600 mm |
| D7-04 | Cell enclosure | 3,400 × 1,300 × 926 mm outer; walls/floor t12, lid t14, flange 90 × 16; gasket EPDM-type rubber; arc vent Ø400 duct, rupture disc Ø392 × 4 scored cross; 26× M16 lid stacks |
| D7-05 | Standoff insulator | Height 240 mm, glass-epoxy (2,200 kg/m³), core Ø68, 3 sheds Ø172, base Ø116, steel saddle 320 × 360 × 25, M20 stud, 4× M16 saddle stacks |
| D7-06 | Dump resistor build | 30 stainless plates 1,500 × 1,000 × 8 at 45 pitch; 3 tie rods + epoxy spacers; serpentine copper straps; 20-tap terminal plates (2 rows × 10, Ø26); vented steel guard panels; stainless cp 500 J/(kg·K) for the ΔT check |
| D7-07 | Breaker interface | 6 parallel bottles per segment, bottle Ø184 × 560 epoxy shell, 3 shed rings each, Cu terminals 130 × 130 × 45, push rods Ø32, common drive shaft Ø44, spring housing; interrupter internals not modelled — interface geometry only |
| D7-08 | **Control unit (FLAGGED)** | Enclosure 600 × 180 × 400 aluminium + board outline 520 × 320 × 3 + connector faces (2× Ø56 circular, 3× 120 × 60 rectangular) + mounting feet. Stated-default detail only; no components modelled; **not of record** |
| D7-09 | Contact / fastener practice | Contact faces silver plate 5 µm; bolt torques to VDI 2230 practice; general tolerance ISO 2768-mK; break edges 0.5 max |
| D7-10 | Materials & densities | Copper 8,960; steel 7,850; stainless 7,900; aluminium 2,700; epoxy 2,200; rubber 1,200; PCB 2,000 kg/m³ |

Of record (not defaults): 10 kV bus; total current 5,403.3 kA; N = 20 segments, one per
crystal feed; stored energy 246.24–311.86 MJ; fault clear 1 ms; dump R = 1.851 mΩ,
τ 9.11–11.54 ms; sealed segmented arc containment, vented outward; per-segment fault
event 66.35–69.63 MJ; total fault energy at 1 ms 300.27–365.89 MJ; dump peak 54.03 GW.

---
## 01 Gold rings (from REPORT_GOLD_RINGS.md)
Band axial width 2000; skins t20; ribs t15 @ 6°; weld a6; sleeve OD560;
splice plates t25 x 1600 arc, steel; ball pitch 300 (inferred from B2A);
strip seat at hollow-section bore face (deviates from prior pkg R20,430
default — flagged in clearance check); ISO 2768-mK.

## 04 Core + hubs (from REPORT_CORE_HUBS_2026-12-20.md)
Shell wall 250 + steel material; all port sizes/PCDs/bolt counts; shaft
length; seal dimensions + interference fit; adapter/ring-flange sizes.

## 05 Gear train (from REPORT_GEAR_TRAIN_2026-12-20.md)
Stage A-C module 10; face widths 50/60/70; bores/keyways; bearing sizes and
ball counts; wheel hubs/pockets; housing envelope/wall/cover/M16 pattern;
end-cap, seal, input-stub dimensions; ISO 2768-mK. DXF not produced
(toolchain limit, flagged in report).

## 06 Facets (from REPORT_06_FACETS_2026-12-20.md)
Mount unit mass KEPT PARAMETRIC 5-50 kg of record (modelled units 25.99 /
33.18 kg land inside it — consistency check only); laminate 3/4/3 split;
mount inset 400; base standoff 250; M48 x pitch-12 adjuster sizing; seal
groove/cord, clamp/splice sizes.

## 08 Wobbler + cradle (from REPORT_08_WOBBLER_CRADLE.md)
All wobbler internal dims; 5:1 slew stage inside the 3000:1 total; saddle
R1350; load cell dia320x220; beam 800x800 w40; ring centre height 24,000;
ISO 2768-mK.

## Record tensions flagged for Brian (not silently resolved)
1. Copper Z diameter: brief said 36.61 m class; record = dia25.00 m (36.61
   is Gold Y). Built to record; parametric re-run available.
2. Gold Y diameter: brief said 42.86 class for both rings; record Y =
   dia36.61 m. Built to record.
3. Bearings on Z: older text says gold-only; 002 bench ruling says X/Y/Z.
   Built per bench ruling (Z3/Z4 delete cleanly if Brian rules gold-only).
4. CAD mass total 5,303.7 t vs record 3,504.3 t — see consolidated report.
