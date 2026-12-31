# Galactus-255 envelope / ML-DSA-87 integration — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse.

WS1 of the 2026-12-31 workstream: wire the C1 on-chip ML-DSA-87 verify
core (package `galactus255-mldsa87-verify-2026-12-31`, PR #121) into
`sol_lattice_envelope`, whose signature check until now was the external
`auth_ok` input its own header calls a simulation stand-in.

## What is built

One new module, `sol_lattice_envelope_mldsa.v`, and nothing else in the
design. It instantiates the envelope of record
(`galactus255-eth-udp-gateway-2026-12-30/rtl_support/sol_lattice_envelope.v`,
the copy wired into `galactus255_top.v`) together with
`mldsa87_verify_top`, and drives the envelope's `auth_ok` port from the
verify core's verdict. **No existing file is edited by this package** —
the integration is purely additive, and the other filed envelope copies
(self-contained CI, P1 bitstream) share the identical port list, so the
same wrapper drops onto them unchanged.

How it works:

- The host loads public key, signature, message and context into the
  verify core over the core's own byte-load interface (exposed on the
  wrapper as `v_load_*`), sets `v_msg_len` / `v_ctx_len`, pulses
  `v_start`.
- When the core pulses `v_done`, the wrapper captures `v_valid` into a
  one-shot hold register (`auth_ready` / `auth_from_core`).
- The envelope samples its auth input with the last byte of a datagram;
  the first `rx_last` after a verification consumes the held verdict, so
  one verification authorises exactly one envelope. A stale verdict
  cannot authorise a later datagram, and starting a new load or
  verification drops any held verdict.
- With no verdict held, the envelope sees auth = 0 and refuses with
  `V_AUTH` — the same refusal it gave when the external input was low.

## The auth_ok disposition

The external `auth_ok` input is **gone from the real path**: inside this
wrapper the envelope's auth port is driven only by the verify core (or
the override below). It is kept in exactly one place — the wrapper's
`auth_override_en` / `auth_override_val` test inputs — for one stated
reason: the envelope's existing regression benches exercise dozens of
packets, and running a ~348,000-cycle ML-DSA verification per packet
would make that regression impractical. With `auth_override_en = 1` the
envelope's auth input is `auth_override_val`, so envelope checks can run
through the integrated wrapper directly. The override is not connected
to the verify core and cannot make the core report a signature valid;
on the real path `auth_override_en` is tied 0. The integrated bench
tests the override in both directions and confirms the real path refuses
an envelope when the override is released and no verification has run.

One design point stated plainly: the envelope wire format carries no
signature field, and the signed message for an envelope is
application-defined. This wrapper deliberately does not invent a binding
between datagram bytes and the verified message; the host presents the
message bytes to the verify core over `v_load_*` (sel 2), exactly as for
the standalone core.

## Tests

Runner: `test_envelope_mldsa_integration.py` (pytest, Icarus Verilog).
9 tests, all pass. Full output:
`envelope_mldsa_integration_results_2026-12-31.log`.

- **Envelope's existing suites, unchanged** (2 tests): the
  self-contained-CI envelope bench passes its filed 37 checks and the P1
  bitstream envelope bench passes its filed 39 checks, each compiled
  against its own filed envelope copy — 76 checks, 0 failures.
- **C1 verify suite, unchanged** (1 test): the C1 package's own pytest
  suite passes 9/9 (5 SHAKE sponge cases, the NTT bench over 256
  coefficients, 6 full verifications, vector lengths).
- **Integrated path** (6 tests × 5 checks = 30 checks): every C1 verify
  case is run through the wrapper — load, verify, then present an
  otherwise-valid envelope. The genuine Wycheproof ML-DSA-87 case
  (test case 1, key ML_DSA_87_1, message `Hello world`, empty context)
  is **accepted and delivered** by the envelope. Every rejection case is
  refused by the envelope with `V_AUTH`: one-bit tampered signature,
  wrong message, corrupted hint offset (200 > omega), z-norm violation,
  and the valid signature presented with a non-empty context. Each run
  also checks: an envelope with no verification at all is refused
  `V_AUTH`; the core verdict is captured by the hold register; a second
  envelope without a new verification is refused `V_AUTH` (one-shot);
  and the test override accepts with 1 and refuses with 0.

## Scope and limits, stated plainly

- Simulation/RTL only. Nothing here has been synthesised, placed,
  routed, flashed, or run on silicon. This is simulation/RTL only —
  nothing has run on silicon.
- Filed vector coverage is the same single published valid signature
  plus derived rejection cases as the C1 package, not the full
  Wycheproof or ACVP sets.
- The wrapper is a new top level; `galactus255_top.v` is not rewired by
  this package, and no existing file is changed.

## Reproduce

```sh
python3 -m pytest -v sol-lattice/galactus255-envelope-mldsa-integration-2026-12-31/test_envelope_mldsa_integration.py
```

Requires `iverilog` and `vvp` on PATH. The runner writes simulation
products under the package `build/` folder.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 6 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [envelope_mldsa_integration_results_2026-12-31.log](envelope_mldsa_integration_results_2026-12-31.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_envelope_mldsa.v](sol_lattice_envelope_mldsa.v)
- [tb_envelope_mldsa.v](tb_envelope_mldsa.v)
- [test_envelope_mldsa_integration.py](test_envelope_mldsa_integration.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
