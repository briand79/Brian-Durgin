# B Network and Crypto — Plane Omega Prime SOL Lattice — 2026-12-15

**Historical network snapshot:** this package's 10.255 WireGuard generator
predates the [10.99 record](../../../../cheat-sheets/CHEAT_SHEET_GATEWAY_WIREGUARD_10_99_2026-12-19.md).
Do not treat its generated addresses as the current network configuration.

Local package only. No Drive upload, no master edit, no fabrication, purchase, deployment or posting. No connection to today's networks. Keys, endpoints and certificates are USER_SUPPLY and must be born on Brian's own hardware.

## Status, honestly

Code and loopback tests are done below. Real nodes, real keys, real certificates, a live WireGuard hub, ML-DSA-87 signing and AES-256-GCM sealing of lattice traffic are not done and are refused in this build until Brian's hardware supplies them. The frame digest is a SHA-256 simulation integrity check, not a signature.

## What is built

- `sol_core.py` — UDP 50255, Sol Act 0 refused as never routable, Acts 1–255 in the six bands of record (command 1–15, monitoring 16–95, intervention 96–165, restoration 166–215, protection 216–245, science 246–255), Act 256 loopback only, Eight Laws gate, zero barrier sectors observation only with control and SCADA payloads refused, loopback-only bind enforcement.
- `envelope.py` — binary frame, 42-byte header, widened approval field: up to 64 distinct approvers, so frames carry more than 7 approvals; critical frames require at least 7 distinct approvals (7-of-11 quorum floor). Strict parser: magic, version, law, flags, acts, payload cap 65,536 bytes, digest, signature length 0 in simulation or 4,627 bytes ML-DSA-87 length, no trailing bytes.
- `sol_frame.h` / `sol_frame.c` — C mirror of the frame parser, including approval widening and the critical quorum. A Python-encoded 11-approval frame was cross-parsed by the C parser in testing.
- `daemon.py` — node daemon on real UDP and TCP sockets, loopback only; default UDP port 50255, tests bind ephemeral loopback ports. Dispatch checks law, destination act, persisted replay, timestamp freshness, control and SCADA refusal, zero barrier observation records, all-stop as a signal (not an act address), time echo, ledger replication request and response, receipts. Non-loopback bind is refused.
- `replay_store.py` — persisted replay store with atomic write, fsync, checksum and backup recovery; timestamp freshness window 120 seconds; replayed nonces refused across restarts.
- `ledger.py` — hash-chained append-only ledger, fsync per entry, crash recovery that truncates a torn tail and refuses mid-file corruption, replication export and idempotent apply with gap and fork refusal.
- `time_sync.py` — four-timestamp offset and delay estimation, median offset, skew estimate, offset and delay bounds, monotonic corrected clock. Samples are supplied or exchanged by loopback echo; no external time service is contacted.
- `crypto_layer.py` — ML-DSA-87 and AES-256-GCM library integration layer. It probes the local OpenSSL through its C library, reports the detected version and backend availability, and checks AES-256-GCM against a published known-answer vector. Real signing, verification, sealing and opening refuse while keys are USER_SUPPLY, and still refuse without an attached hardware token.
- On Windows, the backend probe checks the Python DLL directory and `PATH` for OpenSSL 3 or 4 `libcrypto` DLLs.
- `mtls.py` — enrolment request, 3-approver approval, certificate recording, revocation with reason and approvers, revocation list text, peer verification against enrolment, revocation and expiry, OpenSSL request config generation, and an mTLS context builder (TLS 1.3 minimum, certificate required) that refuses USER_SUPPLY certificate, key or CA paths. Issuing a certificate is refused; the CA stays on Brian's hardware.
- `wireguard.py` — WireGuard hub and peer configuration generation only. Private and preshared keys and endpoints are USER_SUPPLY placeholders; supplied public keys are validated as 32-byte base64; each peer is allowed only its own tunnel address. WireGuard listen port defaults to 51820 so lattice UDP 50255 rides inside the tunnel. Applying a configuration is refused; no network is changed.
- `key_ceremony.py` — key-ceremony tooling for Brian's hardware: ordered steps, at least 3 witnesses at the witness, generation and closing steps, hash-chained transcript, public-key fingerprint recording. It generates no private key, accepts no private key, seed, password or PIN, and requires a hardware-generation attestation before the generation step can advance.
- `fuzz_parser.py` — deterministic bounded parser fuzz harness: bit flips, truncations, extensions, splices and random bytes against the frame parser; only clean frame refusals are allowed.

## Tests run

- Python: 25 tests passed, 0 failed (`python3 -m unittest test_b_network_crypto`). Covers bands, Sol and loopback refusal, law gate, zero barrier, approval widening at 7, 11, 32 and 64 approvals, quorum and duplicate refusal, tamper refusal, persisted replay and backup recovery, ledger replication, fork refusal and torn-tail crash recovery, time sync bounds, crypto backend probe and AES-256-GCM known-answer vector, USER_SUPPLY sign and seal refusal, mTLS enrolment and revocation, WireGuard generation-only refusal to apply, key ceremony with no key generation, real UDP and TCP loopback daemon traffic with replay, control, stale-timestamp, replication, time echo, all-stop and restart persistence, and a 3,000-iteration fuzz inside the suite.
- C: 9 checks passed, 0 failed (`gcc -std=c11 -Wall -Wextra -Werror -O2 -o /tmp/test_sol_frame test_sol_frame.c sol_frame.c`).
- Bounded fuzz run: 20,000 iterations, 34 accepted, 19,966 refused, 0 crashes, seed 20261215 (`python3 fuzz_parser.py 20000`). Accepted cases are mutations that leave a structurally valid, digest-matching frame, such as a truncation to full length.
- Windows/MSYS2 validation on 2026-12-21 passed those 25 Python tests, 9 C checks and 20,000 fuzz iterations in both package copies. The OpenSSL probe now locates versioned libcrypto DLLs from the Python DLL directory or `PATH`.
- The loopback UDP helper retries bounded `ConnectionRefusedError` and `ConnectionResetError` cases; on Windows, a closed/rebinding UDP listener may surface as a reset. Tests use loopback only, not external network endpoints.

## Run

```text
bash run_tests.sh
```

## Limits before real use

Brian's hardware must generate and hold the ML-DSA-87, AES-256-GCM, WireGuard and mTLS keys; certificates and endpoints are USER_SUPPLY. An ML-DSA-87 backend (OpenSSL 3.5 or later, or liboqs) must be present where verification runs. Live nodes, hub deployment, outside audit and certification remain ahead. Zero barrier stays observation only: no utility control, no SCADA, no connection to today's utility, postal, telephone, financial, transport or emergency networks.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 19 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [ADDENDUM_B_NETWORK_CRYPTO_2026-12-15.md](ADDENDUM_B_NETWORK_CRYPTO_2026-12-15.md)
- [crypto_layer.py](crypto_layer.py)
- [daemon.py](daemon.py)
- [envelope.py](envelope.py)
- [fuzz_parser.py](fuzz_parser.py)
- [key_ceremony.py](key_ceremony.py)
- [ledger.py](ledger.py)
- [mtls.py](mtls.py)
- [persist.py](persist.py)
- [README.md](README.md)
- [replay_store.py](replay_store.py)
- [run_tests.sh](run_tests.sh)
- [sol_core.py](sol_core.py)
- [sol_frame.c](sol_frame.c)
- [sol_frame.h](sol_frame.h)
- [test_b_network_crypto.py](test_b_network_crypto.py)
- [test_sol_frame.c](test_sol_frame.c)
- [time_sync.py](time_sync.py)
- [wireguard.py](wireguard.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
