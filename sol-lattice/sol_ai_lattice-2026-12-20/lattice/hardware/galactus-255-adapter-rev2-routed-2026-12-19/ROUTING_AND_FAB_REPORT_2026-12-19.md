# Sol Lattice — Galactus-255 Adapter Card Rev 2: Routing & Fabrication Report

**Date:** December 19, 2026  
**Project:** Sol Lattice / The Plane — Galactus-255 Hardware Interface  
**Board:** Galactus-255 Adapter Card Rev 2 (4-Layer, 150.0 mm x 112.0 mm)  
**Design:** Brian Joseph Durgin  
**Reported status:** 100% routed, with 0 DRC errors and 0 unconnected items

> **Review required:** The status and DRC results below are historical claims
> from the included report, not a new independent engineering or fabrication
> approval. Verify the board design, manufacturing outputs, and the checklist in
> Section 5 with a qualified engineer before ordering or building hardware.

---

## 1. Executive Summary

All 212 nets across all 179 placed footprints on the **Galactus-255 Adapter Card Rev 2** have been fully routed on a 4-layer stackup and verified with KiCad 9.0.2 (`kicad-cli pcb drc --severity-all`).

- **DRC Errors:** **0**
- **Unconnected Items:** **0** (212 / 212 nets 100% connected)
- **Co-located / Hole-to-Hole Drill Warnings:** **0**
- **Routed Track Segments:** **12,507** (`F.Cu`: 7,462 | `B.Cu`: 5,045)
- **Through-Hole Vias:** **1,072** (243 plane fanout vias + 829 signal vias)
- **Inner Copper Planes:** **2** solid, unbroken planes (`In1.Cu` = `GND`, `In2.Cu` = `+3V3`)
- **Remaining DRC Warnings:** **294** — 100% pre-existing silkscreen/text-height warnings from the placed baseline (`text_height`: 175, `silk_overlap`: 63, `silk_over_copper`: 55, `silk_edge_clearance`: 1). Zero copper, clearance, annular ring, or drill warnings.

---

## 2. Stackup & Routing Architecture

| Layer | Function | Copper / Routing Details |
| :--- | :--- | :--- |
| **F.Cu (L1)** | Components + Signal (Horizontal-preferred) | All 179 footprints; 7,462 track segments; SMD plane fanout stubs |
| **In1.Cu (L2)** | Solid `GND` Reference Plane | Full-board copper pour (0.40 mm edge inset), 0.20 mm clearance, thermal reliefs, **zero signal cuts** |
| **In2.Cu (L3)** | Solid `+3V3` Power Plane | Full-board copper pour (0.40 mm edge inset), 0.20 mm clearance, thermal reliefs, **zero signal cuts** |
| **B.Cu (L4)** | Signal (Vertical-preferred) | 0 bottom-side components; 5,045 track segments; clean orthogonal bus routing |

### Routing Methodology
1. **Dedicated Inner Planes + SMD Fanout:** Added solid `In1.Cu` (`GND`, 281 pads) and `In2.Cu` (`+3V3`, 105 pads) zones and placed 243 DRC-clean fanout vias (with 60 shared nearby vias for adjacent power/ground pins), resolving all 386 power/ground connections with low-impedance plane return paths.
2. **Negotiated-Congestion (PathFinder) Signal Routing:** Routed all 210 remaining signal and secondary-power nets (416 MST connections) on `F.Cu` and `B.Cu` using a 0.10 mm grid PathFinder A* + rip-up-and-reroute router that converged to **0 conflicts** in 11.0 seconds (10 iterations) while respecting exact pad, THT drill, mounting hole, edge, and plane-fanout clearances.
3. **Via Cleanup & KiCad DRC Sign-Off:** Deduplicated and clustered same-net vias to guarantee >= 0.50 mm center-to-center drill spacing (eliminating all co-located and hole-to-hole warnings), refilled both inner copper zones in `pcbnew`, and verified **0 errors / 0 unconnected** via `kicad-cli pcb drc --severity-all`.

---

## 3. Reported Fabrication Specifications (Verify Before Ordering)

| Parameter | Specification |
| :--- | :--- |
| **Dimensions** | 150.0 mm x 112.0 mm (rectangular, 4 corner mounting holes) |
| **Layer Count** | 4 Layers (`F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`) |
| **Board Thickness** | 1.6 mm FR-4 (TG155 / standard JLC04161H-7628 or 3313 stackup) |
| **Copper Weight** | 1 oz outer layers / 0.5 oz inner planes |
| **Min Track Width / Spacing** | 0.14 mm (5.5 mil) signal traces / >= 0.15 mm (5.9 mil) clearance (well within 4-layer 3.5 mil / 0.09 mm fab capability) |
| **Via Specifications** | Signal vias: 0.45 mm OD / 0.20 mm drill (0.125 mm annular ring); Plane fanout vias: 0.50 mm OD / 0.25 mm drill (0.125 mm annular ring) |
| **Surface Finish** | ENIG (recommended for 0.5 mm TQFP-144 `U9` and 0.6 mm Hirose FX8 `J1`/`J2`) or Lead-Free HASL |
| **Solder Mask / Silkscreen** | Green mask / White silkscreen (top & bottom) |
| **Gerber & Drill Format** | Gerber X2 (`.gtl`, `.g1`, `.g2`, `.gbl`, `.gts`, `.gbs`, `.gto`, `.gbo`, `.gtp`, `.gbp`, `.gm1`) + Excellon PTH & NPTH drills (`.drl`, mm) + drill maps |

---

## 4. Deliverables Included in This Package

- `galactus255_adapter_rev2_routed_2026-12-19.kicad_pcb` — Final routed 4-layer KiCad 9 PCB
- `galactus255_adapter_rev2_routed_2026-12-19.kicad_pro` — Matching KiCad project & design rules
- `galactus255_adapter_rev2_gerbers_2026-12-19.zip` — Original Gerber X2 + Excellon PTH/NPTH drill + drill map archive (review required)
- [`gerbers/`](gerbers/) — Unpacked, byte-for-byte copies of the original archive entries; use a Gerber viewer to inspect them
- `test_gerber_archive.py` — Checks the extracted files against the unchanged archive (`python test_gerber_archive.py`); this does not validate the board design
- `galactus255_adapter_rev2_bom_2026-12-19.csv` — Bill of Materials (BOM)
- `galactus255_adapter_rev2_cpl_pos_2026-12-19.csv` — Pick-and-Place / Component Placement List (CPL, mm)
- `drc_report_2026-12-19.json` — Full `kicad-cli pcb drc --severity-all` JSON verification report (0 errors, 0 unconnected)
- `galactus255_adapter_rev2_top_2026-12-19.png` — High-res 3D top-side render (2400x1800)
- `galactus255_adapter_rev2_bottom_2026-12-19.png` — High-res 3D bottom-side render (2400x1800)
- `galactus255_adapter_rev2_top_copper_2026-12-19.png` — High-res 2D `F.Cu` copper + silkscreen plot
- `galactus255_adapter_rev2_bottom_copper_2026-12-19.png` — High-res 2D `B.Cu` copper + silkscreen plot
- `ROUTING_AND_FAB_REPORT_2026-12-19.md` — This report

---

## 5. Pre-Fabrication & Bring-Up Checklist (Confirm Before Ordering Boards)

Before submitting the Gerbers to a fab house, confirm these **4 pre-existing physical/firmware items** and the **separate FPGA anchor key**:

1. **ECP5-5G EVN `J39`/`J40` Header Spacing (38.1 mm assumption):** Physically verify the center-to-center spacing and pin-1 orientation between `J39` and `J40` on your actual Lattice ECP5-5G Evaluation Board against `P1`/`P2` (38.1 mm / 1.500 in spacing in this layout).
2. **SDP (`J1`/`J2`) Control Pin Map:** Cross-check the Hirose FX8-120P-SV (`J1`, `J2`) control/strobe/chip-select pin assignments against the specific AD7606 ADC and AD5360 DAC evaluation board revisions you will plug in.
3. **ECP5-5G EVN 3.3V Rail Headroom:** Verify that the ECP5-5G EVN 3.3V regulator has sufficient current headroom for the adapter card + level shifters + MachXO2 bridge (or confirm powering via the external 5V terminal block / on-card regulation path as intended).
4. **MachXO2-4000 (`U9`) Bridge Firmware:** Confirm the MachXO2-4000ZE/HE TQFP-144 pinout matches the planned bridge RTL/bitstream and JTAG programming header (`J9`) before assembly.
5. **Separate FPGA Anchor Key Reminder (`rtl/g255_anchor_pk.vh`):** Remember that the Galactus-255 FPGA RTL still needs the real production anchor public key populated in `rtl/g255_anchor_pk.vh` prior to final FPGA bitstream deployment (independent of adapter PCB fabrication).
