# Galactus-255 formal proofs: lms_verify, ledger_hash_chain, aead_chacha20_poly1305 — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package runs the formal proofs for inventory item C6: the three
remaining Galactus-255 chip-line blocks from the gateway RTL, following the
method of `galactus255-formal-node-proof-2026-12-31` (PR 109) and the
honest-partial reporting of `galactus255-formal-envelope-proof-2026-12-31`
(PR 119). One block is proven unbounded; two are verified to a bounded
depth only, and their induction stopping points are recorded exactly.
No claim in this package is marked proven that is not.

## Results at a glance

| Block | BMC | Temporal induction | Status |
|---|---|---|---|
| lms_verify | depth 24, SUCCESS | step proven at length 2 | proven unbounded, 8 claims |
| ledger_hash_chain | depth 12, SUCCESS | NOT DISCHARGED | bounded only, 5 claims |
| aead_chacha20_poly1305 | depth 24, SUCCESS | NOT DISCHARGED | bounded only, 5 claims |

Tool: Yosys 0.33 (git sha1 2584903a060), built-in `sat` prover.
Evidence: `formal_lms_ledger_aead_proof_results_2026-12-31.log`,
`formal_lms_ledger_aead_proof_summary_2026-12-31.json`.

## lms_verify — proven unbounded (8 claims)

1. `done` is asserted only in the cycle after `M_DONE`.
2. `ok` on a done cycle equals (recorded error code is zero): an accept is
   issued only when every check in the run passed, ending with the computed
   root matching the public-key root at `M_CMP`.
3. A done cycle whose recorded error code is 2, 3, 5 or 6 never has `ok` set.
4. A bad HSS level count or subkey count at `M_HCHK` (L outside 1..8, or
   Nspk different from L-1) goes to `M_DONE` with error 1.
5. Malformed public-key typecodes at `M_PKDEC` (LMS type outside 5..9 or
   LM-OTS type outside 1..4) go to `M_DONE` with error 2.
6. An LM-OTS type mismatch at `M_SHCHK` goes to `M_DONE` with error 3, and
   an out-of-range leaf index q at `M_SHCHK` goes to `M_DONE` with error 5.
7. An LMS type mismatch at `M_STCHK` goes to `M_DONE` with error 3.
8. A computed root different from the public-key root at `M_CMP` goes to
   `M_DONE` with error 6.

BMC to depth 24: `SAT proof finished - no model found: SUCCESS`.
Temporal induction: base cases proven at lengths 1 and 2, induction step
failed at length 1 and proven at length 2 — the claims hold for all time,
not only to a bounded depth.

## ledger_hash_chain — bounded verified, depth 12 (5 claims)

1. `tip_hash` and `count` change only on a completed append (state
   `L_HASH` with the core `digest_valid` set), and in no other cycle.
2. On a completed append, `tip_hash` becomes exactly the digest the
   SHA-256 core presented.
3. On a completed append, `count` increments by exactly one, never more.
4. On a completed append, the block the core was given is
   `pad384(previous tip_hash, presented record)`: the chain advances only
   by hashing the previous tip with the presented entry — no skip.
5. After a reset cycle, `tip_hash` is the genesis value (all zero) and
   `count` is zero: no tip or count state survives reset, and the module
   has no reset path other than the `rst` input.

BMC to depth 12: `SAT proof finished - no model found: SUCCESS`.
Temporal induction NOT DISCHARGED in this environment: base cases proven
at lengths 1–12, the induction step failed at lengths 1–11, and the solver
process was killed (memory) while working on length 12
(1,935,333 variables, 5,839,502 clauses at induction step 12 in the
development run). The claims are therefore filed as
`bounded_verified_depth_12`, not proven unbounded.

## aead_chacha20_poly1305 — bounded verified, depth 24 (5 claims)

1. `buf_we` is never asserted in a cycle whose preceding `tag_ok` value is
   0: no plaintext is written to the buffer before the Poly1305 tag check
   has passed.
2. `tag_ok` always equals the recorded result of the tag comparison in
   state `S_WTAG`.
3. When the Poly1305 core presents a tag in `S_WTAG`, `tag_ok` becomes
   exactly (presented tag equals `tag_in`), the full 128-bit comparison.
4. `done` is asserted only in the cycle after `S_DONE`.
5. A done cycle with `tag_ok` set implies the `S_WTAG` tag comparison
   passed: done with valid output implies the tag was verified.

BMC to depth 24: `SAT proof finished - no model found: SUCCESS`.
Temporal induction NOT DISCHARGED in this environment: base cases proven
at lengths 1–34, the induction step failed at lengths 1–33, and the solver
process was killed (memory) while working on length 34. The claims are
therefore filed as `bounded_verified_depth_24`, not proven unbounded.

## Method

Each `*_formal.v` file is a source-identical copy of the gateway
`rtl_support/` RTL (SHA-256: `lms_verify.v`
`60ca7588dc354ecb04bfa5cb00d588b1e98b3894a8c2a60d6e1efeaff5692947`,
`ledger_hash_chain.v`
`d3121558dd04e25e0b2ec94ee942e6ce991c8f78d9f532a14506a27c12e8d8c3`,
`aead_chacha20_poly1305.v`
`e48f92d729dfefad9a90d266666d9e388c4e9f302ed434608ac295286614c7f9`;
the same files are byte-identical in the hardened-v2 and
hardening-followthrough trees) with one `` `ifdef FORMAL `` section added:
power-on values equal to the reset values, a first-cycle reset assumption,
history registers that snapshot the signals each claim is stated over, the
assertions, and cover statements. The originals are unchanged; the pytest
suite checks that stripping the FORMAL section reproduces the original
file byte for byte.

Submodules are replaced by stubs whose every output is `$anyseq` —
completely free: `sha256_core` for the ledger, `chacha20_core` and
`poly1305_core` for the AEAD, `sha256_stream` for `lms_verify`. That is a
sound over-approximation for these claims: each claim is stated over the
values the submodule presents (digest and digest_valid, tag and
tag_valid, hash done and digest), so a claim that holds for every possible
presented value holds for the real submodule.

The ledger is instantiated at `DEPTH_LOG2=2`. Its tip, count and
append-path logic does not depend on the depth parameter except for the
`full` gate and the count width, which are stated in the model note in
the summary JSON.

Two harness lessons from the development runs are recorded for the next
package: the assertion for the ledger append block calls the module's own
`pad384` function rather than a hand-written concatenation (the optimizer
trims the constant-zero top bits of the record register, which misaligns
a hand-written concatenation), and the power-on state is fixed to the
reset state in the FORMAL section (the `sat` prover does not enforce a
first-cycle `assume` on its own, so an arbitrary power-on state could
otherwise masquerade as a mid-append state in the first cycles).

## Reproduce

```sh
python3 run_proofs.py
```

This reruns the six harness scripts (per-block BMC and temporal
induction) and rewrites the results log and summary JSON. Each solver run
is capped at 1500 s in the runner. `test_formal_lms_ledger_aead_proof.py`
checks the recorded results, the harness contents, the stub models, the
source-identity of the formal copies, and the package checksums.

## Scope notes

- Cover statements for the append, write, accept and reject scenarios are
  kept in the harnesses but were not run here: the `sat` prover in
  Yosys 0.33 has no cover mode. Cover reachability is not part of the
  claims.
- This is a paper/simulation result about the RTL as filed. It does not
  change any register map, board file or build step.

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

- [aead_chacha20_poly1305_formal.v](aead_chacha20_poly1305_formal.v)
- [aead_proof_bmc.ys](aead_proof_bmc.ys)
- [aead_proof_induction.ys](aead_proof_induction.ys)
- [formal_lms_ledger_aead_proof_results_2026-12-31.log](formal_lms_ledger_aead_proof_results_2026-12-31.log)
- [formal_lms_ledger_aead_proof_summary_2026-12-31.json](formal_lms_ledger_aead_proof_summary_2026-12-31.json)
- [ledger_hash_chain_formal.v](ledger_hash_chain_formal.v)
- [ledger_proof_bmc.ys](ledger_proof_bmc.ys)
- [ledger_proof_induction.ys](ledger_proof_induction.ys)
- [lms_proof_bmc.ys](lms_proof_bmc.ys)
- [lms_proof_induction.ys](lms_proof_induction.ys)
- [lms_verify_formal.v](lms_verify_formal.v)
- [README.md](README.md)
- [run_proofs.py](run_proofs.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [stub_chacha20_core.v](stub_chacha20_core.v)
- [stub_poly1305_core.v](stub_poly1305_core.v)
- [stub_sha256_core.v](stub_sha256_core.v)
- [stub_sha256_stream.v](stub_sha256_stream.v)
- [test_formal_lms_ledger_aead_proof.py](test_formal_lms_ledger_aead_proof.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
