# Sol Lattice AI Omega Prime - Live Local GUI-to-FPGA Bridge (2026-12-30)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package connects any local or GitHub Pages Sol Lattice AI Omega Prime web GUI (including `phone_simulator_omega_prime.html`, `D_OS_AI_HIL`, and `plane_base_omega_os_ops`) to a live compiled Galactus-255 `galactus255_board` Icarus Verilog (`vvp`) chip. The bridge compiles the Hardened v2 + A101 RTL with `tb_galactus255_cosim_bridge.v`, starts one persistent `vvp` process, boots and seals the chip through `sol_lattice_host_driver.py`, and runs the UDP-50255 gateway (`sol_lattice_udp_gateway.py`) on localhost.

## Start

```
python3 sol_lattice_live_gui_bridge.py
```

Then open http://127.0.0.1:8755/ for the live console. Optional flags: `--http-port` (default 8755), `--udp-port` (default 50255), `--http-host` (default 127.0.0.1), `--build-dir`. Use port 0 for an ephemeral port. Stop with Ctrl+C or SIGTERM; the `vvp` chip is shut down with QUIT.

Requirements: Python 3 with `cryptography` (ChaCha20-Poly1305) and `pytest` for the tests; Icarus Verilog under `/home/box/eda_tools/oss-cad-suite/bin/` (override with `GALACTUS_EDA_BIN`).

## HTTP/JSON API (CORS `Access-Control-Allow-Origin: *`)

| Endpoint | Body | Result |
|---|---|---|
| `GET /` | | Serves `gui_live_bridge_console.html` |
| `GET /api/status` | | Live register snapshot read over the UART bridge from the live `vvp` chip: ID, VERSION, NODE, STATUS, OPER, ENV_ACC, ENV_REF, ENV_LAST, GATE, RT_STATUS, TIMEBASE, plus bridge counters and the UDP gateway port and stats |
| `POST /api/reg/read` | `{"addr": "0x08"}` | Live 32-bit register read |
| `POST /api/reg/write` | `{"addr": "0x08", "value": "0x5A"}` | Live 32-bit register write, UART ack, readback before and after |
| `POST /api/envelope/send` | `{"src": 20, "dst": 250, "seq": 1, "effects": 128, "all_stop": false, "aead": true}` | Encodes the G255 envelope (17-byte body) with `sol_lattice_wire_codec.py`, sends it by UDP to the local gateway, which validates the six band subnets and refuses Sol 0, then feeds the forwarded bytes into the live chip and returns the hardware verdict and ENV_ACC / ENV_REF deltas |

`seq` is optional; when omitted the bridge picks a fresh sequence number. Addresses and values accept integers or `0x` hex strings.

## Live results (from the packaged pytest run)

pytest: 15 passed, 0 failed, in 76.78 s.

Status snapshot at start: ID 0x47323535, VERSION 0x00020000, NODE 250, STATUS 0x00021000, ENV_ACC 0, ENV_REF 0, GATE 0x00000000, RT_STATUS 0x00000000.

Register write: TASK_ID 0x08 written with 0x0000005A, ack 0x4B, readback 0x00000000 -> 0x0000005A.

| Envelope | Gateway forwarded | Verdict | ENV_LAST code | ENV_ACC | ENV_REF | STATUS after |
|---|---|---|---|---|---|---|
| Normal node 20 (192.168.16.20) to 250 | True | accepted | 0x00 | 0 -> 1 | 0 -> 0 | 0x00021000 |
| Node 255 Science (10.246.0.255) to 250 | True | accepted | 0x00 | 1 -> 2 | 0 -> 0 | 0x00021000 |
| Replayed sequence from node 20 | True | refused by live chip: replayed sequence | 0x1C | 2 -> 2 | 0 -> 1 | 0x00021000 |
| Sol 0 source, AEAD | True | refused by live chip: src is Sol 0 trust anchor | 0x15 | 2 -> 2 | 1 -> 2 | 0x00021000 |
| Sol 0 destination, plaintext | False | refused by UDP gateway: envelope names Sol 0 | 0x15 | 2 -> 2 | 2 -> 2 | 0x00021000 |
| All-Stop flag bit 2 from node 30 | True | accepted ALL_STOP request (flag bit 2) | 0x01 | 2 -> 3 | 2 -> 2 | 0x0002100C |

Notes:

- AEAD envelopes hide src and dst, so a Sol 0 AEAD envelope passes the UDP gateway and is refused by the live chip itself (code 0x15, ENV_REF +1). A Sol 0 plaintext envelope is refused by the UDP-50255 gateway (`envelope names Sol 0`) and never reaches the chip.
- The board default node is 250, so Node 255 Science is exercised as source node 255 (10.246.0.255) sending to node 250.
- The console was loaded in headless Chrome at http://127.0.0.1:8755/ and showed "live chip connected" with ID 0x47323535 (`console_screenshot.png`).
- Verified in RTL simulation only; no physical ECP5-5G board was flashed.

## Test

```
python3 -m pytest -v test_live_gui_bridge.py
```

## Files

- `sol_lattice_live_gui_bridge.py` - live bridge server
- `gui_live_bridge_console.html` - interactive live console
- `test_live_gui_bridge.py` - end-to-end pytest suite against the live `vvp` chip
- `pytest_live_bridge.log`, `live_bridge_evidence.json`, `bridge_server_test.log` - test log, recorded live responses, bridge server log
- `live_bridge_summary_2026-12-30.json`, `omega_audit.txt`, `console_screenshot.png`
- Reused unchanged: `sol_lattice_udp_gateway.py`, `sol_lattice_wire_codec.py`, `sol_lattice_host_driver.py`, `galactus255_host_driver.py`, `tb_galactus255_cosim_bridge.v`, `rtl/` (Hardened v2 + A101), `vectors/` (keystore and provisioning signature)
- `SHA256SUMS.txt`

Omega audit: every Python file has 0 `#`, 0 `$`, 0 docstrings (`omega_audit.txt`).

## Record alignment

- Command nodes 1–15: 1 Ecology 1, 2 Ecology 2, 3 Ecology 3, 4 Engineering 1, 5 Engineering 2, 6 Indigenous Steward 1, 7 Indigenous Steward 2, 8 Agriculture 1, 9 Agriculture 2, 10 Ethics, 11 At-Large — these 11 vote; quorum is 7-of-11 and no bloc holds over 3 seats. Posts 12–15 hold no quorum vote: 12 All-Stop Authority, 13 Ledger Anchor, 14 Cage Watch, 15 Succession Watch.
- Bands: Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration 166–215, Protection 216–245, Science 246–255. Act 0 is Sol and is never routable; Act 256 is loopback.
- Admission (board-top ruling, 2026-12-31): a datagram is admitted only when BOTH the AEAD verdict AND the ML-DSA-87 verdict pass. The ML-DSA-87 verdict in this package is modeled in simulation — no real ML-DSA cryptography runs here.
- Naming: SOL Lattice, Plane, Quantum Nine Prime, Plane Base Omega, Plane Omega Prime are the current names for these systems.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 16 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [rtl/](rtl/README.md)
- [vectors/](vectors/README.md)

## Manifest

- [bridge_server_test.log](bridge_server_test.log)
- [console_screenshot.png](console_screenshot.png)
- [galactus255_host_driver.py](galactus255_host_driver.py)
- [gui_live_bridge_console.html](gui_live_bridge_console.html)
- [live_bridge_evidence.json](live_bridge_evidence.json)
- [live_bridge_summary_2026-12-30.json](live_bridge_summary_2026-12-30.json)
- [omega_audit.txt](omega_audit.txt)
- [pytest_live_bridge.log](pytest_live_bridge.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_host_driver.py](sol_lattice_host_driver.py)
- [sol_lattice_live_gui_bridge.py](sol_lattice_live_gui_bridge.py)
- [sol_lattice_udp_gateway.py](sol_lattice_udp_gateway.py)
- [sol_lattice_wire_codec.py](sol_lattice_wire_codec.py)
- [tb_galactus255_cosim_bridge.v](tb_galactus255_cosim_bridge.v)
- [test_live_gui_bridge.py](test_live_gui_bridge.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
