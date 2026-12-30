# Sol Lattice AI Omega Prime — P1 Cleanup Pass (PR #93)

Date: December 30, 2026 (America/Chicago)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Simulation only. No physical FPGA board was placed-and-routed or flashed.

## P1-A — SOL_LATTICE_MASTER.py IP subnet mapping

`lattice_ip(address)` now keeps the declared subnet's third octet: `subnet.rsplit(".", 1)[0] + f".{address}"`.

| Band | Nodes | IP |
|---|---|---|
| Command | 1..15 | 192.168.8.1..15 |
| Monitoring | 16..95 | 192.168.16.16..95 |
| Intervention | 96..165 | 192.168.96.96..165 |
| Restoration | 166..215 | 10.168.0.166..215 |
| Protection | 216..245 | 10.216.0.216..245 |
| Science | 246..255 | 10.246.0.246..255 |

The blueprint checks that recorded the old 192.168.0.<addr> bug (BP05 samples, BP06 findings) were updated to the corrected mapping, and the audit finding F1 now reports 0 nodes outside their declared /24. Master self-tests: 110/110 PASS before and after the fix (logs/master_orig_test.log, logs/master_fixed_test.log). The exact diff is sol_lattice_master_ip_fix.diff. The two pre-existing credit strings in the master were changed to the Muse credit line.

## P1-B — Eight Laws Law 1 plant-life bit

Existing effects bits: 0 Earth life (Law 0), 1 human (Law 0 scope), 2 unauthorised, 3 self-preservation, 4 disobeys operator, 5 actuating, 6 reserved, 7 declaration present. Bit 5 is the actuating bit, so it could not be reused. Bit 6, formerly reserved and refused as 0x08, is now E_PLANT_LIFE. Bits 0-5 and 7 are unchanged.

E_PLANT_LIFE produces verdict 0x02 (Law 1 final) and latches the task id until power-on reset. The envelope checker also refuses datagrams with effects bit 6 (0x1D). REGISTER_MAP.md documents bit 6 and records that result 6 covers both glitch abort and mid-SPI operator-token hot-pull abort.

tb_eight_laws_p1.v: 40/40 PASS, 0 failures.

Compatibility note: the older tb_eight_laws_gate.v expects bit 6 to be refused as reserved 0x08, so it now reports 24/28. Its reserved-bit case sets bit 6 on task id 11, which is now a latched Law 1 denial, and the three later checks on the same task id then see the latched denial. tb_hardening_v2.v still passes 147/147 and tb_sol_lattice_envelope.v passes 39/39.

## P1-C — Virtual board and co-simulation

tb_virtual_board_trace.v runs against the Hardened v2 + A101 + P1 RTL and adds scenarios 7-9: UART timeout recovery, result 6 hot-pull abort with fresh re-authentication after reinsertion, Node 255 Science source accepted, Law 1 plant-life task denial and latch, plant-life datagram refused, and flag-bit-2 All-Stop. Result: 152/152 PASS, 0 failures, 1,770,938 cycles. board_sim_trace_v2_p1_2026-12-30.json is the recorded trace, and galactus255_virtual_board_v2_p1.html replays it.

galactus255_cosim_soak_v2_p1.py adds phase f against the same RTL through the lockstep bridge (with a new UARTTRUNC command). Soak checks: 64/64 PASS. pytest test_galactus255_cosim_soak_v2_p1.py: 9/9 passed.

## P1-D — Smart-card-to-SPI operator token bridge

sol_lattice_card_spi_bridge.py converts verified SLCR-1 reader frames (CRC-16/CCITT-FALSE, check value 0x29B1) and the card challenge-response into the SPI mode-0 operator-token reply: 0x5A, PIN[8], siglen[2] big-endian, signature. Card removal sets tok_present=0 immediately and counts a hot-pull, and a later SPI exchange is refused. The PIN binding is SHA256("G255/PIN/v1\0" || salt || PIN).

Limit: one SLCR-1 frame carries at most 512 payload bytes, so a full 2512-byte HSS/LMS signature needs ISO 7816 response chaining (61xx / GET RESPONSE), which this bridge does not yet reassemble. The bridge test uses a 400-byte signature.

pytest test_p1_cleanup.py: 265/265 passed, including all 255 node IP comparisons against sol_lattice_udp_gateway.py.

## Omega audit

New Python files sol_lattice_card_spi_bridge.py, test_p1_cleanup.py, galactus255_cosim_soak_v2_p1.py and test_galactus255_cosim_soak_v2_p1.py have 0 # characters, 0 comment tokens, 0 docstrings and 0 $ characters. SOL_LATTICE_MASTER.py has 0 comments, 0 docstrings and 0 $, and one pre-existing # inside the string "PKCS#11".

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 20 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [logs/](logs/README.md)

## Manifest

- [board_sim_trace_v2_p1_2026-12-30.json](board_sim_trace_v2_p1_2026-12-30.json)
- [eight_laws_gate.v](eight_laws_gate.v)
- [eight_laws_p1.diff](eight_laws_p1.diff)
- [galactus255_cosim_soak_v2_p1.py](galactus255_cosim_soak_v2_p1.py)
- [galactus255_virtual_board_v2_p1.html](galactus255_virtual_board_v2_p1.html)
- [p1_cleanup_summary_2026-12-30.json](p1_cleanup_summary_2026-12-30.json)
- [README.md](README.md)
- [REGISTER_MAP.md](REGISTER_MAP.md)
- [register_map_p1.diff](register_map_p1.diff)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_card_spi_bridge.py](sol_lattice_card_spi_bridge.py)
- [sol_lattice_envelope.v](sol_lattice_envelope.v)
- [SOL_LATTICE_MASTER.py](SOL_LATTICE_MASTER.py)
- [sol_lattice_master_ip_fix.diff](sol_lattice_master_ip_fix.diff)
- [sol_lattice_udp_gateway.py](sol_lattice_udp_gateway.py)
- [tb_eight_laws_p1.v](tb_eight_laws_p1.v)
- [tb_galactus255_cosim_bridge.v](tb_galactus255_cosim_bridge.v)
- [tb_virtual_board_trace.v](tb_virtual_board_trace.v)
- [test_galactus255_cosim_soak_v2_p1.py](test_galactus255_cosim_soak_v2_p1.py)
- [test_p1_cleanup.py](test_p1_cleanup.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
