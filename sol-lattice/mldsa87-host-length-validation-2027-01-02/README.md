# ML-DSA-87 host length validation — 2027-01-02

Design by Brian Joseph Durgin.

## Why this package exists

The full published-vector sweep of the ML-DSA-87 verify core
(`sol-lattice/galactus255-mldsa87-vectorsweep-2026-12-31/`,
completion run 2027-01-01) produced three findings with one root
cause:

1. **wycheproof_tc63** — expected reject, core accepted. Public key
   of 2593 bytes (one trailing byte past 2592).
2. **wycheproof_tc7** — expected reject, core accepted. Signature
   of 4628 bytes (one trailing byte past 4627).
3. **wycheproof_tc170** — expected reject, core accepted. Signature
   of 4628 bytes (one trailing zero byte).

The sweep states the root cause plainly: **the core performs no
public-key or signature length validation; length enforcement
exists only in the host contract.** A host that loads whatever it
is given gets accepts for over-length inputs whose in-window bytes
are valid. The core's load port has no length input, so the check
cannot live in the core as filed — and changing the design is a
separate decision, not taken here. What can be closed on the host
side is the contract itself: this package implements it as host
code, so a host presenting keys and signatures to the core refuses
any wrong-length input before the core sees it.

## The contract

ML-DSA-87 (FIPS 204) encoded lengths, in bytes:

| Field | Exact length |
| --- | ---: |
| Public key | 2592 |
| Signature | 4627 |

These are the exact figures in the filed record: they are the
core's fixed load sizes, and the original 2026-12-31 sweep runner
enforced the same contract from the host side, marking published
cases not runnable through the host interface with reasons such as
"signature length 4628 != 4627". The extended bench of the
2027-01-01 completion run deliberately bypassed that host check to
show what the core alone does with wrong-length inputs; this
package restores the check as reusable host code.

## What is here

- `mldsa87_host_boundary.py` — the boundary. `length_refusal(pk,
  sig)` returns a `LengthRefusal` (rendered as e.g. "public key
  length 2593 != 2592") or `None`; `guarded_verify(pk, sig,
  core_verify)` refuses a wrong-length pair at the host without
  calling the core, and passes an exact-length pair through
  unchanged to the host's existing core path.
- `test_mldsa87_host_boundary.py` — the checks below. Everything
  they assert is read from the filed record (the two sweep logs,
  the one published valid pair filed as bytes in the C1 package,
  and both filed packages' `SHA256SUMS.txt`); nothing re-runs or
  modifies the design RTL or the filed sweep tooling.
- `host_length_validation_results_2027-01-02.log` and
  `host_length_validation_summary_2027-01-02.json` — the results
  of the run below.

## Results — 2027-01-02

- **The three findings are refused at the host boundary**, each
  for its stated length reason: tc63 "public key length 2593 !=
  2592"; tc7 and tc170 "signature length 4628 != 4627". The core
  is never called for them, and the end-to-end verdict becomes the
  published expectation (reject) in all three.
- **The original 230-case sweep is unchanged.** All 230 standard
  cases are admitted by the boundary and keep their filed
  verdicts exactly — 0 changes, cross-checked case by case against
  both filed logs.
- **The full 301-case sweep:** the 7 wrong-length cases (the
  ext_length class: tc6, tc7, tc62, tc63, tc170, tc171, tc172) are
  all refused at the host; all 7 are expected-reject, so no end
  verdict changes — the refusal simply moves from the core (where
  four of them were rejected only through buffer artifacts) to
  the host contract. The other 279 presented cases are admitted
  with their filed outcomes untouched, including the 17
  NON_VERDICT_X cases and findings 4–8, which are not length
  cases. The 15 ACVP tg11 precomputed-mu cases remain not
  presentable, as filed.
- **Malformed lengths:** public keys and signatures of length 0,
  one byte short, one byte long, and 100 bytes long are all
  refused (9 of 9 mutations), each refusal naming the field and
  the lengths; the exact published pair (Wycheproof tc1, filed in
  the C1 package) is admitted and reaches the core.
- **The record is untouched:** all 32 files of the two filed
  packages (the C1 verify package and the vector-sweep package,
  design RTL and sweep tooling alike) hash-match their filed
  `SHA256SUMS.txt` after this work, exactly as before it.

## Scope and limits, stated plainly

- Host side only. No RTL was changed, added, or re-simulated for
  this package; the design files are hash-verified identical to
  the filed record. Whether the core itself should also grow a
  length check is a design question this package does not decide.
- The sweep comparisons use the filed per-case verdicts as the
  core's verdicts. That is exact, not approximate: the boundary
  passes admitted bytes through unchanged, so an admitted case's
  core verdict is the filed one by construction.
- Lengths only. The core's other interface limits recorded by the
  sweep — the 255-byte context cap, the 256-byte message cap,
  pure mode only, and the missing `mu` input behind the 15
  not-presentable ACVP cases — are separate limits, not key or
  signature length validation, and are out of scope here.
- Paper/simulation only, same as the packages it builds on: no
  FIPS 140 claim, nothing run on a board.

## Reproduce

```sh
python3 sol-lattice/mldsa87-host-length-validation-2027-01-02/test_mldsa87_host_boundary.py
```

Standard library only; the same file also runs under pytest. A
direct run rewrites the results log and summary JSON in place.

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

- [host_length_validation_results_2027-01-02.log](host_length_validation_results_2027-01-02.log)
- [host_length_validation_summary_2027-01-02.json](host_length_validation_summary_2027-01-02.json)
- [mldsa87_host_boundary.py](mldsa87_host_boundary.py)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_mldsa87_host_boundary.py](test_mldsa87_host_boundary.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
