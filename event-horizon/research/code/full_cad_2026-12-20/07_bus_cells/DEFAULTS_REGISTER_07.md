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
