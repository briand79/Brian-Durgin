# Sol Lattice IPv4/UDP-50255 Host Gateway Daemon and ECP5-5G RMII Ethernet MAC + IPv4/UDP Core (Galactus-255)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Date: 2026-12-30. Simulation and synthesis prototype only. The RMII Ethernet path is verified in RTL simulation (Icarus Verilog) and Yosys ECP5-5G synthesis. No physical Ethernet PHY board has been flashed, and no place-and-route or bitstream was produced for this package.

## What this adds

1. `sol_lattice_udp_gateway.py` (Omega-clean): host gateway daemon that binds UDP port 50255 (bind host and port configurable for local testing), maps Sol Lattice IPv4 addresses to node IDs 1..255 in both directions, validates each datagram, and forwards the exact raw envelope bytes to the Galactus-255 board over a framed bridge (TCP, Unix socket, serial/UART, or in-memory sink). It also handles the reverse direction: framed envelopes from the board are sent as UDP-50255 datagrams to the lattice IP of the destination node.
2. `rtl/sol_lattice_eth_udp_rx.v`: RMII 100BASE-TX receiver (preamble/SFD detection, di-bit to byte reassembly, EtherType 0x0800 check, IEEE 802.3 CRC-32 check), IPv4 parser (version 4, IHL >= 5, no fragments, protocol 17, header checksum), hardware Sol Lattice six-band validator on source and destination IP, UDP parser (destination port 50255, payload 29..1472 bytes). The UDP payload is buffered and replayed on `env_rx_data`/`env_rx_valid`/`env_rx_last` only after all checks pass, so rejected frames leak zero bytes.
3. `rtl/galactus255_board_eth.v`: board wrapper around the unchanged `galactus255_board` with `eth_select` mux: 0 = raw parallel `rx_data`/`rx_valid`/`rx_last` pins (existing pin compatibility), 1 = Ethernet-extracted envelopes. Accepted Ethernet bytes are queued and re-issued as slow strobes (valid high 63 rmii_clk, low 64 rmii_clk) so the board's strobe-capture synchroniser sees every byte even with the 12 MHz core clock used in simulation.
4. `constraints/ecp5_evn_eth_rmii.lpf`: proposed RMII pin snippet. The ECP5-5G EVN has no on-board Ethernet PHY; the balls are proposals on unused header balls and are marked UNCONFIRMED.

## Addressing rules implemented

UDP port 50255 (0xC44F). Sol 0 (0.0.0.0, and any x.x.x.0) is the non-routable trust anchor and is always refused as source or destination.

| Band | Nodes | Declared /24 | Node IP |
|---|---|---|---|
| Command | 1..15 | 192.168.8.0/24 | 192.168.8.1 .. 192.168.8.15 |
| Monitoring | 16..95 | 192.168.16.0/24 | 192.168.16.16 .. 192.168.16.95 |
| Intervention | 96..165 | 192.168.96.0/24 | 192.168.96.96 .. 192.168.96.165 |
| Restoration | 166..215 | 10.168.0.0/24 | 10.168.0.166 .. 10.168.0.215 |
| Protection | 216..245 | 10.216.0.0/24 | 10.216.0.216 .. 10.216.0.245 |
| Science | 246..255 | 10.246.0.0/24 | 10.246.0.246 .. 10.246.0.255 |

Node 255 is Science at 10.246.0.255, not broadcast. ALL-STOP is envelope flag bit 2 (0x04) and passes through untouched.

Honest note: `SOL_LATTICE_MASTER.py` function `lattice_ip()` currently emits `<first two octets>.0.<node>`, so nodes 1..165 come out as 192.168.0.N, outside their declared /24 (the master records this as finding F1, 165 nodes outside). This package follows the declared /24 scheme given for this task (192.168.8.N, 192.168.16.N, 192.168.96.N), and both the gateway and the RTL reject 192.168.0.N. If the master keeps emitting 192.168.0.N, those datagrams will be dropped until the master's IP rule is aligned.

## Gateway validation and bridge framing

- Envelope must be 29..1472 bytes, magic "G255", version 1, reserved bits clear, payload_len consistent.
- Plaintext envelopes: source IP node must equal envelope src, destination IP node must equal envelope dst. AEAD envelopes hide src/dst, so only the IP addresses are validated.
- Loopback exception: when the UDP source or destination is 127.0.0.0/8 (local testing), the IP-to-node check for that side is skipped and the envelope node is used; disable with `--no-loopback`.
- Bridge frame: 4 bytes "SLBE", 1 byte direction (0 host-to-board, 1 board-to-host), 1 byte node hint (destination node), 2 bytes big-endian length, then the exact envelope bytes.
- Bridge specs: `sink`, `tcp:host:port`, `tcp-listen:port`, `unix:/path`, `serial:/dev/ttyX`.
- Reverse path uses a separate transmit socket so a gateway bound to 127.0.0.1 can still send to lattice IPs. On this machine no lattice subnet is configured, so reverse delivery to a real lattice IP was tested by recording the transmit call, not by receiving on a lattice address.

## Verification (live runs, logs included)

- `tb_eth_udp_bridge.v` (Icarus Verilog, bit-accurate RMII frames with IEEE 802.3 CRC-32): 547 checks, 547 passed, 0 failed. Covers all 255 nodes as destination, one named case per band, Node 255 Science as dst and src (10.246.0.255), 1472-byte maximum envelope, ALL-STOP flag bit 2 pass-through, Sol 0 (0.0.0.0 and .0) drops, wrong-band IPs (192.168.8.200, 192.168.8.50, 192.168.0.1, 10.246.0.245), wrong ports 50254/50256, corrupted CRC-32, and recovery after rejects. Final counters: ok=266, bad_crc=2, bad_ip=4, bad_port=2, sol0=4, other=0, overflow=0.
- `tb_board_eth_wrapper.v`: 5 checks, 5 passed, 0 failed (mux select, raw pins, Ethernet delivery of Node 255 ALL-STOP envelope into the board capture, Sol 0 dropped before the board).
- `pytest test_udp_gateway.py`: 293 passed, 0 failed, including all 255 node-to-IP mappings, Sol 0 refusal, wrong-band refusal, Node 255 Science, ALL-STOP bit 2, and live loopback UDP socket forwarding of all 255 nodes plus a TCP bridge transport.
- Omega audit: both Python files have 0 '#', 0 '$', 0 docstrings.
- Yosys ECP5-5G `synth_ecp5`, `sol_lattice_eth_udp_rx`: 0 errors, 0 problems. Cells: 473 LUT4, 291 CCU2C, 55 PFUMX, 7 L6MUX21, 544 TRELLIS_FF, 2 DP16KD. This Yosys version does not emit a TRELLIS_COMB count; the LUT4/CCU2C/PFUMX/L6MUX21 counts are the combinational cells.
- Yosys ECP5-5G, full `galactus255_board_eth` with support RTL: 0 errors. Cells: 32645 LUT4, 3440 CCU2C, 3226 PFUMX, 33 L6MUX21, 26272 TRELLIS_FF, 41 DP16KD, 172 TRELLIS_DPR16X4, 2 MULT18X18D, 1 EHXPLLL.

## Re-run

    cp rtl_support/* .
    iverilog -g2001 -o tb.vvp tb_eth_udp_bridge.v sol_lattice_eth_udp_rx.v && vvp tb.vvp
    iverilog -g2001 -o wrap.vvp tb_board_eth_wrapper.v galactus255_board_eth.v rtl_support/*.v sol_lattice_eth_udp_rx.v && vvp wrap.vvp
    python3 -m pytest -v test_udp_gateway.py
    yosys -p "read_verilog sol_lattice_eth_udp_rx.v; synth_ecp5 -top sol_lattice_eth_udp_rx; stat"
    python3 sol_lattice_udp_gateway.py --bind-host 127.0.0.1 --bind-port 50255 --bridge tcp-listen:50256

## Files

- `sol_lattice_udp_gateway.py`, `test_udp_gateway.py`
- `sol_lattice_eth_udp_rx.v`, `galactus255_board_eth.v`, `ecp5_evn_eth_rmii.lpf`
- `tb_eth_udp_bridge.v`, `tb_board_eth_wrapper.v`
- `rtl_support/`: unchanged PR90 / Hardened v2 board RTL and headers needed to build the wrapper
- logs, `eth_udp_summary_2026-12-30.json`, `SHA256SUMS.txt`

Status: staged for a GitHub pull request; not merged.

## Hardening follow-through (2026-12-31)

This copy carries recommendations 2, 5, and 6 of the PR 107 audit report. The UDP gateway accepts `--aead-key-hex`, `--replay-protect`, and `--rate-limit`: on the hardened path every datagram is verified through `hardened_ws_udp_guards` (ChaCha20-Poly1305 tag verification, source and destination IP binding, nonce replay cache, sliding-window rate limit) before forwarding, and plaintext sent to a keyed gateway is refused. The flags are opt-in so the legacy default behavior and the existing suites are unchanged. The Ethernet receiver now requires IHL = 5 and drops IPv4 options frames as bad IP (strict default, Brian's to reverse). The `rtl_support` envelope copy refuses declared effects bit 6 (E_PLANT_LIFE) with verdict 0x1D, byte-identical to the P1 envelope. See the package `FOLLOWTHROUGH_REPORT.md` for test counts.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 9 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [rtl_support/](rtl_support/README.md)

## Manifest

- [ecp5_evn_eth_rmii.lpf](ecp5_evn_eth_rmii.lpf)
- [galactus255_board_eth.v](galactus255_board_eth.v)
- [hardened_ws_udp_guards.py](hardened_ws_udp_guards.py)
- [README.md](README.md)
- [sol_lattice_eth_udp_rx.v](sol_lattice_eth_udp_rx.v)
- [sol_lattice_udp_gateway.py](sol_lattice_udp_gateway.py)
- [tb_board_eth_wrapper.v](tb_board_eth_wrapper.v)
- [tb_eth_udp_bridge.v](tb_eth_udp_bridge.v)
- [test_udp_gateway.py](test_udp_gateway.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
