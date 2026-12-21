# Gateway board audit — have vs missing — 2026-12-19

Design, laws, architecture and rulings: Brian Joseph Durgin.
Implementation under his orders, open source under his name.
Paper / simulation only. Nothing ordered, manufactured, flashed,
purchased or deployed. Keys, endpoints and admin address: USER_SUPPLY.

## First: three different boards are on file. Do not mix them.

1. **Board set of record (A94/A95, kept A104):** Radiona ULX3S
   LFE5U-85F + ST NUCLEO-H753ZI + NXP SE050 + Nitrokey 3 /
   Nitrokey HSM 2 + plain WireGuard hub-spoke (UDP 51820).
   This audit is mainly about this set.
2. **Galactus adapter Rev2 PCB:** a routed 150.1 x 112.1 mm 4-layer
   board (U9 Lattice MachXO2 bridge, level translators, ESD arrays)
   that sits between FPGA eval headers and the token/ADC/DAC side.
   Gerbers, assembly BOM and CPL are on file (2026-12-15).
   It is **not** the ULX3S and **not** the custom gateway board.
3. **Custom gateway cabinet board:** 200 x 160 mm design in
   `GATEWAY_BOARD_PACKAGE.md` (bare STM32H753ZIT6, W25Q128 flash,
   4x MAX31865 RTD, LAN8720A PHY, TPS3823 watchdog, 3x D06D60 SSR,
   LC1D09BD contactor, redundant 24 V PSUs, 600 x 600 x 210 mm
   cabinet). Complete on paper, never laid out as a PCB.

## HAVE — named contents, verified on disk 2026-12-19

- Board of record ruling A95/A104: ULX3S kept, EVN route study only.
- ULX3S pin assignment: 38 signals on unshared J1/J2 GPIO,
  LVCMOS33, clock 25 MHz on G2, in
  `CHIP_PINS_BOARD_FIXED_2026-12-15/constraints/ulx3s_v20.lpf`.
  Shared WiFi GP/GN11-13 and ADC GP/GN14-17 pins excluded.
- ULX3S timing: 25 MHz PASS post-route (Fmax 40.61 MHz, rerun2);
  50 MHz FAIL (45.75 MHz). 25 MHz is the configuration of record.
- RTL: `sol_lattice_255_top.v`, `u9_bridge.v`, testbench
  `tb_u9_bridge.v`, yosys/nextpnr logs, local bitstream config.
  Nothing flashed; no board in hand to prove PLL/UART/LED/TDM.
- Adapter Rev2: routed KiCad PCB
  (`PCB_ROUTED_2026-12-15/routed/galactus_adapter_rev2_routed.kicad_pcb`),
  13 gerber/drill/job files, `BOM_ASSEMBLY.csv` (41 lines, 170 fitted,
  5 DNP), `CPL_PLACEMENT.csv`, DRC report 0 unconnected /
  0 clearance violations, 294 silkscreen warnings.
- Custom gateway design: boot chain, ML-DSA-87 budgets, SE050 seed
  custody, locked law store, breaker/interlock, zeroize, power
  (8.8302 W no fan, 12.4302 W with fan), thermal (MCU Tj 88.3 C
  design point, cabinet rise 2.91 K computed / 6 K allowance),
  firmware mapping, T-01..T-12 test procedures, cabinet BOM.
- STM32 firmware model (2026-12-18 rank5): laws, hash, zeroize,
  watchdog, bootloader, secure update, ML-DSA-87 verify, and
  **simulated** drivers (host-memory UART/GPIO/flash/SE050/Nitrokey
  models). Simulated 56/56. Nothing flashed.
- WireGuard config generator (2026-12-15 B_NETWORK_CRYPTO):
  validates public keys/endpoints, refuses a real hub private key,
  hub-spoke, listen UDP 51820.
- Paperwork A152: gap audit, traceability, threat model/FMEA,
  bring-up dry run, operator manual dry run, SBOM/licence note.
- Licences of record: hardware CERN-OHL-S v2, documents CC BY 4.0,
  code MIT.

## MISSING / WRONG — found by this audit

- **No unified pinout** joining ULX3S + NUCLEO + SE050 + Nitrokey +
  WireGuard in one table. Built now: `pinout.csv` (84 rows).
- **No NUCLEO-side assignment** for SE050 I2C, token SPI, tamper,
  all-stop, DRIVE_ENABLE, watchdog kick. Built now as DESIGN rows
  in `pinout.csv`; header/solder-bridge state must be verified on
  the actual MB1364 board revision in hand.
- **No SE050 pin-level wiring** (ENA/VIN/VOUT/VCC) in the board set
  papers. Built now from datasheet Rev 3.8 pin table.
- **A112 KiCad files are placeholders** (schematic 2,488 B, PCB
  827 B in the manifest) — labels/placement input, not a schematic.
  The adapter Rev2 has **no schematic at all**, so ERC cannot run;
  its netlist is the electrical source. Built now: interconnect
  schematic/netlist/PCB-outline KiCad package, ERC/DRC **not run**
  (no KiCad in this environment) — builder gate, stated plainly.
- **Drivers were simulations, not register drivers.** No I2C1, SPI3,
  USART3, GPIO register code; no SE050 APDU transport; no Ethernet
  RMII/LwIP; no USB host stack for Nitrokey; no ULX3S link protocol
  driver. Built now: register-level STM32H753 drivers + SE050
  transport + fail-closed supervisor gate, host-tested with mock
  registers. Ethernet stack and USB/Nitrokey host remain holes.
- **FIPS number wrong in the 2026-12-15 standards note:** it says
  "ML-DSA-87 to FIPS 203". ML-DSA is **FIPS 204**; FIPS 203 is
  ML-KEM. Corrected everywhere in this package. AES-256-GCM is
  FIPS 197 + SP 800-38D, as stated.
- **WireGuard subnet conflict:** A95 says hub-spoke 10.99.0.0/16;
  the 2026-12-15 code uses hub 10.255.0.1/16, peers 10.255.1.<act>.
  Both cannot be of record. Flagged for Brian's ruling; the new
  generator takes the subnet as an explicit parameter and defaults
  to neither silently.
- **"Not routed" is stale for the adapter:** the 2026-12-15
  standards note says adapter placed/not routed with 212 nets
  unrouted; the later 2026-12-15 fab package is routed with
  0 unconnected. The routed state is the later, truer one.
- **No power/thermal budget for the dev-board set** (the cabinet
  numbers do not cover ULX3S + NUCLEO + Nitrokey on USB).
  Built now: `04_POWER_THERMAL.md` + recomputing calculator.
- **No connector/cable list** for the set as a system.
  Built now in `02_PINOUT_AND_CONNECTORS.md`.
- **No bring-up checklist** that keeps the no-order/no-flash gates.
  Built now: `09_BRINGUP_CHECKLIST.md`.

## Honest holes remaining after this package

- Nothing bought, built, flashed, wired or measured. Every current,
  temperature and timing figure is datasheet, computed or estimate.
- KiCad ERC/DRC on the new interconnect package: not run.
  Adapter schematic still does not exist; adapter ERC impossible.
- Ethernet: RMII pins assigned, no MAC/PHY driver, no LwIP/TCP-IP,
  no WireGuard data plane on the STM32 (WireGuard runs on the hub
  host / node host, not proven on NUCLEO).
- Nitrokey: no USB host stack, no FIDO2/OpenPGP client code;
  approval counting is modelled, not spoken to a real key.
- SE050: I2C transport + APDU pass-through built; the AN12413
  applet command set (object creation, policy, delete) is not
  implemented command-by-command and not tested on a real SE050.
- ML-DSA-87: verify in software; signing keys hardware-born only,
  USER_SUPPLY; nothing checked generates ML-DSA-87 on-device.
- ULX3S: 50 MHz not timing-closed; TDM direction interlock is a
  bring-up gate, not proven on hardware; PLL/UART/LED unproven.
- U9 MachXO2 sourcing, LCSC matching, CPL rotation check: quote-time
  work, only on Brian's order. No quoting done here.
- Certifications (EMC, safety, FIPS module, CC) : none. SOC 2: not
  compliant/audited/certified.
- Brian rulings still needed: WireGuard subnet (10.99 vs 10.255),
  RANGE and BIN/2SCOMP (carried from A112), Nitrokey count for
  7-of-11 quorum, storage choice NVMe vs eMMC per node.

Software, formulas, design and simulation held and complete for
this stage. Fabrication, flashing, hardware-born keys, real nodes,
deployment and outside audit are next — on Brian's word only.
