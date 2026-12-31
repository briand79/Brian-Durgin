# Galactus-255 galactus_crypto formal proof — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Item C5 of the 2026-12-31 chip coding inventory: formal proofs for
`galactus_crypto`, the Galactus-255 operator-chip block (SEAL, OP_AUTH,
quorum VOTE_VERIFY, ZEROIZE). None of its claims were formally proven
before this package.

## Verdict, stated plainly

- The control claims (seal-before-use, PIN attempt counter and lockout,
  quorum distinct-voter counting) are **proven unbounded**: BMC to depth 8
  plus a successful k-induction proof (`successful proof by k-induction`)
  with SymbiYosys SBY v0.72, Yosys 0.72+162 and yosys-smtbmc/Z3 4.15.5.
- The zeroize claims are **bounded only**: BMC to depth 4 passes on the
  full 8192-byte key-store model, but the k-induction run did not finish
  in this environment — after 3000 s the base case was still solving and
  the induction step had not discharged. No zeroize claim is marked
  proven unbounded. This is the same stopping pattern as the envelope
  package (PR 119): the proof stops at the solver, and this package
  records exactly where.

## Claims

Control harness (`galactus_crypto_formal.v`), all `proven_unbounded`:

1. Seal-before-use: `key_valid`, `auth_pulse`, `round_open` and a nonzero
   vote count each imply `sealed`.
2. Seal-before-use: `sealed` and `key_valid` can only rise in SE_4, the
   SEAL completion state entered after the anchor LMS check; an SE_3 LMS
   failure finishes with result 5 and does not change `sealed`.
3. Seal-before-use: an OP_AUTH dispatch while unsealed is refused with
   result 1 and neither the attempt counter nor the auth counter moves.
4. PIN: an accepted OP_AUTH dispatch increments `attempts` and `auth_ctr`
   in the dispatch cycle — before any PIN or signature check runs — and
   issues no `auth_pulse`.
5. PIN lockout at exactly 5: `attempts` never exceeds 5; a dispatch at
   `attempts == 5` is refused with result 3 (locked) and the counter does
   not move; a dispatch with no token is refused with result 2.
6. PIN: a successful OP_AUTH check clears `attempts` to 0 and pulses
   `auth_pulse`; a bad PIN leaves `attempts` unchanged, pulses nothing
   and finishes with result 4.
7. Quorum: a duplicate voter is refused with result 10 and the vote
   register does not change — no voter is counted twice.
8. Quorum: a first valid vote sets exactly that member's bit and
   increments `vote_ok_cnt`; a bad signature changes no vote bit and
   finishes with result 5.
9. Quorum: `round_open` can only rise in VV_2 under an open-round
   command (cmd 3).

Zeroize harness (`galactus_crypto_zeroize_formal.v`), all
`bounded_verified_depth_4`:

10. Zeroize entry: a zeroize request outside the zeroize sequence moves
    the block to ST_ZW in one cycle and clears `aead_key`, `salt`,
    `pinhash`, `pin`, `key_valid`, `sealed`, `votes`, `round_open`,
    `challenge`, `action_id`, `digest` and `rsh`, and clears `zero_done`
    and `zero_verified`.
11. Zeroize progress: in ST_ZW every key-store byte below `zk` is zero;
    in ST_ZRA and ST_ZRC every key-store byte below `zk` is zero or
    `zbad` is set.
12. Zeroize completion: `zero_done` rises only in ST_ZS; at completion
    `zero_verified` equals `!zbad`, the secret registers are still zero,
    and if `zbad` is clear all 8192 key-store bytes are zero.

## Method

Both harnesses are source-identical copies of `galactus_crypto.v`
(SHA-256 `5b429e06f8de478550e632f6133a7109bc27fdb235678ed068e1d5609fafa36c`,
from `galactus255-hardened-v2-2026-12-30`, byte-identical to the gateway
package copy) with one `` `ifdef FORMAL `` section added: a first-cycle
reset assumption, snapshot registers for the previous cycle's state and
inputs, and the assertions. The originals are unchanged.

- The SHA-256 and LMS engines are replaced by stubs whose every output
  is `$anyseq` — completely free. That is a sound over-approximation for
  these claims: every control claim is about the state machine, counters
  and vote register, and the engines reach those only through their
  done/ok/digest outputs.
- The control harness additionally abstracts the key-store RAM read data
  as `$anyseq` (`` `ifdef FORMAL_RAM_ABSTRACT ``; writes are dropped).
  No control claim depends on stored bytes: stored data reaches control
  flow only through the stubbed engines and through `pinhash`, whose
  only control effect is the PIN compare outcome, already free through
  the stubbed digest. The zeroize harness keeps the full real
  8192-byte RAM, because zeroize completeness is a claim about the bytes
  themselves.
- Two assertion families needed strengthening for k-induction, recorded
  here so the proof stays auditable. The control harness carries a
  reachability invariant: a function walks the return-state chain
  (`ret`/`ret2`) from the current state and asserts `sealed` whenever a
  SEAL-gated state (OP_AUTH, ROUND_OPEN, VOTE_VERIFY chains) is
  reachable without a new dispatch. The vote and SEAL-failure
  transitions are stated with the operator-token monitor's override
  excluded (with `cmd == 2` and no token present, the monitor rewrites
  the result code of any in-flight state). The zeroize harness carries
  the invariant that `ret`/`ret2` never hold a zeroize state value,
  which is true of every task call site in the RTL and closes the
  induction for the zeroize-state register invariant.

## Tooling note

The proofs were run with SymbiYosys/smtbmc, as in the 2026-12-30 formal
package. A Yosys `sat` attempt (0.72, via `async2sync` and
`chformal -lower`) reported counterexamples against three result-code
assertions (`res_n` after SE_3 and VV_1) that smtbmc refutes both at
BMC depth 8 and by k-induction on the identical assertion set; the
`sat` flow was therefore not used for any result in this package.

## Reproduce

```sh
python3 run_crypto_proof.py
```

This reruns `crypto_proof.sby` (bmc and prove) and `zeroize_proof.sby`
(bmc and prove, with a 3000 s cap on the prove task) and rewrites the
results log and summary JSON from the prover output. Expect the zeroize
prove task to hit its cap in this environment. `sby` (SymbiYosys) with
Yosys and Z3 must be on PATH. `test_crypto_proof_package.py` checks the
recorded results and the harness contents.

## Scope notes

- This is a paper/simulation result about the RTL as filed. It does not
  change any register map, board file or build step.
- The claims cover the four areas named in the inventory item: SEAL
  ordering, the PIN attempt counter and lockout, quorum distinct-voter
  counting, and zeroize completeness (bounded, as recorded above). The
  cryptographic strength of SHA-256, HSS/LMS and the constant-time PIN
  compare timing are not formal claims here; the PIN claim covers the
  counter, lockout and result codes, and the compare is modelled through
  the stubbed digest.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 12 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [crypto_proof.sby](crypto_proof.sby)
- [formal_crypto_proof_results_2026-12-31.log](formal_crypto_proof_results_2026-12-31.log)
- [formal_crypto_proof_summary_2026-12-31.json](formal_crypto_proof_summary_2026-12-31.json)
- [galactus_crypto_formal.v](galactus_crypto_formal.v)
- [galactus_crypto_zeroize_formal.v](galactus_crypto_zeroize_formal.v)
- [README.md](README.md)
- [run_crypto_proof.py](run_crypto_proof.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [stub_lms_verify.v](stub_lms_verify.v)
- [stub_sha256_stream.v](stub_sha256_stream.v)
- [test_crypto_proof_package.py](test_crypto_proof_package.py)
- [zeroize_proof.sby](zeroize_proof.sby)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
