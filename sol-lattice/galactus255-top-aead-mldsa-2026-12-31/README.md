# Galactus-255 board top: AEAD ^ ML-DSA-87 envelope authentication — 2026-12-31

Design by Brian Joseph Durgin.

Ruling by Brian Durgin, 2026-12-31: both AEAD and ML-DSA-87 verification required at the board top envelope input.

Until this package, the board top's envelope took its authentication from
the AEAD front end alone: in `galactus255_top.v` the envelope's `auth_ok`
was driven by `sol_lattice_aead_rx.out_auth`, and the ML-DSA-87 verify
core (C1, PR #121) reached the envelope only through the WS1 wrapper
(PR #138), which the top did not instantiate. This package implements
the ruling: the envelope at the board top now admits a datagram only if
**both** authentications pass. Neither alone admits a datagram.

## What is built

Three files, all new in this package; no existing file is modified.

- `sol_lattice_envelope_aead_mldsa.v` — a **variant** of the WS1 wrapper
  `sol_lattice_envelope_mldsa` (package
  `galactus255-envelope-mldsa-integration-2026-12-31`, left untouched).
  It instantiates the envelope and the C1 verify core
  `mldsa87_verify_top`, and drives the envelope's auth input with

      auth_ok = aead_auth AND (held ML-DSA-87 verdict)

  where `aead_auth` is the AEAD front end's output auth. The ML-DSA side
  keeps the WS1 one-shot semantics exactly: the verdict is captured into
  a hold register when the core pulses `v_done`; the first `rx_last` on
  the (post-AEAD) byte stream consumes it, so one verification
  authorises exactly one envelope; a new load or verification drops any
  held verdict. Because the AEAD front end emits nothing at all for a
  datagram it refuses (bad tag, replayed nonce, no key), an AEAD-refused
  datagram never reaches the wrapper and does **not** consume the held
  verdict. A plaintext (non-AEAD) datagram is emitted by the front end
  with `aead_auth = 0` and is refused by the envelope's own check order
  (`V_PLAIN` under the default `require_aead = 1`); its `rx_last` does
  consume a held verdict, per the one-shot semantics.
  The variant keeps a test-override path (`auth_override_en` /
  `auth_override_val`) at the variant level, for regression benches
  only, exactly as WS1 specified; it replaces only the ML-DSA term, and
  the wired top ties it off (0).
  The envelope instantiated here is the self-contained-CI copy
  (`galactus255-selfcontained-ci-2026-12-30/rtl/sol_lattice_envelope.v`)
  — the copy wired into `galactus255_top.v` of record, whose bench this
  package updates. (The WS1 wrapper wraps the gateway package's copy;
  the port lists are identical, so the variant drops onto either copy.)

- `galactus255_top.v` — the wired top: a copy of the CI package's top
  with the envelope instantiated through the variant, fed by the AEAD
  front end's stream and `out_auth`. The top's port list is unchanged,
  so `galactus255_board` and its constraints are unaffected. The host
  drives the verify core over the register bus through a new window:
  - `R_ML_CTRL` (0x90, write): bit 0 = load-clear pulse, bit 1 = start pulse.
  - `R_ML_LOAD` (0x91, write): bits [9:8] = load select (0 pk, 1 sig,
    2 msg, 3 ctx), bits [7:0] = byte.
  - `R_ML_LEN` (0x92, write): bits [8:0] = msg_len, bits [23:16] = ctx_len.
  - `R_ML_STATUS` (0x93, read): bit 0 = busy, bit 1 = verdict held
    (auth_ready), bit 2 = held verdict (auth_from_core), bit 3 = core valid.
  The three write registers are added to the top's mapped-write set, so
  verification traffic does not trip the undeclared-access freeze.

- `tb_galactus255_top.v` — the updated top bench of record: a copy of
  the CI package's bench with the envelope section rewritten for the
  ruled behaviour (below). Every other section is the filed bench
  unchanged; its pinned counts change **only** where the ruling changes
  behaviour. (The filed bench was re-run before the update and passes
  its filed 53/53 in this environment.)

## The updated bench

Runner: `test_top_aead_mldsa.py` (pytest, Icarus Verilog). The bench
compiles this package's wired top and updated bench against the CI
package's remaining RTL in place, the CI envelope copy in place, and
the C1 core sources in place. After the AEAD key is sealed, the bench
drives the genuine Wycheproof ML-DSA-87 test-case-1 vectors (public key
2592 bytes, signature 4627 bytes, message `Hello world`, empty context
— the C1/WS1 material) through the top's `R_ML_*` register window, and
sends AEAD-sealed envelopes from the CI bench's filed packet set:

| # | Case | Expected |
|---|------|----------|
| 1 | AEAD-authenticated envelope (`t_ok`), **no** verification | refused `V_AUTH` (0x17) |
| 2 | Envelope to reserved address 0 (`t_dst0`), no verification | refused 0x16 (the address check precedes the auth gate) |
| 3 | Verification with a one-bit-tampered signature, then `c_seq` | verdict held invalid; envelope refused `V_AUTH` |
| 4 | Genuine verification held valid, then `c_tagflip` (bad AEAD tag) | refused at the front end: AEAD fail count 1, the envelope never sees the datagram, last envelope verdict unchanged |
| 5 | Fresh genuine verification, then `c_final` | **accepted** (0x00) |
| 6 | Replay of `c_final` | refused by the AEAD nonce check (nonce refusal count 1) |

Ruled counters and census, pinned in the bench: envelope accept/refuse
**1/3** (was 1/1 under AEAD-only); AEAD front end **4 authenticated /
1 tag failure**; ledger census **4 envelope events** (was 2: the two
`V_AUTH` refusals, the reserved-address refusal, the accept) and
**2 AEAD refusal events** (was 1: tag failure + nonce replay). The
crypto-command census is unchanged (the `R_ML_*` writes do not touch
`galactus_crypto`). Total: **61 checks, all pass** (the filed bench's
53, with the 4 old envelope checks replaced by the 12 above).

## Regressions

All run by the package runner; full output in
`top_aead_mldsa_results_2026-12-31.log`.

- Updated top bench: **61/61**.
- Envelope CI bench (`galactus255-selfcontained-ci-2026-12-30`): **37/37**, unchanged.
- Envelope P1 bench (`galactus255-hardened-v2-p1-bitstream-2026-12-31`): **39/39**, unchanged.
- WS1 integration suite (original wrapper untouched): **9/9**.
- C1 verify suite: **9/9**.

## Synthesis / place-and-route status — stated plainly

Synthesis of the wired board was attempted with the filed flow
(Yosys `synth_ecp5`, top `galactus255_board`, then nextpnr-ecp5 for the
ECP5-85k CABGA381 at the 48 MHz constraint, the P1 package's LPF). It
**does not complete on this machine**: Yosys is killed at this VM's
6 GiB memory cap during the coarse synthesis stage on the ML-DSA-87
verify core's sequencer logic — for the wired board and for the core
standalone, with and without flattening, and with the core's FSM state
signals protected from FSM extraction. No Fmax for the wired top was
obtained, and no bitstream was produced; nothing was flashed. For
reference only: the unwired board's filed P&R stands at 70.07 MHz
against the same 48 MHz constraint (PR #133 record), and the C1 core
was filed simulation-only. A wired-top Fmax needs a larger-memory host;
the RTL itself is simulation-verified end to end by the bench above.

## Scope and limits, stated plainly

- Simulation/RTL only. Nothing here has been flashed or run on silicon.
- The signed message for an envelope is application-defined (the
  envelope wire format carries no signature field); as in WS1, the
  wrapper deliberately does not invent a binding between datagram bytes
  and the verified message. The host presents the message bytes to the
  verify core over the load interface.
- One verification authorises exactly one envelope; a host that wants
  every datagram verified runs one verification per datagram
  (~348,000 cycles each on the C1 core, which is not constant-time).

## Reproduce

```sh
python3 -m pytest -v sol-lattice/galactus255-top-aead-mldsa-2026-12-31/test_top_aead_mldsa.py
```

Requires `iverilog` and `vvp` on PATH. The runner writes simulation
products under the package `build/` folder.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [galactus255_top.v](galactus255_top.v)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_envelope_aead_mldsa.v](sol_lattice_envelope_aead_mldsa.v)
- [tb_galactus255_top.v](tb_galactus255_top.v)
- [test_top_aead_mldsa.py](test_top_aead_mldsa.py)
- [top_aead_mldsa_results_2026-12-31.log](top_aead_mldsa_results_2026-12-31.log)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
