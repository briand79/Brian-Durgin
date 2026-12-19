# Paper build package — 2026-12-19, Brian Durgin

Paper only. Nothing ordered, quoted, flashed, wired, or deployed.

## Contents
- Gerbers: 13 files, Galactus adapter Rev2, 150.1 x 112.1 mm, 4-layer (F.Cu/In1/In2/B.Cu, mask, paste, silk, Edge.Cuts, job file), generated KiCad 9.0.9 on 2026-12-15, on file.
- Drill: galactus_adapter_rev2_routed.drl.
- Pick-and-place: PNP_CPL_PLACEMENT.csv, 170 placements, fitted count 170 matches.
- BOM: adapter assembly 41 lines exact MPNs (U9 LCMXO2-4000HC-4TG144C, SN74LVC8T245PW x7, TPD4E05U06DQAR x16, Hirose FX8-120P-SV1(91) x2, passives), system BOM 19 lines. No prices anywhere.
- Assembly/wiring/cabinet: docs/ASSEMBLY_WIRING_CABINET.md plus PINOUT.csv.
- Bitstream: sol_lattice_255_ulx3s_25mhz.bit SHA256 6a3c841dc7b856c7b369a6230df606491e247ac38201dd3e56f73f546f6f71f1. STM32 firmware source included, all hashed in SHA256SUMS.
- Provisioning runbook: hardware-born keys USER_SUPPLY, quorum 7-of-11, WireGuard 10.99.0.0/16, VLANs, certs Acts 1-255.
- Bring-up: 15 steps, pass/fail each, stop at first fail.
- MB1364 sign-off sheet: fill by hand, gates quotes/assembly/flash.

## KiCad ERC/DRC — honest
- KiCad 7.0.11 installed in this environment during this build. Its CLI has no ERC/DRC command (that arrived in KiCad 8), and it cannot parse the KiCad 9 board file (unknown token generator_version). So fresh ERC/DRC and fresh gerber export could not run here.
- DRC of record on file: KiCad 9.0.9, 2026-12-15, 0 unconnected, 0 errors, 294 warnings all silkscreen (175 text height, 63 silk overlap, 55 silk over copper, 1 silk edge).
- ERC cannot run: adapter has no schematic, netlist is electrical source. Gateway interconnect schematic/netlist included. That gap stands until symbols/footprints are completed in KiCad 9.
- Gerbers in package are the KiCad 9 exports on file, verified by layer set, job file size 150.1x112.1, drill present, PnP/fitted counts matching.

## Tests
PAPER_BUILD_PASS gerbers=13 pnp=170 bom_lines=41 fitted=170 drc_warnings=294. SHA256SUMS verified by verify_package.py.

## Next
Boards in hand on Brian word, MB1364 sign-off, follow bring-up sheet. Fabrication, hardware-born keys, real nodes, deployment, audit next. SOC 2 not compliant.
