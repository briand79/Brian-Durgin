# Gateway board audit package — 2026-12-19

Brian Joseph Durgin — design, laws, architecture and rulings.
Implementation under his orders, open source under his name.
Hardware CERN-OHL-S v2 · Documents CC BY 4.0 · Code MIT.

Board set of record: Radiona ULX3S LFE5U-85F + ST NUCLEO-H753ZI +
NXP SE050 + Nitrokey + WireGuard hub-spoke. Paper/simulation only.
Nothing ordered, manufactured, flashed or deployed. Keys USER_SUPPLY.

- `01_AUDIT_HAVE_VS_MISSING.md` — named contents have vs missing,
  three-board separation, corrections, honest holes.
- `02_PINOUT_AND_CONNECTORS.md` + `pinout.csv` — 84-row pinout.
- `BOM.csv` — 19 lines, no prices, supply state per line.
- `04_POWER_THERMAL.md` + `power_thermal.py` — dev-set budget.
- `05_KICAD_PACKAGE.md` + `kicad/` — interconnect schematic,
  netlist, PCB outline; ERC/DRC not run, stated plainly.
- `06_FIRMWARE_DRIVERS.md` + `firmware/stm32h753/` — register
  drivers, SE050 transport, fail-closed supervisor gate, host tests.
- `07_WIREGUARD.md` + `wireguard/` — hub/peer config generator,
  subnet conflict flagged for Brian's ruling.
- `08_TESTS.md` + `tests/` + `run_tests.sh` — run everything.
- `09_BRINGUP_CHECKLIST.md` — gated order of work.
- `CHEAT_SHEET_GATEWAY_BOARD_2026-12-19.png/.md` — one-page sheet.
- `MANIFEST.json` — SHA-256 of every file in this package.

Honest status: software, formulas, design and simulation held and
complete for this stage. Fabrication, flashing, hardware-born
keys, real nodes, deployment and outside audit are next.
