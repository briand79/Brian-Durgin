# Nitrokey Count — Paper of Record (2026-12-19)

Brian Durgin design. Paper only. Nothing ordered.

## Bench set (from rulings record)
- Nitrokey HSM 2: 2
- Nitrokey 3: 3
- Bench total: 5 devices

## Full quorum
- Seats: 11
- Required approvals: 7-of-11
- Bench set covers 5 of 11 seats for bring-up testing
- Remaining 6 seats: device type split not yet ruled by Brian — not invented here
- Duplicate slots rejected, attested slots only, fail-closed on tamper / all-stop / no-quorum
- Keys hardware-born on Nitrokey hardware only, USER_SUPPLY, never supplied by Muse
- Steward quorum keys never commingled with routine host/node runtime tokens
- ML-DSA-87 (FIPS 204) / AES-256-GCM envelope governance

## Status
- Count paper filed. No devices ordered, enrolled, or provisioned.
- Brian ruling still needed: HSM 2 vs Nitrokey 3 split for the remaining 6 full-quorum seats.
