# Galactus-255 ML-DSA-87 verify — full published-vector sweep — 2026-12-31

Design by Brian Joseph Durgin.

The C1 package (`sol-lattice/galactus255-mldsa87-verify-2026-12-31/`,
PR #121) tested its Verilog ML-DSA-87 verify core against one published
valid Wycheproof vector (test case 1) plus derived rejection cases.
This package extends that testing to the full available published
vector sets, run through the **unmodified** C1 RTL. The seven Verilog
files in this folder (`keccak_f1600.v`, `shake_sponge.v`,
`ntt_zeta_rom.v`, `poly_ram.v`, `ntt_engine.v`,
`mldsa87_verify_top.v`, `tb_verify.v`) were byte-for-byte copies of
the C1 originals when this sweep was run and filed — verify against
`SHA256SUMS.txt` and the C1 package. No RTL was changed for this
sweep; no vector was invented, generated, padded, truncated, or
altered.

Credit cleanup (2026-12-31, on Brian Durgin's ruling): the
"Code by Muse" credit was removed from the header comment of five
of the seven files (`keccak_f1600.v`, `shake_sponge.v`, `poly_ram.v`,
`ntt_engine.v`, `mldsa87_verify_top.v`). Those five files now differ
from the C1 originals by that one comment line only — no RTL logic
differs — and `ntt_zeta_rom.v` and `tb_verify.v` remain byte-for-byte
copies of the C1 originals. After the removal, the full sweep was
re-run against the edited files (vector files re-downloaded and
verified against the SHA-256 hashes in `vectors/PROVENANCE.md`) and
reproduced the filed results exactly: the regenerated
`vectorsweep_summary.json` and `vectorsweep_results_2026-12-31.log`
are byte-identical to the versions filed with the original run
(230 runnable cases, 71/71 valid accepted, 159/159 invalid rejected,
0 findings). The C1 originals in the C1 package are unchanged.

## Vector sets (provenance in `vectors/PROVENANCE.md`)

| Set | Source | Tests in scope |
| --- | --- | --- |
| C2SP Wycheproof ML-DSA-87 verify | `testvectors_v1/mldsa_87_verify_test.json`, C2SP/wycheproof GitHub repo, downloaded unchanged 2026-12-31 | 241 (71 valid, 170 invalid) |
| NIST ACVP ML-DSA sigVer FIPS 204 | `gen-val/json-files/ML-DSA-sigVer-FIPS204/prompt.json` + `expectedResults.json`, usnistgov/ACVP-Server GitHub repo, downloaded unchanged 2026-12-31 | 60 ML-DSA-87 tests (of 180 across all parameter sets) |

## Results — exact counts

Runner: `run_vectorsweep.py` (Icarus Verilog, C1 `tb_verify` bench,
2 parallel workers). Full per-case log:
`vectorsweep_results_2026-12-31.log`; machine-readable tallies:
`vectorsweep_summary.json`.

### Wycheproof (241 tests)

| Class | Run | Correct | Wrong |
| --- | ---: | ---: | ---: |
| Valid — must accept | 71 | 71 accepted | 0 failed |
| Invalid — must reject | 158 | 158 rejected | 0 wrongly accepted |
| Not runnable through the unmodified host interface | 12 | — | — |

The 12 not-runnable cases (all expected invalid) cannot be presented
exactly as published through the bench's fixed-length interface:
7 with wrong public-key or signature length
(`IncorrectPublicKeyLength` ×4, `IncorrectSignatureLength` ×3) and
5 with a 256-byte context (`InvalidContext`; the core's context cap
is 255 bytes). They are listed individually, with reasons, in the
results log. They are **not** counted as RTL passes or failures.

Per-flag results over the 229 runnable Wycheproof cases (a case
counts under each flag it carries, as Wycheproof assigns them):

| Flag | Run | Correct | Wrong |
| --- | ---: | ---: | ---: |
| ValidSignature | 57 | 57 | 0 |
| InvalidSignature | 65 | 65 | 0 |
| InfinityNormViolation | 72 | 72 | 0 |
| ZeroPublicKey | 67 | 67 | 0 |
| BoundaryCondition | 91 | 91 | 0 |
| ManySteps | 39 | 39 | 0 |
| ModifiedSignature | 10 | 10 | 0 |
| InvalidHintsEncoding | 9 | 9 | 0 |
| InvalidPrivateKey | 2 | 2 | 0 |
| MissingReduction | 2 | 2 | 0 |
| (no flag) | 1 | 1 | 0 |

### ACVP ML-DSA-87 sigVer (60 tests)

| Class | Run | Correct | Wrong |
| --- | ---: | ---: | ---: |
| Invalid — must reject | 1 | 1 rejected | 0 wrongly accepted |
| Valid — must accept | 0 | — | — |
| Not runnable through the unmodified host interface | 59 | — | — |

Only one ACVP case can be presented exactly as published through
this core's interface: test group 5 (external, pure) test case 66 —
1-byte message, 13-byte context, expected fail — and the core rejects
it. The other 59: 30 internal-interface cases supply a precomputed
`mu` (the core has no `mu` input; it computes `mu` from message +
context), 15 are preHash (the core is pure-mode only), and 14 of the
15 external pure cases carry messages of 1234–8192 bytes, over the
core's 256-byte host cap. Each is listed with its reason in the
results log.

### Findings

**None.** Every runnable valid vector was accepted (71/71) and every
runnable invalid vector was rejected (159/159 across both sets:
158 Wycheproof + 1 ACVP). No valid vector failed, and no invalid
vector was wrongly accepted.

## Scope and limits, stated plainly

- Paper/simulation only, same as C1: nothing synthesized, placed,
  routed, flashed, or run on a board; no FIPS 140 claim.
- The not-runnable cases are interface limits of the C1 core as
  filed (fixed 2592/4627-byte loads, 256-byte message cap, 255-byte
  context cap, pure mode, no `mu` input), reported here as coverage
  gaps, not as RTL verdicts. Widening any of them is a separate
  workstream; nothing was tuned or patched for this sweep.
- The ACVP prompt file covers all parameter sets (ML-DSA-44/65/87);
  only the ML-DSA-87 groups are in scope for this core.
- The two large source vector files are not filed in `vectors/`
  (each exceeds the per-file size the GitHub connector snapshot push
  can carry). `vectors/PROVENANCE.md` gives their source URLs and
  SHA-256 hashes as downloaded; the small ACVP expected-results
  file is filed.

## Reproduce

Download `mldsa_87_verify_test.json` and the ACVP `prompt.json`
(save it as `acvp_mldsa_sigver_prompt.json`) into `vectors/` from the
URLs in `vectors/PROVENANCE.md`, verify their SHA-256 hashes against
the ones recorded there, then:

```sh
python3 sol-lattice/galactus255-mldsa87-vectorsweep-2026-12-31/run_vectorsweep.py
```

Requires `iverilog` and `vvp` on PATH. The runner writes simulation
products under the package `build/` folder and rewrites the results
log and summary in place. A full run takes roughly 25 minutes with
2 workers (about 7 seconds per verification).

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 12 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [vectors/](vectors/README.md)

## Manifest

- [keccak_f1600.v](keccak_f1600.v)
- [mldsa87_verify_top.v](mldsa87_verify_top.v)
- [ntt_engine.v](ntt_engine.v)
- [ntt_zeta_rom.v](ntt_zeta_rom.v)
- [poly_ram.v](poly_ram.v)
- [README.md](README.md)
- [run_vectorsweep.py](run_vectorsweep.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [shake_sponge.v](shake_sponge.v)
- [tb_verify.v](tb_verify.v)
- [vectorsweep_results_2026-12-31.log](vectorsweep_results_2026-12-31.log)
- [vectorsweep_summary.json](vectorsweep_summary.json)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
