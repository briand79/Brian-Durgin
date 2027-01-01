# Galactus-255 envelope proof attack (2026-12-31)

A fresh proof attack on the four `sol_lattice_envelope` delivery claims —
the last proof set still short after the formal-proof follow-through
package (PR #140, merged). Filed on main
`de34690c9a8bb930c5b0bbe7ee41d2d9a36f3029` (after PR #143, the zeroize
proof attack, merged):

- Filed status (PR #119, `galactus255-formal-envelope-proof-2026-12-31`):
  `bounded_verified_depth_30` for all four claims.
- PR #140 retry kept that status: base cases proven at lengths 1–11,
  induction step failed at lengths 1–11, OOM-killed during length 12.

Result: **all four claims are `proven_unbounded`** — the SBY prove jobs
(base case plus k-induction step) pass under Z3 4.15.5 and Boolector
3.2.4, and a third, algorithmically independent engine (ABC PDR) proves
the same harness as well. The induction step closes at k = 3 under both
SMT engines. The filed RTL of record does not change, and neither does
the model: the attack harness in this package is byte-identical to the
PR #140 strengthened harness below its header comment — design RTL, the
four filed claims and the one auxiliary bridge assertion are unchanged.
**What changed is the proof flow, not the model and not the claims.**

Nothing was flashed, no hardware was built, and no keys are involved:
this is proof work only.

## The four claims

| Claim | Statement |
| --- | --- |
| `a_sol0_source_never_delivered` | deliver implies verdict_src is not Sol 0 |
| `a_sol0_destination_never_delivered` | deliver implies verdict_dst is not Sol 0 |
| `a_deliver_only_for_routable_addresses` | deliver implies verdict_dst equals my_addr |
| `a_reset_clears_delivery` | deliver is 0 in the cycle after reset |

## What is in this package

| File | Role |
| --- | --- |
| `sol_lattice_envelope_attack_formal.v` | Attack copy of the follow-through strengthened harness (`sol_lattice_envelope_strengthened_formal.v`); identical below the header comment (a package test pins this). |
| `sol_lattice_envelope_attack_cover_formal.v` | The attack harness plus three cover properties (non-vacuity evidence). |
| `envelope_attack_z3.sby` | SBY BMC depth 30 + prove (k-induction) depth 6, Z3, all four claims together. |
| `envelope_attack_boolector.sby` | SBY prove depth 6, Boolector, all four claims together. |
| `envelope_attack_pdr.sby` | SBY prove, ABC PDR engine, all four claims together. |
| `envelope_attack_cover.sby` | SBY cover depth 34, Boolector, on the cover harness. |
| `envelope_sat_filed_flow.ys` | The follow-through package's induction script (proc; memory_map; opt; chformal -cover -remove; sat -tempinduct), pointed at the attack harness. Documentation job only — see the discrepancy section. |
| `run_envelope_attack.py` | Runner: executes all jobs above, generates the per-claim variants under `build/perclaim/`, re-runs the two envelope simulation benches, and writes the results log and summary JSON. |
| `envelope_proof_attack_results_2026-12-31.log` | Full solver output of the recorded run. |
| `envelope_proof_attack_summary_2026-12-31.json` | Per-claim statuses computed from that run, with the attempt history. |
| `test_envelope_proof_attack.py` | Package consistency tests (statuses, harness identity, file presence, SHA-256 sums, no AI credit lines). |
| `SHA256SUMS.txt` | SHA-256 of every file in this package. |

Per-claim evidence: the runner generates four harness variants (under
`build/perclaim/`, not shipped), each keeping the bridge auxiliary and
exactly one of the four claims, and proves each variant under both Z3
and Boolector. A claim is marked `proven_unbounded` only if its
per-claim jobs pass under both engines **and** the combined jobs pass
under all three engines.

## Why the filed attempts failed, and why this one closes

The two filed attempts both used Yosys `sat` (bit-blasting) with
`memory_map`. That combination is the problem, in two compounding ways:

1. **State explosion.** `memory_map` turns the 256×32-bit `seq_mem`
   replay table into 8,192 flip-flops plus write/read muxing. The filed
   BMC at depth 30 already needed 6,293,188 variables / 16,966,489
   clauses; the induction step at length 12 ran out of memory, and in
   this package's reproduction of the lowered sat flow the step problem
   passed 2,401,210 variables / 6,943,463 clauses by step 7 without
   closing. SBY's smtbmc keeps `seq_mem` as an SMT array instead, and
   the whole prove job (base case + induction) finishes in seconds.
2. **A $check modelling gap.** Under Yosys 0.72, the filed script as
   shipped in the PR #140 package errors before solving:
   `No SAT model available for cell $check` (the assertions are lowered
   to `$check` cells, which `sat` cannot model). This is the same tool
   defect the zeroize proof attack found in its filed sat scripts. The
   PR #140 runner's variant (`async2sync` + `chformal -lower`) gets
   past the error but then reports `Induction step failed` at every
   length — see the discrepancy note below.

With the array-based flow, the k-induction step for the four claims
plus the PR #140 bridge auxiliary closes at k = 3 under both Z3 and
Boolector, and ABC's PDR (IC3-style, no induction hypothesis at all)
proves the same harness independently. BMC at depth 30 also passes in
the same flow, reproducing the filed bound. A cover run reaches all
three cover points (an accepted delivery, an accepted all-stop, and a
magic-refusal verdict), so the harness assumptions are non-vacuous:
the proofs are not passing because the design can never deliver.

### Harness audit

The task brief asked for the harness to be audited for the defect class
that sank the zeroize proofs (a history bit never cleared by reset;
claims gated more weakly than their supporting invariant). The envelope
harness was read line by line against that class:

- `f_reset_done` is set by the first reset and never cleared — correct
  here, because the design state it gates claims about is itself
  cleared by every reset, so the claims remain true after any later
  reset as well.
- `h_rst` is a straight one-cycle delay of `rst`; claim 4's gate
  (`f_past_valid && h_rst`) matches the register timing of `deliver`.
- `my_addr` constancy is assumed through `h_my_addr`, which captures
  `my_addr` every cycle including cycle 0 — no window in which the
  address can move.
- No free register lets a step window start mid-packet in a way the
  claims depend on: the claims speak only about `deliver` and the
  registered verdict, and the PR #140 bridge auxiliary ties the verdict
  cycle back to the captured header fields.

No harness defect was found, and none was fixed: the attack harness is
the PR #140 strengthened harness verbatim. The blocker was the flow.

### The sat-flow discrepancy (recorded, not resolved)

The bit-blasted sat flow and the SMT/PDR flows disagree on this
harness: sat reports induction-step counterexamples (or errors out on
`$check` cells) where Z3, Boolector and PDR all prove the claims. The
zeroize attack recorded the same class of disagreement for its sat
scripts. This package does not resolve why the sat step disagrees; it
records the outcomes exactly, and **no claim status in this package
rests on the sat flow** — every status rests on the smtbmc/PDR jobs
above, cross-checked by BMC and by the simulation benches.

## Regressions

Re-run by the runner on the base tree, unchanged:

- `galactus255-selfcontained-ci-2026-12-30` envelope bench:
  `RESULT tb_sol_lattice_envelope pass=37 fail=0`.
- `galactus255-hardened-v2-p1-bitstream-2026-12-31` envelope bench:
  `RESULT tb_sol_lattice_envelope pass=39 fail=0`.

Additionally, the WS1 integration package suite
(`galactus255-envelope-mldsa-integration-2026-12-31`, PR #138) was run
in full on the same base: 9 passed — the two benches above, the C1
verify suite, and the six integrated envelope+ML-DSA cases (genuine
Wycheproof vector accepted and delivered; tampered signature, wrong
message, bad hint offset, z-norm violation and wrong context all
refused). Nothing regressed.

## Attempt history

| Attempt | Flow | Outcome |
| --- | --- | --- |
| PR #119 filing | Yosys 0.33 `sat`, `memory_map`, `-tempinduct` | BMC depth 30 SUCCESS; depths 34–48 OOM-killed; induction base 1–4 proven, step failed 1–3, unfinished at 4 → `bounded_verified_depth_30` |
| PR #140 retry | Yosys 0.72 `sat -tempinduct`, `async2sync` + `chformal -lower`, `memory_map`; bridge auxiliary added | Base 1–11 proven, step failed 1–11, OOM at 12 → status kept |
| This package | SBY smtbmc (Z3, Boolector; arrays, no `memory_map`) + ABC PDR | Prove PASS at k = 3 (both SMT engines), PDR PASS, BMC 30 PASS, cover PASS → `proven_unbounded` ×4 |

Tools: OSS CAD Suite — Yosys 0.72+162, SymbiYosys, Z3 4.15.5,
Boolector 3.2.4; Icarus Verilog for the simulation benches.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 13 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [envelope_attack_boolector.sby](envelope_attack_boolector.sby)
- [envelope_attack_cover.sby](envelope_attack_cover.sby)
- [envelope_attack_pdr.sby](envelope_attack_pdr.sby)
- [envelope_attack_z3.sby](envelope_attack_z3.sby)
- [envelope_proof_attack_results_2026-12-31.log](envelope_proof_attack_results_2026-12-31.log)
- [envelope_proof_attack_summary_2026-12-31.json](envelope_proof_attack_summary_2026-12-31.json)
- [envelope_sat_filed_flow.ys](envelope_sat_filed_flow.ys)
- [README.md](README.md)
- [run_envelope_attack.py](run_envelope_attack.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_envelope_attack_cover_formal.v](sol_lattice_envelope_attack_cover_formal.v)
- [sol_lattice_envelope_attack_formal.v](sol_lattice_envelope_attack_formal.v)
- [test_envelope_proof_attack.py](test_envelope_proof_attack.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
