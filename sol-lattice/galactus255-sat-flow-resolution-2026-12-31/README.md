# Sat-flow resolution — the sat/smtbmc disagreement is settled

The zeroize proof attack (PR #143) and the envelope proof attack
(PR #144) each recorded a residual disagreement they did not resolve:
the Yosys `sat` flow reported failures on models that the smtbmc flows
(Z3, Boolector, and ABC PDR) prove. This package finds the cause,
settles it with evidence, and files corrected sat scripts under which
the two flows agree on both models.

**No claim status changes.** All 19 claims remain `proven_unbounded`
on the smtbmc/PDR evidence of PRs #140, #143 and #144. No design RTL
changes. The two attack packages' "not resolved" notes are superseded
by this package.

## The cause

The filed sat scripts are wrong, in two compounding ways:

1. **They omit `chformal -lower`.** Under Yosys 0.72 the assertions
   become `$check` cells, and the `sat` command has no SAT model for
   `$check` cells, so the filed scripts error before solving
   ("No SAT model available for cell ... ($check)"). This half was
   already found by the zeroize attack.
2. **They omit `-set-assumes`.** Yosys `sat` does not enforce `$assume`
   cells under `-prove-asserts` unless `-set-assumes` is passed; the
   assumptions are silently dropped, and `sat` solves a different
   problem — the design without its harness's environment
   assumptions. smtbmc enforces `$assume` cells by construction.
   Every sat "counterexample" in the two attack packages is a trace
   that violates a harness `$assume`.

smtbmc was right. The designs and the harnesses were right. Only the
sat invocations were under-specified.

## Evidence

### Sequencer (zeroize package, PR #143)

Reproduction, on `qubit_pulse_sequencer_zeroize_strengthened_model.v`
exactly as filed: the filed script errors on `$check`; the lowered
variant (`pulse_zeroize_sat_lower_bmc6.ys`) passes BMC seq 1–3 and
fails seq 4–6, as recorded. Bisecting the assertions one at a time
shows a single failing assertion — line 335, an auxiliary invariant,
not one of the two claims:

```
assert (!f_swept || st == S_ZERO || st == S_IDLE);
```

The only way to violate it is to leave S_IDLE via `start` after the
sweep completes, while `f_swept` is still set. The harness forbids
exactly that input: once a zeroize has been seen, `assume (!start)`
(and `!imem_we`, `!wave_we`, probe-pinned addresses). Referee checks:

- **smtbmc with the assumes deleted** (`model_noassume.v`,
  `noassume_bmc.sby`): Z3 fails at the same assertion, line 335, with
  a trace that posits `st = S_ZERO, zaddr = 254`, pulses `zeroize`,
  and holds `start = 1` throughout — the assumption-violating trace.
  The engines agree on the transition relation; they differed only
  on whether the assumptions were in force.
- **Iverilog replay** (`model_simreplay.v`, `tb_replay.v`): the same
  trace replayed against the design in simulation violates line 335
  after the third clock edge — and the model's own `assume`
  statements (lines 316–321) fire on that trace, as Icarus evaluates
  them. The control replay (`tb_control.v`), identical except that
  the assumptions are honored, shows no violation and no assume
  error. The trace is a real state sequence of the bare design, but
  it is outside the environment the harness specifies, so it is not
  a counterexample to the claims as modelled.
- **Corrected sat flow** (`pulse_zeroize_sat_corrected_bmc.ys`:
  `chformal -lower` added, `sat -seq 6 -prove-asserts -set-assumes`):
  SUCCESS at seq 6 on the strengthened model. The corrected temporal
  induction (`pulse_zeroize_sat_corrected_induction.ys`) proves the
  attack model outright: "Induction step proven: SUCCESS!" at
  induction step 1, agreeing with the SBY prove of PR #143.

### Envelope (PR #144)

The filed script errors on `$check`. The PR #140 lowered variant's
induction step failed at every length tried (this run reproduces
step failures at lengths 1–3 before stopping the run; base cases
pass). The harness's assumptions are `assume (rst)` in the first
cycle and `assume (my_addr == h_my_addr)` thereafter — the second
one pins the node's own address across the verdict pipeline, which
claim 3 (`deliver` implies `verdict_dst == my_addr`) depends on.
With the assumptions dropped, the induction step is free to move
`my_addr` mid-window.

Corrected flow (`envelope_sat_corrected_induction.ys`: `async2sync` +
`chformal -lower` added, `sat -tempinduct -set-assumes`): base cases
1–3 pass; induction steps 1 and 2 fail — the claims are not 1- or
2-inductive, exactly as the smtbmc record shows — and **induction
step 3 is proven: SUCCESS**, the same k = 3 at which smtbmc closed.
The sat flow now agrees with smtbmc and PDR on the envelope.

### Minimal reproduction

`min_assume.v` is a three-line FSM with two harness bookkeeping bits;
its assertion is true only under an `$assume` that blocks `start`
once a zeroize has been seen. All registers carry initial values, so
initial-state semantics cannot be the cause. Results:

| Flow | Result |
| --- | --- |
| `sat -seq 4 -prove-asserts` | FAIL |
| `sat -seq 4 -prove-asserts -set-assumes` | SUCCESS |
| smtbmc (SBY, Z3) | PASS |

## Side finding (not the cause)

Yosys 0.72's `sat -dump_vcd` writes only the initial state — the file
ends after an empty second timestamp — even on the minimal model
above, whose proof fails at step 3 or later. Counterexample traces
for the sequencer were therefore taken from the smtbmc referee run
instead. This is a defect in the sat pass's VCD dump, recorded here
because it hampered the original investigations; no result in any
package rests on a sat VCD dump.

## Files

| File | What it is |
| --- | --- |
| `qubit_pulse_sequencer_zeroize_strengthened_model.v` | The sequencer model, byte-identical to PR #143's package. |
| `qubit_pulse_sequencer_zeroize_attack_model.v` | The sequencer attack model, byte-identical to PR #143's package. |
| `sol_lattice_envelope_attack_formal.v` | The envelope harness, byte-identical to PR #144's package. |
| `pulse_zeroize_sat_filed_flow.ys` | The filed sat script, as shipped in PR #143 (errors on `$check`). |
| `pulse_zeroize_sat_lower_bmc6.ys` | PR #143's lowered variant (fails seq 4–6). |
| `pulse_zeroize_sat_corrected_bmc.ys` | Corrected: `chformal -lower` + `-set-assumes`. BMC seq 6 SUCCESS. |
| `pulse_zeroize_sat_corrected_induction.ys` | Corrected temporal induction on the attack model. Proven at step 1. |
| `envelope_sat_filed_flow.ys` | The filed envelope sat script, as shipped in PR #144 (errors on `$check`). |
| `envelope_sat_corrected_induction.ys` | Corrected envelope induction: `async2sync` + `chformal -lower` + `-set-assumes`. Proven at step 3. |
| `min_assume.v`, `min_sat_noassumes.ys`, `min_sat_assumes.ys`, `min_smtbmc.sby` | The minimal reproduction and its three runs. |
| `model_noassume.v`, `noassume_bmc.sby` | Referee: the sequencer model with the `$assume` block removed, and the smtbmc job that then fails at line 335. |
| `model_simreplay.v`, `tb_replay.v`, `tb_control.v` | Referee: simulation replay of the counterexample trace, and the assumption-honoring control. `model_simreplay.v` differs from the filed model only in the marked SIM-REPLAY substitutions (the `$anyseq`/`$anyconst` generators have no simulation meaning; two declarations are moved above their first use for Icarus). |
| `run_sat_resolution.py` | Runner: executes all jobs above and writes the results log and summary JSON. |
| `sat_flow_resolution_results_2026-12-31.log` | Full solver output of the recorded run. |
| `sat_flow_resolution_summary_2026-12-31.json` | Per-job outcomes computed from that run, with the mechanism statement. |
| `test_sat_flow_resolution.py` | Package consistency tests (outcomes, model identity with the filed packages, SHA-256 sums, no AI credit lines). |

Tools: OSS CAD Suite — Yosys 0.72+162, SymbiYosys, Z3 4.15.5,
Boolector 3.2.4; Icarus Verilog 12.0 for the replay.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 24 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [envelope_sat_corrected_induction.ys](envelope_sat_corrected_induction.ys)
- [envelope_sat_filed_flow.ys](envelope_sat_filed_flow.ys)
- [min_assume.v](min_assume.v)
- [min_sat_assumes.ys](min_sat_assumes.ys)
- [min_sat_noassumes.ys](min_sat_noassumes.ys)
- [min_smtbmc.sby](min_smtbmc.sby)
- [model_noassume.v](model_noassume.v)
- [model_simreplay.v](model_simreplay.v)
- [noassume_bmc.sby](noassume_bmc.sby)
- [pulse_zeroize_sat_corrected_bmc.ys](pulse_zeroize_sat_corrected_bmc.ys)
- [pulse_zeroize_sat_corrected_induction.ys](pulse_zeroize_sat_corrected_induction.ys)
- [pulse_zeroize_sat_filed_flow.ys](pulse_zeroize_sat_filed_flow.ys)
- [pulse_zeroize_sat_lower_bmc6.ys](pulse_zeroize_sat_lower_bmc6.ys)
- [qubit_pulse_sequencer_zeroize_attack_model.v](qubit_pulse_sequencer_zeroize_attack_model.v)
- [qubit_pulse_sequencer_zeroize_strengthened_model.v](qubit_pulse_sequencer_zeroize_strengthened_model.v)
- [README.md](README.md)
- [run_sat_resolution.py](run_sat_resolution.py)
- [sat_flow_resolution_results_2026-12-31.log](sat_flow_resolution_results_2026-12-31.log)
- [sat_flow_resolution_summary_2026-12-31.json](sat_flow_resolution_summary_2026-12-31.json)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_envelope_attack_formal.v](sol_lattice_envelope_attack_formal.v)
- [tb_control.v](tb_control.v)
- [tb_replay.v](tb_replay.v)
- [test_sat_flow_resolution.py](test_sat_flow_resolution.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
