# KiCad package — status, plainly

## What existed before this audit

- A112 (2026-12-14): schematic-label and placement design input.
  Manifest sizes — schematic 2,488 B, PCB 827 B — are placeholder
  scale, not a drawn schematic. Its own text says KiCad ERC/DRC
  and gerbers were not run.
- Adapter Rev2 (2026-12-15): real routed KiCad PCB, gerbers,
  assembly BOM, CPL, DRC 0 unconnected / 0 clearance violations,
  294 silkscreen warnings. **No schematic exists**, so ERC cannot
  run; the netlist is the electrical source. That gap stands.

## Built now: `kicad/`

- `gateway_interconnect.kicad_sch` — KiCad 8 schematic file with
  a net label for every non-NC signal in `pinout.csv` (77 nets),
  title block carrying the paper-only and 3.3 V warnings.
- `gateway_interconnect.net` — structured netlist, same 77 nets.
- `gateway_interconnect.kicad_pcb` — 160 x 100 mm 4-layer outline
  (F.Cu / In1.Cu / In2.Cu / B.Cu, matching the adapter stackup
  ruling), connector zones, net declarations, silk warnings.
  **No routing. No gerbers.**
- `ERC_DRC_STATUS.txt` — ERC/DRC not run, because KiCad is not
  installed in this environment. Claiming otherwise would be false.

## Builder gates before any fabrication (Brian's word required)

1. Open in KiCad, complete symbols and footprints, assign every
   net, run ERC to zero errors.
2. Place, route, run DRC to zero unconnected / zero clearance.
3. Verify ULX3S J1/J2 orientation and the J2 5 V pins, NUCLEO
   header positions and solder bridges, SE050 carrier pin 1.
4. Confirm 3.3 V rail jumper / supply selection on every board.
5. Only then generate gerbers — and ordering still needs Brian's
   explicit word, quote total shown first. None of that happened here.
