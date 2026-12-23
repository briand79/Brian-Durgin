# Rank 5 STM32 Bare-Metal Firmware, Host-Simulated

Plane Base Omega firmware logic for the STM32 bare-metal paper default, built and tested on the host only.

Honest status: this is host-simulated firmware logic. Nothing here was flashed, deployed, manufactured, ordered, or run on STM32 hardware. No board, chip, SE050, or Nitrokey was touched. The driver layer is a host mock with real in-memory behavior, standing in for hardware registers and devices that do not exist yet in this build.

Keys and signing: private keys are USER_SUPPLY and hardware-born. This code contains no key generation and no signing function. Secure update verifies a supplied ML-DSA-87 public key against a supplied signature and fails closed with FW_ERR_USER_SUPPLY when no public key is supplied. The SE050 mock records and checks a public-key fingerprint only. The Nitrokey mock records distinct operator approvals per digest and counts them toward quorum only.

## Build and test

Run from this directory:

    make test

That compiles with gcc, C11, -Wall -Wextra -Werror, AddressSanitizer, and UndefinedBehaviorSanitizer, then runs every test as its own process through run_tests.py and writes results.json. The compiler and sanitizer selection are configurable; for Windows toolchains without sanitizer runtimes, run `make test SANITIZERS=` to run the same functional suite without instrumentation. `results.json` records the sanitizers actually selected.

    make clean

removes the build directory and results.json.

## What is implemented

Every function below is a full implementation with real logic. There are no placeholder functions, no stub returns, and no do-all wrappers.

- src/hash.c: SHA-256 one-shot and streaming, constant-time hash comparison, CRC32.
- src/zeroize.c: volatile wipe with a compiler barrier, zero check, wipe-and-verify.
- src/watchdog.c: windowed watchdog. A kick before the minimum window faults as early, a kick or check after the maximum window faults as late, and a faulted watchdog stays faulted.
- src/laws.c: Eight Laws action gate. Harm to Earth or humans, harm to plant life, animals, or environment, unsigned orders, self-preservation override, information tamper, and hidden action are denied. Unknown flags are invalid.
- src/drivers.c: host mocks with real behavior. UART transmit and receive buffers with overflow rejection. GPIO direction and level state. NOR flash model with erased state 0xff, bit-clearing write rules, erase, bounds checks, and write-fault injection. SE050 public-key fingerprint provisioning and checking. Nitrokey distinct-operator approval recording, counting, and zeroizing clear. Key-value storage with overwrite, erase-and-zeroize, and zeroize-all.
- src/bootloader.c: A/B slots over the flash mock. Install erases, writes, hashes, seals metadata with CRC32, and verifies. Pending slot selection counts boot attempts and rolls back to the confirmed slot after 3 unconfirmed boots. A corrupted pending image or corrupted metadata falls back to the confirmed slot and reports the corruption. Confirming a slot makes it active and raises the anti-rollback minimum version. Installing below that minimum is refused.
- src/mldsa87_verify.c and src/keccak.c: real ML-DSA-87 signature verification with SHAKE128 and SHAKE256, carried from the c_crypto verify path in this same advanced-coding set, with the signing and key-generation entry points removed rather than stubbed.
- src/secure_update.c: update state machine, idle to receiving to verifying to ready-to-apply to applied, with rejection on any failed gate. Gates in order: manifest length match, anti-rollback version strictly greater than current, SHA-256 image hash match, signature present, ML-DSA-87 verification against the supplied public key, quorum at least 7 of 11, and tests-passed flag set. Apply re-checks the hash, installs into the inactive slot, and marks it pending for the bootloader.
- src/main_loop.c: main state machine, init to selftest to idle to running to update-pending, plus fault and zeroized states. Selftest pass arms the watchdog. Tick checks the watchdog and faults on timeout, wiping the held secret. Actions are accepted only while running and only when the Eight Laws gate passes. The zeroize event wipes and verifies the secret and disarms the watchdog.

Change control follows the standing ruling: no update applies without quorum plus passing tests, on top of hash and signature verification.

## Tests

56/56 functional tests passed on 2026-12-21 with `make test SANITIZERS=`.
The current Windows toolchain lacks the ASan/UBSan runtime libraries, so this
run was uninstrumented and is not sanitizer coverage. Use the default
`make test` on a host with those runtimes. Coverage includes known-answer
SHA-256 and CRC32 vectors, streaming hash equivalence, zeroize verification,
watchdog early, late, timeout, invalid-window, and unarmed cases, Eight Laws
denial cases, UART overflow, GPIO direction rules, NOR flash write rules and
fault injection, SE050 fingerprint match, mismatch, and absence, Nitrokey
approval counting, duplicate denial, absence, and clear, storage overwrite,
erase, and zeroize-all, bootloader confirm, pending switch, boot-count
rollback, image corruption fallback, metadata corruption, no-bootable-slot,
and anti-rollback install refusal, direct ML-DSA-87 verification against a
real test vector plus wrong-message rejection, and secure update acceptance
with a real ML-DSA-87 signature plus rejection for bad hash, missing
signature, tampered signature, missing public key, quorum of 6, tests not
passed, rollback version, and apply-before-ready, and main-loop running, law
denial, watchdog-timeout fault with secret wipe, zeroize event, invalid
transitions, and the full update-pending flow.

The ML-DSA-87 test vector in tests/mldsa87_test_vector.h is test data only. It is not a production key, and no production key exists in this directory.

## What this is not

Not flashed. Not deployed. Not hardware-tested. Not a manufacturing package. Porting to a real STM32 means replacing the host-mock driver layer with register-level drivers, supplying hardware-born keys on Brian's hardware, and re-running this same logic against the board. That step is fabrication and deployment, which stay next and not done until Brian orders them.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 3 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [include/](include/README.md)
- [src/](src/README.md)
- [tests/](tests/README.md)

## Manifest

- [Makefile](Makefile)
- [README.md](README.md)
- [results.json](results.json)
- [run_tests.py](run_tests.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
