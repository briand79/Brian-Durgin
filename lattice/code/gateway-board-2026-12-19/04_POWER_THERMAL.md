# Power and thermal — dev-board set (new) and cabinet (of record)

Recompute: `python3 power_thermal.py` (also covered by tests).
Labels: DATASHEET / COMPUTED / DESIGN / ESTIMATE. No measurement
exists; nothing is built.

## Dev-board set power (this package, new)

| Load | Basis | Power |
|---|---|---|
| ULX3S fully loaded | DATASHEET manual: 5 V/0.5 A covers FPGA+SDRAM+LED+audio+SD+ESP32+OLED | 2.50 W |
| NUCLEO-H753ZI | DESIGN allowance at 5 V USB incl. Ethernet PHY + ST-LINK | 2.50 W |
| SE050 worst case | DATASHEET max 19 mA concurrent AES+PKC at 3.3 V | 0.063 W |
| Nitrokey | USB device allowance 5 V/0.1 A DESIGN | 0.50 W |
| Adapter Rev2 logic | ESTIMATE: MachXO2 + 7 translators + supervisors | 1.00 W |
| **Total** | COMPUTED | **6.56 W** |

Supply design: two 5 V/2 A USB-class supplies (or one powered hub
rated for the sum with per-port limits checked). ULX3S absolute
maximum input 6 V — a 9 V/12 V barrel supply on the wrong lead
destroys it. Externally powered loads on ULX3S GPIO headers can
push draw to 2-3 A per the manual; the adapter is therefore fed
from its own 5 V entry, not from ULX3S header power.

## Dev-board thermal

6.56 W in a vented desktop enclosure, natural convection.
Using the cabinet method of record (h = 5.5 W/m2K ESTIMATE,
painted enclosure) on a 0.20 m2 effective surface DESIGN case:
rise = 6.56 / (5.5 x 0.20) = **5.97 K** COMPUTED. At 35 C room
that is ~41 C internal air — inside every part's rating, with the
FPGA and SDRAM needing slots above them in a closed case.
A small fan is conditional for hot rooms, same ruling as the
cabinet. No heatsink is required at these dissipations; the
SE050 centre pad solders to ground for thermal reasons per its
datasheet.

## Custom gateway cabinet (of record, unchanged)

From `GATEWAY_BOARD_PACKAGE.md` sections 8-9, recomputed by its
checker: logic 2.3502 W through the bucks, total 8.8302 W no fan,
12.4302 W with fan, on the redundant 24 V/10 A bus. MCU junction
88.3 C at the 45 C internal design point (limit 125 C).
Cabinet rise 2.91 K computed, 6 K allowance. These numbers cover
the cabinet design only — they were never a budget for the
ULX3S/NUCLEO set, which is why the table above now exists.
