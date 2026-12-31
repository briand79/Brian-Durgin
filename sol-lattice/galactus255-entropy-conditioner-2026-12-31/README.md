# Galactus-255 entropy conditioner and health tests — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse.

Item C10 of the Galactus-255 chip coding inventory. `galactus_crypto.v`
takes its boot nonce from an `entropy_in` input (128 bits) that its own
header calls a board placeholder, and `galactus255_board.v` feeds that
input from a free-running placeholder LFSR. This package builds the
missing piece beside that interface: a health-tested, hash-conditioned
path from a raw bit source to that `entropy_in` input.

## The boundary, plainly

The conditioner and the health tests in this package are real coding.
The entropy source in this package is a simulation model only — a
seeded LFSR standing in for the board source, labelled as a model in
its own header and everywhere it is mentioned. A seeded LFSR is fully
predictable. Real entropy is silicon: a physical noise source on the
chip, characterised per SP 800-90B, is build mode, not coding, and
nothing in this package creates real entropy.

## What is built

| Module | Role |
| --- | --- |
| `entropy_source_model.v` | Simulation model only: the board placeholder 128-bit LFSR (taps 127, 125, 100, 98, board seed), shifted out MSB first, one bit per accepted clock |
| `entropy_health_tests.v` | SP 800-90B-style online health tests: repetition count test (fault at 32 consecutive identical bits) and adaptive proportion test (1024-bit windows, fault when the first-bit target count exceeds 600) |
| `entropy_conditioner.v` | Conditioner and blocker: packs health-passed bits into 1024-bit blocks (exactly one adaptive-proportion window each), conditions each block with SHA-256, and blocks all output on a sticky health fault |
| `sha256_stream.v`, `sha256_core.v` | The repository's own SHA-256 (FIPS 180-4), copied unchanged from `galactus255-eth-udp-gateway-2026-12-30/rtl_support/` — the same convention `galactus_crypto` uses for its digests |
| `tb_entropy_conditioner.v` | Icarus Verilog bench covering the healthy, stuck-at and biased cases |
| `test_entropy_conditioner.py` | Omega-clean pytest runner driving Icarus Verilog and the Python reference |

Conditioning definition (this package's, matched bit for bit by the
Python reference in the runner):

```
conditioned = SHA-256("G255/ENTROPY/v1" || 0x00 || raw_block_128_bytes
                      || block_counter_32_bit_big_endian)
entropy_in  = conditioned[255:128]
```

The block counter starts at 0 after reset and increments per released
block. No conditioned output is released before the adaptive-proportion
window that produced it has passed, and a health fault discards any
partial or faulted block, drops `raw_ready`, and suppresses `out_valid`
until reset or `clear_fault`.

The health-test cutoffs are prototype parameters in the SP 800-90B
form (section 4.4), not a 90B validation: a real source would have its
cutoffs derived from measured min-entropy, which is a silicon
characterisation step.

## Tests

Runner: `test_entropy_conditioner.py` (pytest, drives `iverilog`).
The Verilog bench reports 23 checks, 23 passed, 0 failed:

- Healthy model source: two conditioned blocks released, no fault,
  both adaptive-proportion windows pass, exactly 2048 raw bits seen,
  `entropy_in` equals the top half of the first digest, and the second
  digest differs (block counter).
- Stuck-at source (constant 1): the repetition count test trips, the
  sticky fault rises, `raw_ready` blocks, zero conditioned output;
  `clear_fault` re-arms the input and alternating bits pass.
- Biased source (repeating `1110`, 75 percent ones): the adaptive
  proportion test trips at the end of the first window with a target
  count of exactly 768 of 1024, the faulted block is discarded, zero
  conditioned output.

The pytest suite (5 tests) additionally checks the conditioner against
a Python-side reference computation of the same conditioning: a Python
replica of the model LFSR packs its first 1024 bits, hashes them with
`hashlib.sha256` under the definition above, and the result agrees
exactly with the RTL digest for block 0
(`b0cf98577cf7d155661464bff905e9ced3406dc875004d8db1c95162c67f9070`)
and for block 1 (counter 1, the model's second 1024 bits). It also
verifies the two copied SHA-256 files are byte-identical to the
repository originals, the model statistics that keep it inside the
health cutoffs (501 ones in the first window, longest run under 32),
and that the model-vs-real-entropy boundary is stated in the package.
Full output: `entropy_conditioner_results_2026-12-31.log`.

## Scope and limits, stated plainly

- Paper/simulation only. Nothing here was synthesized, placed, routed,
  flashed, or run on a board, and no physical entropy source exists in
  this package.
- Wiring `entropy_conditioner.entropy_in` into `galactus_crypto` in
  place of the board LFSR is a separate step and is not done here; no
  existing file is changed. The two SHA-256 files are unchanged copies.
- The model LFSR must never be used as entropy in any real system.

## Reproduce

```sh
python3 -m pytest -v sol-lattice/galactus255-entropy-conditioner-2026-12-31/test_entropy_conditioner.py
```

Requires `iverilog` and `vvp` on PATH.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 10 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [entropy_conditioner.v](entropy_conditioner.v)
- [entropy_conditioner_results_2026-12-31.log](entropy_conditioner_results_2026-12-31.log)
- [entropy_health_tests.v](entropy_health_tests.v)
- [entropy_source_model.v](entropy_source_model.v)
- [README.md](README.md)
- [sha256_core.v](sha256_core.v)
- [sha256_stream.v](sha256_stream.v)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_entropy_conditioner.v](tb_entropy_conditioner.v)
- [test_entropy_conditioner.py](test_entropy_conditioner.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
