# Pinout and connectors — gateway board set

Machine-readable table: `pinout.csv` (84 rows: 38 ULX3S signals of
record, 24 NUCLEO assignments, 20 SE050 pins, Nitrokey, WireGuard).

## Rules that do not move

- Every GPIO in the set is **3.3 V logic**. No 5 V to any GPIO,
  ULX3S or NUCLEO. ULX3S J2 carries 5 V in/out power pins beside
  GPIO — one slipped wire kills the FPGA bank.
- ULX3S clock 25 MHz (G2) is the configuration of record.
  50 MHz failed post-route and is not used.
- Shared ULX3S pins stay unused: GP/GN11-13 (ESP32 WiFi),
  GP/GN14-17 (onboard ADC).
- TDM direction interlock: chip/adapter side tri-states outside
  `adc_valid`; ECP5 drives the shared 16-bit bus only in
  `dac_valid`. `bus_contention_o` asserted = fault, gate denies.
- NUCLEO Ethernet RMII pins (PA1, PA2, PC1, PC4, PC5, PG11, PG13,
  PA7, PB13) are claimed by the onboard PHY. That is why token SPI
  is SPI3 on PB3/PB4/PB5, not SPI1 (PA7 is RMII_CRS_DV).
- SE050 I2C1 on PB8/PB9. On the Arduino A4/A5 positions this needs
  the SB55/SB62 solder bridges on and SB53/SB60 off — **verify on
  the actual MB1364 revision in hand before wiring**; Morpho header
  access to PB8/PB9 avoids the Arduino-position question.
- SE050 ENA (pin 11) low = deep power-down, no I2C answer at 0x48.
  Design drives ENA from PE3 with a 100 k pull-down, so reset,
  tamper and watchdog states all leave the SE050 off.
- DRIVE_ENABLE (PE2) has a pull-down: reset, tamper, all-stop or
  watchdog expiry all read as outputs-off with no software help.
- Duplicate Zio positions (PB5, PE2, PE6 and others reach two
  header spots): wire one spot only, ever.

## Connectors and cables (system level)

| Link | Connector | Cable | Notes |
|---|---|---|---|
| ULX3S power/program | micro-USB US1 | USB-A to micro-B, data | 5 V/0.5 A covers fully loaded board; max 6 V |
| ULX3S FPGA USB | micro-USB US2 | optional | FPGA-side USB core; not in the gate path |
| ULX3S GPIO | J1/J2 2x20, 2.54 mm | ribbon to adapter P1/P2 2x20 sockets | 3.3 V logic; J2 5 V pins flagged |
| Adapter token | J6 2x6 header | ribbon | token SPI + present |
| Adapter SDP | J1/J2 Hirose FX8-120P | SDP ribbon to eval side | fine-pitch, check orientation twice |
| NUCLEO power/debug | USB (ST-LINK V3E) | USB-A to micro-B | also USART3 virtual COM PD8/PD9 |
| NUCLEO Ethernet | RJ45 onboard | Cat5e+ | WireGuard/LAN side; hub endpoint USER_SUPPLY |
| SE050 | HX2QFN20 carrier, 5-pin header | 3.3 V, SDA, SCL, ENA, GND | 4.7 k pull-ups on SDA/SCL |
| Nitrokey | USB-C/A | direct or short cable | operator/anchor; enrolled by Brian only |
| Tamper / all-stop | screw terminals | twisted pair | asserted = zeroize / outputs-off, hardware path |

## What is DESIGN here, not verified

NUCLEO assignments for SE050_ENA, DRIVE_ENABLE, TAMPER_IN,
ALL_STOP_IN, PWR_OK_IN, WATCHDOG_KICK and token CS are this
package's design choices on free GPIO. They are consistent with
the RMII/SPI/I2C claims above and are exercised by the host tests,
but no wire has been landed and no board revision checked.
First bring-up step is the header/solder-bridge verification in
`09_BRINGUP_CHECKLIST.md`.
