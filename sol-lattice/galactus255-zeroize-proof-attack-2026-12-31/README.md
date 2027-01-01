# Galactus-255 zeroize proof attack (2026-12-31)

A fresh proof attack on the five zeroize claims that were still short after
the formal-proof follow-through package (PR #140, merged; this package is
based on main `3eec30a7a9bb824b0e448c9e4bfcd8e5f2e1b630`):

- `galactus_crypto` zeroize, 3 claims — filed status
  `bounded_verified_depth_4` (package
  `galactus255-formal-crypto-proof-2026-12-31`).
- `qubit_pulse_sequencer` zeroize, 2 claims — filed status `not_discharged`
  (package `galactus255-formal-q9-pulse-proof-2026-12-31`).

Result: **all five claims are `proven_unbounded`** — for each block the SBY
prove job (base case plus k-induction step) passes under two independent
engines, Z3 4.15.5 and Boolector 3.2.4 (OSS CAD Suite, Yosys 0.72+162,
SymbiYosys). The filed RTL of record does not change. Every change is inside
the formal harness of the attack copies in this package; the design logic and
the claim assertions are byte-identical to the follow-through package's
probe/strengthened models, which the diffs below pin down exactly.

Nothing was flashed, no hardware was built, and no keys are involved: this
is proof work only.

## What is in this package

| File | Role |
| --- | --- |
| `galactus_crypto_zeroize_attack_formal.v` | Attack copy of the follow-through probe harness (`galactus_crypto_zeroize_probe_formal.v`) with three scaffolding changes, listed below. |
| `zeroize_attack_z3.sby`, `zeroize_attack_boolector.sby` | SBY BMC depth 4 + prove (k-induction) depth 4 for the crypto attack harness. |
| `qubit_pulse_sequencer_zeroize_attack_model.v` | Attack copy of the follow-through strengthened model (`qubit_pulse_sequencer_zeroize_strengthened_model.v`, also included for the sat scripts) with three added auxiliary assertions B1, C1, C2. |
| `pulse_zeroize_attack_boolector.sby`, `pulse_zeroize_attack_z3.sby` | SBY BMC depth 12 + prove (temporal induction) depth 12 for the sequencer attack model. |
| `pulse_zeroize_sat_filed_flow.ys` | The follow-through package's sat BMC seq 6 script for the strengthened model, as filed. |
| `pulse_zeroize_sat_lower_bmc6.ys` | The same sat flow with `chformal -lower` added. |
| `crypto_control_regression.sby`, `galactus_crypto_formal.v` | Regression: SBY copy of the filed `crypto_proof.sby` (control claims, 9). Stubs `stub_sha256_stream.v`, `stub_lms_verify.v` are the filed stubs. |
| `pulse_refusal_induction_072.ys`, `qubit_pulse_sequencer_refusal_model.v` | Regression: the filed C7 opcode-refusal induction script (seq 16) with `async2sync` + `chformal -lower` added for Yosys 0.72, and the filed refusal model. |
| `run_zeroize_attack.py` | Runner: executes all jobs above and writes the results log and summary JSON. |
| `zeroize_proof_attack_results_2026-12-31.log` | Full solver output of the recorded run. |
| `zeroize_proof_attack_summary_2026-12-31.json` | Per-claim statuses computed from that run, with the attempt history. |
| `test_zeroize_proof_attack.py` | Package consistency tests (statuses, file presence, SHA-256 sums, no AI credit lines). |
| `SHA256SUMS.txt` | SHA-256 of every file in this package. |

## galactus_crypto zeroize — how the induction step was closed

The follow-through probe harness already replaced the 8192-byte RAM with a
single `$anyconst` probe byte plus a write-port shadow register, so the
solver never tracks all 8192 bytes. Its k-induction step failed at k=4 on
the auxiliary shadow-equality invariant. Reading the induction
counterexample showed two harness defects and one missing tie — the design
RTL is not implicated:

1. The harness history bit `f_wpassed` was never cleared by `rst` (every
   other harness bit in the same block is). An induction start state could
   therefore posit `f_wpassed` set with `f_shadow != cram[f_probe]`, and a
   mid-trace reset could switch the assertions on (via `f_reset_done`) while
   leaving the stale bit in place, breaking the shadow-equality auxiliary.
2. Claims 1 and 3 were gated by `f_past_valid && !s_rst`, while their
   supporting register invariant was gated by `f_reset_done`. A step window
   with `f_reset_done` clear throughout could therefore start in the middle
   of the zeroize sequence (the design's `ret` register is unconstrained in
   an induction start state) with the claims on and the invariant off.
3. Nothing tied the FSM position to the probe bookkeeping, so the step
   could also posit the readback/completion states without the write sweep
   ever having passed the probe address inside the window.

The attack harness changes exactly three pieces of scaffolding (design RTL
and all three claim assertions are unchanged):

- (a) `f_wpassed` is cleared on `rst`, like every other harness bit.
- (b) Claims 1 and 3 are gated by `f_reset_done && f_past_valid && !s_rst`.
  This is equivalent in every reachable state: the harness forces `rst` in
  cycle 0, so `f_reset_done` is set in every post-reset state; the change
  only excludes never-reset induction start states.
- (c) Four auxiliary invariants, all gated the same way as the filed
  register invariant:
  - A1: in `ST_ZW`, once `zk` has passed the probe address, the sweep write
    at the probe has happened (`f_wpassed`).
  - A2: the readback and completion states (`ST_ZRA`, `ST_ZRC`, `ST_ZS`)
    are entered only after the write sweep, so `f_wpassed` holds there.
  - A3: in `ST_ZRA`/`ST_ZRC`, once `zk` has passed the probe, the probe
    byte has been read back: `zbad` is set or the shadow (hence the RAM
    byte) is zero.
  - A4: in `ST_ZS` with `zbad` clear, the shadow byte is zero.

Soundness of the probe form (unchanged from the follow-through package):
the probed address is an arbitrary constant, the shadow register tracks
exactly the writes the design makes to that address, and the claims are
proved for that arbitrary address, so they hold for every one of the 8192
bytes; bytes below the sweep counter are covered by A1/A3, and completion
coverage is A2/A4 plus the filed `zbad` readback check.

Recorded outcomes: attack harness v1 (fix (a) only) still failed the
induction step, on the completion claim's register assertions — defect 2
above. The full attack harness passes SBY prove under Z3 (base case PASS,
successful proof by k-induction, about 5 s) and under Boolector (BMC PASS,
k-induction PASS, about 5 s). All three claims: `proven_unbounded`.

## qubit_pulse_sequencer zeroize — how the induction step was closed

The follow-through attempts ran SBY prove at depth 270/60 because the base
case must traverse the 256-cycle sweep; Z3 reached only about step 22 in
3000 s and Boolector ran out of memory. At small depth (12) the base case
is vacuous for these implication-gated claims and the induction step is
the whole work — and it is cheap. Three induction counterexamples in a row
each named one missing tie between the harness bookkeeping and the design:

1. Strengthened model unmodified, Boolector depth 12: base case PASS;
   induction failed on exactly one assertion, the channel-15 bank probe
   word. The start state parked the design in `S_ZERO` with `f_zero_seen`
   clear — a state the real design cannot be in, because `S_ZERO` is
   entered only via a zeroize request, which sets `f_zero_seen`. With
   `f_zero_seen` clear, the harness assumptions (which close the host
   write ports once `f_zero_seen` holds) left the wave write port open, so
   the solver wrote the probe word during the window and then set
   `f_probe_passed`, switching the assertion gate on over a dirty word.
2. Adding B1 (`st != S_ZERO || f_zero_seen`) ungated failed the base case
   in about 2 s: before any reset, `st` is unconstrained, so B1 must be
   gated by `f_reset_done` like the other bookkeeping assertions.
3. With B1 gated, the induction failed on the same bank probe assertion by
   a different route: the counterexample trace starts mid-sweep with
   `zaddr` = 244..255 against probe address 240 — the sweep passed the
   probe before the window began, so the probe word was never written
   inside the window, yet the end-of-sweep state switched the gate on via
   `f_swept`.

The attack model adds exactly three auxiliary assertions (design logic,
assumptions and both claim assertions unchanged):

- B1: `!f_reset_done || st != S_ZERO || f_zero_seen` — the sweep state
  implies a zeroize request has been seen.
- C1: `!f_reset_done || st != S_ZERO || zaddr <= {1'b0, f_probe_addr} ||
  f_probe_passed` — inside the sweep, once the counter has passed the
  probe address, the probe write has happened.
- C2: `!f_reset_done || !f_swept || f_probe_passed || st == S_ZERO` — a
  completed sweep has passed the probe; the `S_ZERO` exception covers a
  re-entered sweep that has not reached the probe again (during a
  re-sweep the probe word is already zero and the write ports stay closed
  because `f_zero_seen` still holds, so the gated assertions remain true).

Each auxiliary is a true invariant of the design plus harness: `S_ZERO` is
entered only from the zeroize/fault paths that set `f_zero_seen` and reset
`zaddr` to 0; the sweep increments `zaddr` by one per cycle and writes the
probe word exactly when `zaddr` equals the probe address, which is also
the cycle `f_probe_passed` is set; `f_swept` is set only in `S_ZERO` at
`zaddr` = 255, after the probe address has been passed. The probe form is
the follow-through model's: one `$anyconst` probe address and channel,
with probe-word registers tracking the design's writes to that word, so
proving the claims for the arbitrary probe proves them for every address
and channel.

Recorded outcomes: SBY prove at depth 12 passes under Boolector (base
case PASS, temporal induction successful, about 7 s) and under Z3 (BMC
depth 12 PASS, temporal induction successful, about 43 s for both tasks).
Both claims: `proven_unbounded`.

## The sat tool-flow discrepancy — partially resolved, routed around

The follow-through package recorded that three auxiliary invariants of the
strengthened model fail in the Yosys `sat` flow under Yosys 0.33 and 0.72
while the same model passes smtbmc BMC. This run reproduces and narrows
that discrepancy under Yosys 0.72:

- The filed sat scripts fail before solving: Yosys 0.72 turns the model's
  assertions into `$check` cells, and the `sat` command has no SAT model
  for `$check` cells ("No SAT model available for cell ... ($check)"). The
  filed scripts omit `chformal -lower`. That is the first half of the
  discrepancy: under 0.72 the filed sat flow never reaches the solver.
- With `chformal -lower` added (`pulse_zeroize_sat_lower_bmc6.ys`), sat
  BMC passes at seq 1–3 and fails at seq 4–6, on both the strengthened
  model and this package's attack model, while smtbmc BMC depth 6 and the
  full k-induction pass on the identical models. The sat counterexample
  starts from an unreset mid-sweep state (`st = S_ZERO`, `zaddr = 254`
  posited at init).
- The residual sat-versus-smtbmc disagreement on this model was not
  resolved in this run. No claim status in this package rests on the sat
  flow; both sequencer claims rest on the two independent smtbmc engines
  above. The discrepancy is recorded, not hidden: the runner executes both
  sat jobs and logs their failures.

## Regressions

- galactus_crypto control claims (9/9): SBY copy of the filed
  `crypto_proof.sby`, Yosys 0.72 / Z3 4.15.5 — BMC depth 8 PASS, prove
  PASS.
- qubit_pulse_sequencer opcode refusal (3/3): filed C7 induction script at
  seq 16 with `async2sync` + `chformal -lower` added for Yosys 0.72 —
  induction step proven, SUCCESS.

## Running it

```sh
export PATH=<oss-cad-suite>/bin:$PATH
python3 run_zeroize_attack.py
```

The runner rewrites `zeroize_proof_attack_results_2026-12-31.log` and
`zeroize_proof_attack_summary_2026-12-31.json` from the job outcomes; a
claim is reported `proven_unbounded` only when its prove jobs pass. SBY
working directories (`*_bmc`, `*_prove`) are build artifacts and are not
part of the package.

Toolchain for every recorded run: OSS CAD Suite — Yosys 0.72+162,
SymbiYosys, Z3 4.15.5, Boolector 3.2.4.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 21 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [crypto_control_regression.sby](crypto_control_regression.sby)
- [galactus_crypto_formal.v](galactus_crypto_formal.v)
- [galactus_crypto_zeroize_attack_formal.v](galactus_crypto_zeroize_attack_formal.v)
- [pulse_refusal_induction_072.ys](pulse_refusal_induction_072.ys)
- [pulse_zeroize_attack_boolector.sby](pulse_zeroize_attack_boolector.sby)
- [pulse_zeroize_attack_z3.sby](pulse_zeroize_attack_z3.sby)
- [pulse_zeroize_sat_filed_flow.ys](pulse_zeroize_sat_filed_flow.ys)
- [pulse_zeroize_sat_lower_bmc6.ys](pulse_zeroize_sat_lower_bmc6.ys)
- [qubit_pulse_sequencer_refusal_model.v](qubit_pulse_sequencer_refusal_model.v)
- [qubit_pulse_sequencer_zeroize_attack_model.v](qubit_pulse_sequencer_zeroize_attack_model.v)
- [qubit_pulse_sequencer_zeroize_strengthened_model.v](qubit_pulse_sequencer_zeroize_strengthened_model.v)
- [README.md](README.md)
- [run_zeroize_attack.py](run_zeroize_attack.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [stub_lms_verify.v](stub_lms_verify.v)
- [stub_sha256_stream.v](stub_sha256_stream.v)
- [test_zeroize_proof_attack.py](test_zeroize_proof_attack.py)
- [zeroize_attack_boolector.sby](zeroize_attack_boolector.sby)
- [zeroize_attack_z3.sby](zeroize_attack_z3.sby)
- [zeroize_proof_attack_results_2026-12-31.log](zeroize_proof_attack_results_2026-12-31.log)
- [zeroize_proof_attack_summary_2026-12-31.json](zeroize_proof_attack_summary_2026-12-31.json)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
