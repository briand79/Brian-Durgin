# Sol Lattice AI Omega Prime - Phone Simulator PWA live WebSocket-to-FPGA Bridge (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package connects the Phone Simulator PWA, or any browser on GitHub Pages or localhost, to a live compiled Galactus-255 `galactus255_board` Icarus Verilog (`vvp`) chip. JSON commands from the PWA are encoded as the 17-byte ChaCha20-Poly1305 G255 envelope, sent over UDP-50255, and applied to the live chip. Real-time telemetry streams back over RFC 6455 WebSocket at `ws://127.0.0.1:8755/ws`, with JSON-over-HTTP fallbacks.

The live chip uses Hardened v2 + A101 RTL plus the P1 Law 1 plant-life bit 6 update, so effects bit 6 is refused as Eight Laws envelope code `0x1D` and Eight Laws gate code `0x02`. Simulation only. A physical ECP5-5G board can use the same UDP-50255 envelope path when connected; this package boots the `vvp` chip.

## Start

```
python3 pwa_ws_fpga_bridge.py
```

Then open http://127.0.0.1:8755/ for `live_bridge_console.html`, or load `pwa_live_bridge_client.js` from the Phone Simulator PWA and connect to `ws://127.0.0.1:8755/ws`. Optional flags: `--http-port` (default 8755), `--udp-port` (default 50255), `--http-host` (default 127.0.0.1), `--build-dir`. Use port 0 for an ephemeral UDP port. Stop with Ctrl+C or SIGTERM.

Requirements: Python 3 with `cryptography` (ChaCha20-Poly1305). WebSocket framing uses the Python standard library only. Icarus Verilog (`iverilog` / `vvp`) on PATH, or `GALACTUS_EDA_BIN`.

## HTTP/JSON API and WebSocket

CORS is origin-safe: `https://briand79.github.io`, `http://localhost` (any port), and `http://127.0.0.1` (any port). Other browser origins are refused.

| Endpoint | Body | Result |
|---|---|---|
| `GET /` | | Serves `live_bridge_console.html` |
| `GET /pwa_live_bridge_client.js` | | Drop-in browser client helper |
| `GET /ws` | RFC 6455 upgrade | Live telemetry frames, plus JSON commands `{op: send\|all_stop\|status\|telemetry}` |
| `GET /api/status` | | Live chip snapshot |
| `GET /api/telemetry` | | `chip_id=0x47323535`, `version=0x00020000`, `node=250`, `key_store_sealed`, Eight Laws verdict, 7-of-11 quorum state, `all_stop_o` |
| `POST /api/send` | `{"src": 20, "dst": 250, "seq": 1, "effects": 128, "all_stop": false, "aead": true}` | Encodes the 17-byte body envelope, sends UDP-50255, returns the live chip verdict |
| `POST /api/all-stop` | `{"src": 30, "dst": 250}` | All-Stop flag bit 2; live chip asserts `all_stop_o = 1` |

Node 255 Science is `10.246.0.255`. Node 250 is the board target at `10.246.0.250`. Sol 0 is refused (`0x15`). Law 1 plant-life bit 6 is refused (`0x1D` envelope / `0x02` gate).

## Browser client

```
const bridge = connectSolLatticeLiveBridge({
  httpBase: "http://127.0.0.1:8755",
  wsUrl: "ws://127.0.0.1:8755/ws"
});
bridge.onTelemetry(frame => console.log(frame.chip_id, frame.all_stop_o));
await bridge.connect();
await bridge.send({src: 20, dst: 250, effects: 128, aead: true});
```

HTTP fallbacks: `bridge.status()`, `bridge.telemetry()`, `bridge.sendHttp(...)`, `bridge.allStopHttp(...)`.

## Test

```
python3 -m pytest -v test_pwa_ws_fpga_bridge.py
```

The suite boots the real WebSocket/HTTP bridge against the live `vvp` chip and checks RFC 6455 telemetry, Node 20 to 250, Node 255 Science to 250, Sol 0 refusal `0x15`, Law 1 plant-life bit 6 refusal `0x1D` / `0x02`, All-Stop `all_stop_o = 1`, and Omega cleanliness of every Python file in this package.

## Files

- `pwa_ws_fpga_bridge.py` - WebSocket/HTTP bridge, UDP-50255 gateway client, live `vvp` chip
- `pwa_live_bridge_client.js` - drop-in browser client
- `live_bridge_console.html` - standalone test console
- `test_pwa_ws_fpga_bridge.py` - end-to-end pytest suite
- Reused: `sol_lattice_udp_gateway.py`, `sol_lattice_wire_codec.py`, `sol_lattice_host_driver.py`, `tb_galactus255_cosim_bridge.v`, `rtl/`, `vectors/`
- `SHA256SUMS.txt`

Omega rule: every Python file has 0 `#`, 0 `$`, 0 docstrings.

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

This folder contains 10 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [rtl/](rtl/README.md)
- [vectors/](vectors/README.md)

## Manifest

- [live_bridge_console.html](live_bridge_console.html)
- [pwa_live_bridge_client.js](pwa_live_bridge_client.js)
- [pwa_ws_fpga_bridge.py](pwa_ws_fpga_bridge.py)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_host_driver.py](sol_lattice_host_driver.py)
- [sol_lattice_udp_gateway.py](sol_lattice_udp_gateway.py)
- [sol_lattice_wire_codec.py](sol_lattice_wire_codec.py)
- [tb_galactus255_cosim_bridge.v](tb_galactus255_cosim_bridge.v)
- [test_pwa_ws_fpga_bridge.py](test_pwa_ws_fpga_bridge.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
