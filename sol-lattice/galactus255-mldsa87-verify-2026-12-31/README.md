# Galactus-255 ML-DSA-87 verify RTL core — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse.

Brian ruled on 2026-12-31 that ML-DSA-87 signature verification goes on
the Quantum Nine Prime / Galactus-255 chip itself. Until now the envelope
RTL (`sol_lattice_envelope.v`) took signature verification as an external
`auth_ok` input, described in its own header as a simulation stand-in.
This package is the on-chip replacement for that stand-in: a complete
ML-DSA-87 (FIPS 204) **verify-only** core in Verilog. No key generation,
no signing.

## What is built

| Module | Role |
| --- | --- |
| `keccak_f1600.v` | Keccak-f[1600] permutation, one round per clock |
| `shake_sponge.v` | Byte-serial sponge: SHAKE128 (rate 168), SHAKE256 and SHA3-256 (rate 136), FIPS 202 padding |
| `ntt_zeta_rom.v` | NTT root powers `1753^bitrev8(k) mod 8380417`, k = 0..255 |
| `poly_ram.v` | Shared coefficient RAM, 8192 x 23 bits |
| `ntt_engine.v` | In-place 256-point forward / inverse NTT over Z_8380417 |
| `mldsa87_verify_top.v` | Full verify pipeline and host interface |

The top level runs the whole FIPS 204 verification (Algorithm 3,
internal interface, pure mode): public-key and signature unpacking,
the `||z||inf < gamma1 - beta` check, hint-encoding validity (offsets
monotone and at most omega = 75, indices strictly increasing per
polynomial, unused index bytes zero), `tr = SHAKE256(pk)`,
`mu = SHAKE256(tr || 0x00 || len(ctx) || ctx || M)`, matrix expansion
`A = ExpandA(rho)` by SHAKE128 rejection sampling (SampleNTT output is
used directly as the NTT-domain matrix, as FIPS 204 specifies),
SampleInBall challenge from the 64-byte ctilde, `w' = NTT^-1(A z - c t1 2^d)`,
UseHint against the signature hints, w1 packing (4 bits per coefficient),
and the final `SHAKE256(mu || w1Encode)` comparison against ctilde.

Host interface: after a `load_clear` pulse, stream the public key
(sel 0, 2592 bytes), signature (sel 1, 4627 bytes), message (sel 2,
up to 256 bytes) and context (sel 3, up to 255 bytes) byte by byte,
set `msg_len` / `ctx_len`, pulse `start`. `done` rises with `valid`
holding the verdict. One verification takes about 348,000 clocks in
simulation.

## Tests

Runner: `test_mldsa87_verify.py` (pytest). It compiles the benches
with Icarus Verilog and checks:

- `tb_shake.v` — the sponge against Python `hashlib` (the local FIPS 202
  reference): SHAKE128 of empty, 167-byte and 168-byte inputs (the rate
  boundary), SHAKE256 of a 200-byte input with 100 output bytes,
  SHA3-256 of `abc`. 5 cases, all pass.
- `tb_ntt.v` — forward NTT of a random polynomial checked coefficient
  for coefficient against a Python model of the FIPS 204 NTT, and the
  NTT-domain product of two random polynomials inverse-transformed and
  checked against naive negacyclic multiplication mod `x^256 + 1`.
  All 256 coefficients match in both checks.
- `tb_verify.v` — the full core against a genuine published vector:
  test case 1 of the C2SP Wycheproof ML-DSA-87 verify set (key
  ML_DSA_87_1, message `Hello world`, empty context, expected valid;
  see `vectors/PROVENANCE.md`). The core accepts it, and rejects:
  a one-bit tampered signature, a changed message, a corrupted hint
  offset (200 > omega), a z coefficient driven onto the norm bound,
  and the same valid signature presented with a non-empty context.
  6 cases, all pass.

Total: 9 pytest tests pass; the underlying bench checks are 5 sponge
cases, 2 NTT checks over 256 coefficients each, and 6 full
verifications. Full output: `mldsa87_verify_results_2026-12-31.log`.

The Python NTT model used for the NTT bench was itself validated
before use: its forward/inverse pair reproduces naive negacyclic
multiplication, and a Python model of the complete FIPS 204 verify
algorithm built from the same definitions accepts the Wycheproof
vector and rejects the tampered variants, which pins the shared
definitions (ExpandA index order, SampleInBall, Decompose/UseHint
including the `r0 <= 0` branch) to a published independent source.

## Scope and limits, stated plainly

- Paper/simulation only. Nothing here was synthesized, placed, routed,
  flashed, or run on a board. No claim of FIPS 140 validation,
  certification, or side-channel resistance: the core is not
  constant-time and is not area or timing optimized (one shared sponge,
  one shared NTT engine, byte-serial host port, combinational `% q`
  reductions).
- The filed vector coverage is one published valid signature plus
  derived rejection cases, not the full 241-case Wycheproof set or the
  ACVP sigVer set. Extending the bench to sweep the full published
  sets is future work.
- Message length is capped at 256 bytes and context at 255 bytes by
  the host buffers (FIPS 204 allows arbitrary message length and
  contexts up to 255 bytes; the cap is an interface limit of this
  core, not of the algorithm).
- Wiring the core's `valid` output into `sol_lattice_envelope` in
  place of the external `auth_ok` input is a separate step and is not
  done in this package; no existing file is changed.

## Reproduce

```sh
python3 -m pytest -v sol-lattice/galactus255-mldsa87-verify-2026-12-31/test_mldsa87_verify.py
```

Requires `iverilog` and `vvp` on PATH. The runner writes simulation
products under the package `build/` folder.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 13 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [vectors/](vectors/README.md)

## Manifest

- [keccak_f1600.v](keccak_f1600.v)
- [mldsa87_verify_results_2026-12-31.log](mldsa87_verify_results_2026-12-31.log)
- [mldsa87_verify_top.v](mldsa87_verify_top.v)
- [ntt_engine.v](ntt_engine.v)
- [ntt_zeta_rom.v](ntt_zeta_rom.v)
- [poly_ram.v](poly_ram.v)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [shake_sponge.v](shake_sponge.v)
- [tb_ntt.v](tb_ntt.v)
- [tb_shake.v](tb_shake.v)
- [tb_verify.v](tb_verify.v)
- [test_mldsa87_verify.py](test_mldsa87_verify.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
