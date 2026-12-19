# Omega UDP Nonce Fix — 2026-12-19

## Bug
Nonce mismatch: the receiver must verify with the nonce carried in the frame header. Regenerating or re-deriving a nonce at verify time (the salt is not transmitted) makes every valid frame fail, and a tampered nonce must fail closed.

## Fix
- One nonce field in the header, derived at build time by HMAC over src/dst/seq/salt.
- Tag is HMAC-SHA256 over the full header (nonce included) plus payload.
- Receiver recomputes the tag with the transmitted nonce; mismatch returns NONCE_MISMATCH.
- Replay cache keyed by (src_act, nonce); sequence must increase per source.
- Subnet gate: source must be loopback (local test), WireGuard 10.99.0.0/16, or a band subnet. 10.255 and public sources refused.
- Sol 0 refused as source or destination. Act 256 loopback refused as source or destination. Acts outside 1-255 refused.
- Port of record 50255 in header. Clean code: no comments, docstrings, prints, hashtags, or dollar signs. Actual commands, no placeholders.

## Tests
python3 -m unittest test_omega_udp_frame -v
9 tests OK: valid localhost frame, nonce tamper NONCE_MISMATCH, replay REPLAY_REFUSED, subnet forbidden (10.255, public), subnet allowed (10.99, bands), Sol 0, Act 256, seq rollback, truncated.

## Honest limits
- Sandbox blocks UDP sendto even on 127.0.0.1 (PermissionError). Localhost exchange tries UDP 127.0.0.1 first and falls back to an AF_UNIX datagram socketpair, labeled unix_datagram_fallback_udp_sendto_blocked. No external send was made.
- HMAC tag is a simulation stand-in. Real envelope remains ML-DSA-87 / AES-256-GCM with hardware-born keys USER_SUPPLY. Paper/simulation only, SOC 2 not compliant, nothing flashed/posted/ordered.
