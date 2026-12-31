# Galactus-255 six-surface security audit and hardening report (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Simulation and host-side testing only. Original source folders were read, not modified. Reference inputs were `main` plus the unmerged WebSocket bridge branch `origin/cursor/pwa-ws-fpga-bridge-383a` (PR 105) and the ISO 7816 chaining package that landed as PR 102. No real keys, secrets, or keystores are present. Test AEAD material is derived from the public label `G255-TEST-aead-key`.

## Result summary

| Surface | Pytest marks pass | Pytest marks fail | RTL checks pass | RTL checks fail |
|---|---:|---:|---:|---:|
| 1. WebSocket bridge | 304 | 0 | n/a | n/a |
| 2. UDP-50255 gateway | 711 | 0 | n/a | n/a |
| 3. RMII Ethernet / IPv4 / UDP parser | 3 | 0 | 80 | 0 |
| 4. ISO 7816 chaining and HSS/LMS blobs | 58 | 0 | n/a | n/a |
| 5. 17-byte codec and Eight Laws gate | 774 | 0 | 133640 | 0 |
| 6. Phone simulator PWA and Android WebView | 97 | 0 | n/a | n/a |
| Total | 1947 | 0 | 133720 | 0 |

Pytest collected 15 tests, all passed, seed `20261231`. RTL: Ethernet 80 pass / 0 fail, Eight Laws 133378 pass / 0 fail, envelope 262 pass / 0 fail. Ethernet false accepts 0. Ethernet hang events 0. IPv4 options frames accepted by the current parser: 1.

The hardened guards rejected the red-team cases listed below. Several original surfaces still accept those cases; those gaps are recorded honestly and are not patched in the original folders.

## Severity findings

### High

1. **WebSocket Origin allows a missing or empty Origin.** `pwa_ws_fpga_bridge.py` `origin_allowed(None)` and `origin_allowed("")` both return true. A non-browser client or a stripped Origin header can open `/ws` and `/api/*`. The hardened allowlist rejects missing, empty, and `null` origins.
2. **WebSocket receiver has no payload cap.** `ws_recv` trusts the 16-bit or 64-bit length and calls `recvn` for that many bytes. An oversized frame can exhaust memory. The hardened parser caps frames at 8192 bytes.
3. **UDP gateway does not verify ChaCha20-Poly1305 tags.** `sol_lattice_udp_gateway.parse_envelope` checks magic, version, flags, reserved bits, and length, then forwards AEAD datagrams. A one-bit tag flip still parses as AEAD and is forwarded. Tag verification lives in the codec and on the chip, not in the gateway. The hardened inbound path opens AEAD and refuses authentication failure.
4. **ISO 7816 bridge reassembles signatures and does not verify LMS.** A 2512-byte blob with a flipped Merkle node or OTS byte is returned if the card delivers it. Length and chain limits hold. Cryptographic verification remains the operator-chip / `lms_verify` job. The hardened parser rejects truncated, oversized, bad Nspk, bad type, and out-of-range OTS index `q`, and still cannot detect a same-length Merkle bit flip without the public key.

### Medium

5. **WebSocket Origin treats every localhost and 127.0.0.1 port as trusted**, including `http://localhost:1` and `https://127.0.0.1:8755`. Subdomain tricks such as `https://briand79.github.io.evil.example` are already refused. The hardened allowlist is exact-match only.
6. **Unmasked client WebSocket frames are accepted** by the original `ws_recv`. RFC 6455 requires client masking. The hardened parser requires the mask bit.
7. **No WebSocket or UDP rate limiter** on the original bridge or gateway. Floods are processed until the process stalls. The hardened sliding-window token bucket refused 15 of 20 WS attempts at capacity 5 and 7 of 10 UDP attempts at capacity 3.
8. **Original JSON handling is unbounded.** `json.loads` on WebSocket and POST bodies has no depth or size cap. Deep nesting is accepted by the original path. The hardened parser caps 8192 bytes, depth 8, 64 keys, and 64 list items.
9. **UDP gateway `allow_loopback=True` skips IP-to-node matching.** A loopback sender can present any envelope src/dst. The hardened path requires band IP match unless loopback is explicitly enabled.
10. **No gateway nonce or sequence replay cache.** Replayed datagrams are forwarded again. The hardened LRU cache refused a repeated `(src, nonce, seq)` tuple and stayed bounded at capacity 8 in the eviction test.
11. **Phone simulator Eight Laws still labels bit 6 as reserved** and returns verdict `0x08`. P1 RTL treats bit 6 as `E_PLANT_LIFE`, Law 1 final `0x02`, latched. The PWA therefore disagrees with the P1 gate. The PWA still refuses the bit, so this is a verdict-mapping drift rather than a grant.
12. **Ethernet parser accepts IPv4 options** when IHL is 6, the header checksum is valid, and UDP/IP lengths agree. Fragmented packets, bad FCS, runts, jumbos, truncated frames, and length mismatches were dropped with zero leaked payload bytes. Options acceptance is a policy gap, not a hang.

### Low

13. Original WebSocket and HTTP error paths echo exception text to the client. The hardened sanitizer strips markup and control characters and caps length at 160.
14. Android WebView enables JavaScript and file access for `file:///android_asset/` and does not install a `JavascriptInterface`. Navigation is limited to the asset prefix. That is appropriate for a local simulator and still depends on the PWA CSP and `textContent` rendering.
15. The Ethernet-gateway copy of `sol_lattice_envelope.v` still tests only effects bits 0 and 1 for Law refusal. The P1 envelope used in this RTL campaign also refuses bit 6 with verdict `0x1D`.

## Surface notes

### 1. WebSocket bridge

Red-team cases: spoofed origins, null origin, subdomain bypass, unmasked frames, truncated headers, reserved RSV bits, oversized 64-bit lengths, invalid control frames, malformed JSON, deep nesting, non-UTF-8, flood bursts. Original Origin logic already rejects most subdomain spoofs. Hardened Origin, frame, JSON, rate, and error guards passed every mark.

### 2. UDP-50255 gateway

Red-team cases: lengths 0..28, oversized datagrams, bad magic, bad version, reserved flag bits, AEAD tag flips, nonce replay, rate floods, Sol 0, node 256, spoofed band IPs, 256 random datagrams, and a 400-iteration mixed campaign. Original framing checks refused truncated, oversized, bad magic, and bad version. Original AEAD tag tamper was not detected at the gateway. Hardened AEAD, replay, rate, and IP-match checks passed.

### 3. Ethernet RTL

`tb_full_stack_fuzz.v` drove `sol_lattice_eth_udp_rx.v` with a good baseline, truncated frames, runts under 64 bytes, 1600-byte jumbos, bad FCS, more-fragments, fragment offset, IHL=6 options, UDP length mismatch, IP length mismatch, Sol 0 source, minimum-IFG bursts, 64 random malformed frames, and a recovery good frame. False accepts 0. Hang events 0. Options accepted 1.

### 4. ISO 7816 and HSS/LMS

The landed chaining bridge reassembled a 2512-byte signature in five frames, refused infinite `0x61` chains, refused oversized bodies, aborted and wiped on card pull at frames 1..5 plus 32 random pull points, and treated `Le=0x00` as 256 remaining. Hardened chain validation refused empty `0x61` frames and chains longer than 16. Hardened LMS parsing accepted a well-formed 2512-byte H10/W4 blob, accepted a same-length Merkle bit flip as structurally valid, and refused an out-of-range `q`.

### 5. Wire codec and Eight Laws

Python walked node IDs 0..255 and all 256 effects values. Sol 0 was refused. Law 0 bit 0 mapped to `0x01`. Law 1 bits 1 and 6 mapped to `0x02`. Undeclared effects mapped to `0x20`. RTL submitted every task id 0..255 with clean declared effects, then reset and submitted every effects value on every task id with full quorum and operator approval. Law 0 and Law 1 never granted. Clean retry after a final denial returned latched `0x03`. Flag combinations of all-stop, frozen, and operator approval could not bypass Law 0 or Law 1. Envelope RTL refused Sol 0 source `0x15`, Sol 0 destination `0x16`, and Law bits including `E_PLANT_LIFE` with `0x1D`.

### 6. PWA and WebView

The PWA CSP is `default-src 'none'` with `textContent` rendering and no `innerHTML`, `document.write`, or `eval`. XSS payloads were escaped by the hardened sanitizer. Android asset HTML matches that pattern. Residual issue: PWA bit 6 remains labeled reserved.

## Green-team guards

`hardened_ws_udp_guards.py` provides:

- exact-match Origin allowlist and CORS helper
- WebSocket frame parser with mask requirement and 8192-byte cap
- bounded JSON parser
- sliding-window per-peer token bucket
- bounded LRU nonce/replay cache
- constant-time MAC and PIN comparison
- strict 17-byte envelope validator, including Sol 0 and Law bits 0, 1, and 6
- ChaCha20-Poly1305 open with tag verification
- ISO 7816 chain-depth and size validator, including `Le=0x00`
- HSS/LMS 2512-byte structural parser
- HTML and telemetry sanitizer plus safe error text

These guards are a drop-in defensive library. They do not alter the original bridge, gateway, RTL, card bridge, or PWA.

## Recommendations

1. Make the live WebSocket bridge use the exact Origin allowlist, reject missing Origin, require masked frames, cap payload size, and add a per-peer rate limit.
2. Verify ChaCha20-Poly1305 tags, nonce replay, and source IP binding in the UDP gateway before forwarding.
3. Align the phone simulator Eight Laws bit 6 with P1 `E_PLANT_LIFE` verdict `0x02`.
4. Keep LMS cryptographic verification on the operator chip; add the structural 2512-byte checks before SPI reply assembly.
5. Decide whether IPv4 options should be accepted; if not, require IHL equal to 5 in the Ethernet parser.
6. Align the Ethernet-gateway envelope RTL with the P1 bit-6 Law 1 refusal.

## Reproduce

```sh
python3 -m pytest -v sol-lattice/galactus255-security-fuzz-hardening-2026-12-31/test_full_stack_security_fuzz.py
iverilog -g2005 -o /tmp/tb_full_stack_fuzz.vvp \
  sol-lattice/galactus255-security-fuzz-hardening-2026-12-31/tb_full_stack_fuzz.v \
  sol-lattice/galactus255-eth-udp-gateway-2026-12-30/sol_lattice_eth_udp_rx.v \
  sol-lattice/galactus255-p1-cleanup-2026-12-30/eight_laws_gate.v \
  sol-lattice/galactus255-p1-cleanup-2026-12-30/sol_lattice_envelope.v
vvp /tmp/tb_full_stack_fuzz.vvp
```

Expected pytest: 15 passed. Expected RTL: `TB_FULL_STACK_FUZZ RESULT checks=133720 passed=133720 failed=0` and `TB_FULL_STACK_FUZZ PASS`.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
