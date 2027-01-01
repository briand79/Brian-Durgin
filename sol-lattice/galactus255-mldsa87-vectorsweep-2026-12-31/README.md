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

## Full-sweep completion — 2027-01-01

The sweep above ran 230 of the 301 published cases and recorded 71
as not runnable through the unmodified host interface. This
follow-up run closes that gap as far as the unmodified core allows.
Runner: `run_vectorsweep_full.py` — the original `tb_verify` bench
for the 230 standard cases, and a new bench, `tb_verify_ext.v`, that
drives the core's existing load port with the published byte counts
for the rest. Full per-case log:
`vectorsweep_full_results_2027-01-01.log`; machine-readable tallies:
`vectorsweep_full_summary.json`. The six design files and
`tb_verify.v` were SHA-256 verified against `SHA256SUMS.txt` before
and after the run: **byte-identical**. Only bench-side presentation
changed; no RTL was touched, and no vector was altered, padded,
truncated, or regenerated by the bench or the runner.

### The original 230 — re-run unchanged

All 230 standard cases were re-run through the original bench with
the original plusargs, and every verdict was cross-checked against
the filed 2026-12-31 log: **230 checked, 0 mismatches**. The filed
results stand exactly as published.

### Totals over all 301 cases

286 cases were presented to the core; 269 produced clean verdicts
(261 in agreement with the published expectation, 8 findings listed
below); 17 produced no verdict (X-contaminated, see below); 15
could not be presented at all. Wycheproof: all 241 cases now carry
clean verdicts — 71/71 valid accepted, 167/170 invalid rejected,
3 invalid wrongly accepted (findings 1–3). ACVP: 28 clean verdicts —
5 expected-valid cases run, 0 accepted (findings 4–8); 23
expected-invalid cases run, 23 rejected.

### The 71, by the interface limitation that blocked each group

- **Wrong public-key / signature length (Wycheproof, 7).** The
  extended bench drives exactly the published byte count on the
  load port. The core has no length input: an over-length trailing
  byte falls off the fixed 2592/4627-byte buffer, and an
  under-length tail reads as a defined zero fill the bench loads
  first (the fill is disclosed here and in the bench header; it is
  inside the core's fixed buffer, not added to the vector). Four
  cases rejected as expected (tc6, tc62, tc171, tc172); three were
  **accepted** — findings 1–3.
- **256-byte context (Wycheproof, 5).** The core's context buffer
  holds 255 bytes and its `ctx_len` port is 8 bits, so a 256-byte
  context reaches the mu computation as length 0 with no context
  bytes absorbed (the bench dumps what the core absorbs; for these
  cases the absorbed context is empty, SHA-256 of the empty string
  in the log). All 5 rejected, as expected; the rejection mechanism
  is the wrapped length, recorded plainly.
- **Messages over the 256-byte cap (ACVP tg5, 14).** The full
  published byte stream was driven on the port. The core's 256-byte
  message buffer and 9-bit `msg_len` reshape what is absorbed: the
  exact absorbed byte string was dumped from the core's buffer by
  the bench, cross-checked against an independent model in the
  runner (301-case run: 0 mismatches), and its SHA-256 and length
  are recorded per case in the log. Five cases produced correct
  verdicts on the absorbed string, one expected-valid case was
  rejected (finding 4), and eight produced no verdict (below).
- **preHash (ACVP tg6, 15).** Presented byte-exact through the
  core's pure interface. The core has no preHash mode — the mu
  domain byte is fixed at 0x00 and there is no OID/digest path — so
  these verdicts are the pure-mode core's answers to the published
  bytes. Eight rejected as expected, one expected-valid case was
  rejected (finding 5), six produced no verdict (below).
- **Internal interface with a message (ACVP tg12, 15).** These
  groups supply a message and no context; they were presented as a
  pure verification with empty context, the only presentation the
  interface admits. Nine rejected as expected, three expected-valid
  cases were rejected (findings 6–8), three produced no verdict.
- **Internal interface with precomputed mu (ACVP tg11, 15).**
  **Not presentable**, and not counted as passes or failures. These
  vectors supply a 64-byte `mu` and no message; the core has no
  `mu` input — `mu` is computed internally from message + context
  and its buffer is written only by that internal computation — so
  the published verification problem cannot be presented to the
  unmodified core through its load port at all. (Presenting the
  `mu` bytes as a message would fabricate an input the vector does
  not contain; this package does not do that.) Closing this group
  would require an RTL change — a `mu` load path — which was out
  of scope for this bench-only run. The 15 case IDs
  (acvp_tg11_tc151–tc165) are listed individually in the log.

### No-verdict cases (17)

Where a wrapped message length exceeds the 256-byte buffer
(effective lengths 262–509), the core reads past the buffer during
the mu computation and the simulation state goes X; an apparent
accept from such a run is an artifact, so the bench detects X in
the hash buffers and reports **NON_VERDICT_X** instead of a
verdict. The 17: tg5 tc61 (2035→499), tc63 (7096→440), tc65
(7564→396), tc67 (1326→302), tc68 (5000→392), tc69 (8171→491),
tc70 (1980→444), tc71 (4882→274); tg6 tc78 (2508→460), tc81
(5946→314), tc82 (6128→496), tc87 (2040→504), tc88 (1926→390),
tc89 (1467→443); tg12 tc173 (3579→507), tc177 (3022→462), tc180
(6475→331). Four of them (tg5 tc63, tc65; tg6 tc78, tc82) are
expected-valid cases for which no verdict could be taken. Five
further over-cap cases (tg5 tc75; tg6 tc80, tc85; tg12 tc167,
tc170) also have wrapped lengths over the buffer but produced
genuine rejects, because the core failed the signature on its own
concrete defects (z-norm / hint stages) before the message was
absorbed; the message never entered those computations.

### Findings

Every case where the core's clean verdict differs from the
published expectation — reported exactly as it came out; nothing
was tuned to make any case pass:

1. **wycheproof_tc63** — expected reject, core **accepted**.
   Public key of 2593 bytes (one trailing byte past 2592). The core
   has no public-key length check; the first 2592 bytes are the
   valid key, the trailing byte falls off the buffer, and the
   signature verifies.
2. **wycheproof_tc7** — expected reject, core **accepted**.
   Signature of 4628 bytes (one trailing byte past 4627). Same
   mechanism: no signature length check in the core.
3. **wycheproof_tc170** — expected reject, core **accepted**.
   Signature of 4628 bytes (one trailing zero byte). Same
   mechanism.
   
   Findings 1–3 are one root cause stated three ways: **the core
   performs no public-key or signature length validation; length
   enforcement exists only in the host contract.** A host that
   loads whatever it is given, as this bench deliberately did,
   gets accepts for over-length inputs whose in-window bytes are
   valid.
4. **acvp_tg5_tc73** — expected accept, core rejected. The
   7706-byte message exceeds the core's message path; the core
   absorbed only a 26-byte wrapped tail of it (absorbed SHA-256
   `e5d7e9d39b2976d7885e9139dbb23128d99c4403670993560e4c78e3b3129e89`
   in the log) and verified the signature against that.
5. **acvp_tg6_tc90** — expected accept, core rejected. A preHash
   (SHA3-256) case presented to the pure-only core; the core also
   absorbed only 180 of the 4276 message bytes.
6. **acvp_tg12_tc169** — expected accept, core rejected. The
   8192-byte message wraps the 9-bit `msg_len` to 0; the core
   absorbed an empty message.
7. **acvp_tg12_tc174** — expected accept, core rejected. The core
   absorbed a 252-byte wrapped tail of the 2300-byte message
   (absorbed SHA-256
   `1464299165eb380ea9f186c1e7cbe2823a78ceef3df5135a8ed0af839e71c2c0`).
8. **acvp_tg12_tc178** — expected accept, core rejected. The core
   absorbed a 192-byte wrapped tail of the 7872-byte message
   (absorbed SHA-256
   `005d6cf3db746977c57c778542ce41619d477eb98b4de463b05dd04a4087b607`).

Findings 4–8 are coverage limits of the core as filed (message
cap, pure-mode only), not logic errors in what the core does
compute; findings 1–3 are the run's substantive result.

### Reproduce the completion run

With the two large vector files in `vectors/` (see
`vectors/PROVENANCE.md`):

```sh
python3 sol-lattice/galactus255-mldsa87-vectorsweep-2026-12-31/run_vectorsweep_full.py
```

Requires `iverilog` and `vvp` on PATH. The runner writes simulation
products under the package `build_full/` folder and rewrites the
full-run log and summary in place; the 2026-12-31 log and summary
are not touched.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 16 tracked files and 1 tracked subfolders.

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
- [run_vectorsweep_full.py](run_vectorsweep_full.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [shake_sponge.v](shake_sponge.v)
- [tb_verify.v](tb_verify.v)
- [tb_verify_ext.v](tb_verify_ext.v)
- [vectorsweep_full_results_2027-01-01.log](vectorsweep_full_results_2027-01-01.log)
- [vectorsweep_full_summary.json](vectorsweep_full_summary.json)
- [vectorsweep_results_2026-12-31.log](vectorsweep_results_2026-12-31.log)
- [vectorsweep_summary.json](vectorsweep_summary.json)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
