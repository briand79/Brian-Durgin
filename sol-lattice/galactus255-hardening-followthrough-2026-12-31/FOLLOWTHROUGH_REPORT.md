# Hardening follow-through report (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This report accounts for the six recommendations in the PR 107 `SECURITY_AUDIT_AND_HARDENING_REPORT.md` (package `galactus255-security-fuzz-hardening-2026-12-31`, merged to `main`). Each recommendation is implemented in a copied component inside this package. Original source folders are unchanged. Everything here is simulation and host-side testing; nothing was flashed and nothing physical was used.

Work basis: Brian's go-ahead on 2026-12-31 ("Go ahead and do it all"), given after the automated execution-risk flag on running this repository's own code was explained to him in plain words twice.

## Recommendation 1 — live WebSocket bridge guards (bridge/)

`bridge/pwa_ws_fpga_bridge.py` now delegates to `hardened_ws_udp_guards`:

- Origin: `origin_allowed` / `cors_origin` are the guards' exact allowlist (`https://briand79.github.io`, `http://127.0.0.1:8755`, `http://localhost:8755`, and the `:8765` pair). A missing, empty, or `null` Origin is refused on every `/api/*` route, on POST, on OPTIONS, and on the WebSocket handshake. Plain browser navigations to the console pages (`/`, `/index.html`, `/live_bridge_console.html`, `/pwa_live_bridge_client.js`) stay exempt on GET only, because browsers send no Origin on navigation.
- Frames: `ws_recv` reads the raw frame and validates it with `guards.parse_ws_frame` — client frames must be masked — and refuses any frame declaring more than 8,192 payload bytes before the payload is read.
- JSON: WebSocket messages and POST bodies go through `guards.parse_json_bounded` (size and nesting caps), with a Content-Length pre-check on POST.
- Rate limit: one per-peer sliding-window limiter on the bridge, enforced in the WebSocket message loop (error reply, then close) and on POST (HTTP 429).
- Error responses use `guards.safe_error_message`.

Live proof (`test_hardening_followthrough.py`, real bridge process over TCP loopback): handshake without Origin returns 403; `https://evil.example`, a look-alike subdomain, and `http://localhost:1` all return 403; POST without Origin returns 403; an allowlisted Origin returns 101 and 200 where expected; an unmasked client frame closes the connection; a frame header declaring 8,193 bytes closes the connection; a 60-request POST flood draws HTTP 429 after the free allowance; deeply nested JSON and an oversize JSON body both return 400 without reaching the chip.

One environment caveat: the bridge's simulated-chip command channel is pre-existing code that shares one unlocked request/response pipe with the 1 Hz telemetry pump, so full status exchanges can stall for minutes on a CPU-contended machine. The identical stall reproduces against the unpatched PR 105 bridge with the same client, so it is not a regression from this package; the frame-rule probes above are written to drain until close so they do not depend on chip reply timing, and the frame parser itself is unit-tested in the PR 107 suite.

## Recommendation 2 — UDP gateway verification before forwarding (gateway/)

`gateway/sol_lattice_udp_gateway.py` (and the identical vendored copy in `bridge/`) gains opt-in hardening: `--aead-key-hex`, `--replay-protect`, `--rate-limit`. On the hardened path every datagram is checked with `guards.validate_inbound_guarded` before forwarding:

- ChaCha20-Poly1305 tags are verified; a flipped tag byte is dropped as an authentication failure.
- Plaintext sent to a keyed gateway is refused.
- Source and destination IPs must match the envelope's node addresses; a spoofed source IP is dropped.
- Nonces are kept in a replay cache; a replayed datagram is dropped.
- A sliding-window limiter drops floods.

The flags are opt-in on purpose: the default keeps the exact legacy behavior, because the bridge's internal gateway must stay able to forward unverifiable envelopes so the simulated chip's own refusals stay demonstrable (for example the Sol 0 test expects the gateway to forward and the chip to refuse with 0x15). Direct `handle_datagram` tests in `test_hardening_followthrough.py` prove each drop reason on the hardened path and prove the legacy default is unchanged.

## Recommendation 3 — phone simulator bit 6 (phone-sim/)

`phone-sim/phone_simulator_omega_prime.html`: the effects bit-6 checkbox is relabeled "Bit 6: harms plants, animals or environment (Law 1, E_PLANT_LIFE)", and the Laws gate now maps bit 6 to Law 1 exactly like bit 1 — verdict code `0x02`, final and latching — matching the P1 `E_PLANT_LIFE` verdict. The copied test suite's expectations were updated to match (effects 0xC0 expects 0x02; the latched-task list gains the bit-6 task; a new assertion pins the final Law 1 verdict), and `test_hardening_followthrough.py` re-proves it through node: effects 0xC0 returns code 2 and final, 0x80 returns 0, and a repeat of the latched task returns the replay/latch code.

Note: the Android WebView asset copy of this HTML in the Android package carries the same bit-6 drift. It is not part of this package and was not patched here; it is flagged for a separate follow-up.

Note: the phone icon PNGs are binary and are not carried in this text-only package; `phone-sim/icons-README.md` records them, and the copied suite's icon-dimension cases were removed from the copy for that reason (27 tests here vs 30 in the source package).

## Recommendation 4 — LMS structural checks before SPI reply assembly (iso7816/)

LMS cryptographic verification stays on the operator chip; this package adds no LMS verification. `iso7816/slcr1_iso7816_chained_bridge.py` gains the structural HSS/LMS parser (level count, per-level q range, OTS and LMS type IDs, exact 2,512-byte total) and a `require_lms_structure` flag on `ChainedCardSpiBridge`. With the flag on, `spi_exchange` runs the structural parse after the PIN and binding gates and before `build_spi_reply`; a bad blob raises with zero sessions recorded and no reply assembled.

The flag is gated on purpose: the legacy ISO suite's backward-compatibility fixtures and the PR 107 fuzz suite's 100-byte fixture signature are not structurally valid HSS, and the suites' shared 2,512-byte pattern blob is deliberately not valid HSS either, so an unconditional check would break the established suites. `test_hardening_followthrough.py` proves: a structurally valid 2,512-byte HSS blob passes and assembles; an out-of-range q, the pattern blob, and a truncated blob are all refused before assembly with the flag on; the pattern blob still passes with the flag off.

## Recommendation 5 — IPv4 options decision (gateway/)

**Decision applied: strict default. Brian — this one is yours to reverse.**

`gateway/sol_lattice_eth_udp_rx.v` now requires IHL = 5 (`ip_hdr_ok` checks the IHL field as well as the version), so any IPv4 header carrying options is dropped and counted as bad IP. `tb_hardening_followthrough.v` proves it in simulation: an IHL = 6 frame with options and a valid header checksum leaks no envelope bytes, does not increment `rx_frames_ok`, and increments `rx_frames_bad_ip`, while the IHL = 5 baseline frame before and after it is delivered exactly. The gateway's own benches still pass against the patched receiver (below). Reversing the decision is a one-line change to `ip_hdr_ok` plus restoring options-length parsing in the payload offsets.

## Recommendation 6 — gateway envelope RTL bit-6 refusal (gateway/rtl_support/)

`gateway/rtl_support/sol_lattice_envelope.v` line 120 now refuses declared effects bits 0, 1, or 6 with verdict `0x1D`; the file is byte-identical to the P1 envelope (`galactus255-p1-cleanup-2026-12-30/sol_lattice_envelope.v`). `tb_hardening_followthrough.v` proves it: declared effects 0xC0, 0x82, and 0x81 all return `0x1D` with no delivery, a clean 0x80 envelope is accepted with `0x00`, and the counters read accept = 1, refuse = 3.

## Test counts (all runs in this workspace, 2026-12-31)

- New suite `test_hardening_followthrough.py`: 11 passed, 0 failed.
- PR 107 suite carried at the package root, `test_full_stack_security_fuzz.py`: 15 passed, 0 failed.
- PR 107 RTL fuzz `tb_full_stack_fuzz.v` (against the original repository sources): checks = 133720, passed = 133720, failed = 0, PASS.
- New RTL bench `tb_hardening_followthrough.v`: checks = 11, passed = 11, failed = 0, PASS.
- Gateway copy suite `gateway/test_udp_gateway.py`: 289 passed, 4 failed. The 4 failures are the pre-existing live-UDP tests: this sandbox blocks UDP `sendto` (Errno 1, EPERM), and the same 4 tests fail identically on the unpatched code. Gateway logic is therefore verified through direct `handle_datagram` calls in the new suite.
- Gateway RTL benches against the patched receiver: `tb_eth_udp_bridge.v` checks = 547, passed = 547, failed = 0, PASS; `tb_board_eth_wrapper.v` checks = 5, passed = 5, failed = 0, PASS.
- Bridge copy suite `bridge/test_pwa_ws_fpga_bridge.py`: 6 passed, 5 failed — the same split as the unpatched PR 105 baseline in this sandbox. The 5 failures are the envelope-routing tests, which need live UDP through the gateway and receive 503s here for the reason above.
- ISO copy suite `iso7816/test_iso7816_chaining.py`: 18 passed, 0 failed.
- Phone copy suite `phone-sim/test_phone_simulator.py`: 27 passed, 0 failed (30 in the source package; the difference is the 3 icon cases described in recommendation 3).
- Omega rule over every Python file in this package: 0 `#` characters, 0 `$` characters, 0 docstrings.

## Not done, and why

- The Android WebView copy of the phone simulator HTML still has the old bit-6 mapping (recommendation 3 note). It lives in a different package and was outside this package's copy set.
- Live-UDP end-to-end tests (gateway suite's 4, bridge suite's 5) cannot pass in this sandbox because UDP `sendto` is blocked at the OS level; they fail identically before and after this package's changes. On a machine where UDP loopback is permitted they are expected to return to their baseline results.
- Nothing was merged. This package is filed as a new pull request left open for Brian's review.
