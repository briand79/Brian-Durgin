# Galactus-255 envelope formal proof attempt (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Item 2 of the 2026-12-31 coding inventory: promote the `sol_lattice_envelope` formal result from bounded (depth 34, filed 2026-12-30) to an unbounded proof of the four delivery claims — Sol 0 is never a delivered source, Sol 0 is never a delivered destination, delivery happens only for the node's own routable address, and reset clears delivery.

## Verdict, stated plainly

The unbounded proof was **not** achieved in this environment, and no claim in this package is marked proven unbounded. What was achieved:

- Bounded model checking of the filed harness (`sol_lattice_envelope_formal.v`: the envelope with a first-cycle reset assumption, reset-completion gating, and `my_addr` held constant as the node's configured address) passes at depth 30 with Yosys's built-in `sat` prover: 6,293,188 variables, 16,966,489 clauses, "SAT proof finished — no model found: SUCCESS".
- Deeper bounded runs exceed this environment's solver memory: at depths 34, 36, 40 and 48 the solver process was killed during the solve (19,253,241 / 20,396,617 / 22,683,369 / 27,256,873 clauses). The depth-34 bound filed on 2026-12-30 from the dev machine therefore could not be reproduced here and remains the deepest bounded result on record.
- Temporal induction proves the base cases at lengths 1–4, but the induction step **fails** at lengths 1, 2 and 3 and was still solving at length 4 when the run window ended. Strengthened harnesses (captured src/dst pipeline invariants, memory-state abstraction) did not discharge the step either, and `yosys-smtbmc` with z3 stalls at step 0 on this module in this environment. The induction step is exactly where the proof stops.

## Files

- `sol_lattice_envelope_formal.v` — the formal harness.
- `envelope_proof_bmc.ys` — the depth-30 BMC script that produced the SUCCESS result.
- `envelope_proof_induction.ys` — the temporal-induction script.
- `run_envelope_proof.py` — reruns both scripts and rewrites the log and summary from the prover output.
- `formal_envelope_proof_results_2026-12-31.log` — the recorded run outcomes.
- `formal_envelope_proof_summary_2026-12-31.json` — per-claim status; every claim is `bounded_verified_depth_30`.
- `test_formal_envelope_proof.py` — checks the summary, the log, and that the harness carries the four claims.

## What would finish it

A solver host with more memory (the depth-34 problem already needs more than this environment's ceiling during the solve), or a stronger inductive invariant for the envelope's sequence/nonce state, derived from the design. Both are future work; this package records the attempt and its exact stopping point rather than a proof that does not exist.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 9 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [envelope_proof_bmc.ys](envelope_proof_bmc.ys)
- [envelope_proof_induction.ys](envelope_proof_induction.ys)
- [formal_envelope_proof_results_2026-12-31.log](formal_envelope_proof_results_2026-12-31.log)
- [formal_envelope_proof_summary_2026-12-31.json](formal_envelope_proof_summary_2026-12-31.json)
- [README.md](README.md)
- [run_envelope_proof.py](run_envelope_proof.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_envelope_formal.v](sol_lattice_envelope_formal.v)
- [test_formal_envelope_proof.py](test_formal_envelope_proof.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
