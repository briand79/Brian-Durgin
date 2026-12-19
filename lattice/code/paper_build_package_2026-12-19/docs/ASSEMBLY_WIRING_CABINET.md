# Assembly, wiring, cabinet — paper only, 2026-12-19

Nothing ordered, quoted, flashed, or wired. Follow-the-sheet when boards are in hand, on Brian's word.

## Stack
1. Radiona ULX3S (LFE5U-85F) — FPGA, 25 MHz config of record.
2. Galactus adapter Rev2, 150.1 x 112.1 mm, 4-layer — gerbers/drill/PnP in this package.
3. ST NUCLEO-H753ZI (MB1364) — supervisor, Ethernet PHY onboard.
4. NXP SE050C2HQ1/Z01SDZ on HX2QFN20 carrier, ENA broken out.
5. Nitrokey 3 / Nitrokey HSM 2 — bench 3+2, full quorum 11 seats, 7 required, remaining split Brian ruling.

## Assembly order
1. Inspect adapter bare board: continuity 3V3-GND open, no shorts, silk legible.
2. Solder passives, then U9 LCMXO2-4000HC-4TG144C, translators SN74LVC8T245PW x7, ESD TPD4E05U06DQAR x16.
3. Connectors last: Hirose FX8-120P-SV1(91) J1/J2, Samtec TSW-120-07-G-D, Sullins PPPC202LFBN-RC.
4. Check pin 1 marks U9/J1/J2/SE050 carrier before power. DNP: J10, JP3, R36-R38.
5. Mate ULX3S to adapter unpowered. Verify J2 5V pins orientation twice.

## Wiring
- SE050: SCL PB8, SDA PB9, 4.7k pull-ups to 3.3V, ENA PE3 driven high, 100k pull-down so reset is off. Address 0x48.
- ULX3S link: PD8/PD9 USART3, log only, never a command path.
- Token SPI: PB3/PB4/PB5, CS PA4 idle high.
- Ethernet: onboard PHY, Cat5e+, WireGuard 10.99.0.0/16 hub 10.99.0.1 UDP 51820, envelope UDP 50255, Option A host-only boundary.
- Power: 5V USB 2A class per board or powered hub. ULX3S max 6V. No 5V to any GPIO. All logic 3.3V LVCMOS33.
- Full pin list: PINOUT.csv in this package.

## Cabinet
- Vented enclosure, slots over FPGA/SDRAM, airflow front-to-back, fan conditional on thermal test.
- Boards on standoffs, adapter horizontal, NUCLEO beside, SE050 carrier accessible, Nitrokeys on short USB leads to front panel.
- Cable dress: Ethernet and power separated, no cable over FPGA heatsink area.
- Labels: every cable both ends, board names, 5V warning at power entry.
