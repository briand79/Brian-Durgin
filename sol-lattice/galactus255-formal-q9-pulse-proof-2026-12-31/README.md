# Galactus-255 Q9 and pulse sequencer formal proof — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Item C7 of the chip coding inventory: formal proofs for the three Q9 control
blocks that the earlier formal packages (galactus255-formal-verification-2026-12-30,
galactus255-formal-node-proof-2026-12-31, and the envelope package of PR 119)
did not cover — `qubit_pulse_sequencer`, `q9_control_fsm` and `u9_bridge` —
following the same method as those packages: Yosys 0.33 built-in `sat` prover,
bounded model checking plus temporal induction, with per-claim status filed
exactly where the solver stopped.

## Sources

- `qubit_pulse_sequencer.v` — byte-identical copy of the sequencer in
  `galactus255-selfcontained-ci-2026-12-30/rtl/` (also identical in the
  hardened-v2 and eth-udp-gateway trees), SHA-256
  `0002a4977920daeca3da67128e9f118b8485dd8b5d49891783643e851fa28968`.
- `q9_control_fsm.v` — copy from
  `sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/rtl/`, SHA-256
  `80c81f986f22e0dac41c6e15fb64db8d2415cd45996ecb10374dbe5be940c90a`.
- `u9_bridge.v` — copy from `sol_ai_lattice-2026-12-20/q9/code/rtl/`, SHA-256
  `ca1a7a664d83087d319bea8fce3dce994fcf54e1ed8b5e3e7329321d80f2235d`.

Each `*_formal.v` file is that source with one `` `ifdef FORMAL `` section
added before `endmodule` (assertions, a reset-seen flag, and for the sequencer
the zeroize probe registers). Nothing else differs; a pytest case strips the
FORMAL section and checks the copy is line-for-line the original.

The two FSM/bridge designs use asynchronous resets, which the Yosys `sat`
prover cannot import (`$adffe` cells), so their harnesses run `async2sync`
before solving: the claims are cycle-level statements and are checked with
resets sampled at clock edges. The sequencer reset is synchronous and needs
no conversion.

## Claims and status

### qubit_pulse_sequencer — refusal claims: PROVEN UNBOUNDED

Model: `qubit_pulse_sequencer_refusal_model.v` (see Method). BMC depth 40:
`SAT proof finished - no model found: SUCCESS`. Temporal induction:
base case and induction step proven at length 2 — the claims hold for all
time, not only to a bounded depth.

1. An unknown or undeclared opcode starts no channel player and no capture
   (play_start and meas_start stay zero in the execute cycle).
2. An unknown opcode raises fault with code F_OPCODE, halts the sequencer,
   and leaves dac_valid and adc_trig at zero on the next cycle (when zeroize
   and abort do not coincide; those take priority with their own fault codes).
3. An undeclared-channel PLAY or MEASURE raises fault with code F_UNDECL and
   leaves dac_valid and adc_trig at zero on the next cycle (same priority
   note).

### qubit_pulse_sequencer — zeroize claims: NOT DISCHARGED in this environment

Model: `qubit_pulse_sequencer_zeroize_model.v` (see Method).

4. Zeroize clears the instruction memory (read back as zero on the imem read
   port at an arbitrary probed address, with the probe held, no new writes or
   starts, and no new zeroize request).
5. Zeroize clears every waveform bank (read back as zero on the wave read
   port at an arbitrary probed channel and address, under the same
   held-probe conditions).

Where the solver stopped, exactly: BMC at depth 270 (the depth a full
256-cycle sweep plus readback needs) was killed out of memory in this
sandbox (~8 GB, shared with sibling jobs) on every attempt. Temporal
induction on the same model proved its base case at every length from 1 to
25, but the induction step failed at every one of those lengths and the run
was killed out of memory during the length-26 base case. The claims are
therefore filed as not discharged: no counterexample to claims 4 or 5 was
found in any run, and they are not marked proven. A direct attempt on the
full unabstracted sequencer (`qubit_pulse_sequencer_formal.v`,
`pulse_full_preprocess.ys`) did not finish `memory_map`/`opt` preprocessing
within 240 s in this environment, and the Yosys 0.33 `sat` prover cannot
import the unmapped `$memwr_v2` cells at all, which is why the two
abstracted models above were used.

### q9_control_fsm — PROVEN UNBOUNDED

BMC depth 20: SUCCESS. Temporal induction: base case and induction step
proven at length 2.

1. drive_enable asserts only in the GATE state.
2. readout_enable asserts only in the READOUT state.
3. correct_enable asserts only in the CORRECT state.
4. The three enables are pairwise mutually exclusive and none asserts in HOLD.
5. all_stop forces the HOLD state on the next cycle.
6. A start from IDLE without law_ok, quorum_ok and test_ok all set lands in
   HOLD (no drive).
7. A start from IDLE with law_ok, quorum_ok and test_ok all set lands in
   CALIBRATE.
8. GATE is entered only from CALIBRATE, READOUT only from GATE, CORRECT only
   from READOUT.
9. The state never takes the illegal value 7 after reset.

### u9_bridge — PROVEN UNBOUNDED

BMC depth 90: SUCCESS. Temporal induction: base case and induction step
proven at length 4.

1. adc_convst_a_n and adc_convst_b_n are low only inside the ADC_CONV_LOW
   window, and the window count never exceeds CONVST_PULSE_CLKS.
2. adc_rd_n is low only inside the ADC_RD_LOW and ADC_RD_HIGH windows.
3. adc_valid is high only in the ADC_HOLD state.
4. adc_valid rises only on completion of a full readout (previous state
   ADC_RD_HIGH with word index 7).
5. A convst strobe falls only on a trigger accepted in ADC_IDLE with
   dac_valid low, on the bank selected by trig_ch[3].
6. dac_sclk is high only inside the DAC_SHIFT window and dac_sync_n is low
   only inside that window.
7. dac_sync_n falls only on a launched transfer (previous state DAC_IDLE
   with a pending word).
8. dac_ldac_n is low only inside the DAC_LDAC_LOW window and falls only
   after the DAC busy wait with dac_busy_n high.
9. tdm_oe is high only while adc_valid is high (the shared bus is driven
   only inside the ADC output window).

## Method notes for the sequencer models

The full sequencer carries 16 waveform banks of 256x16 bits, a 256x32
instruction memory and a 64x52 readout FIFO; after `memory_map` that state
is far beyond this sandbox (preprocessing alone exceeds 240 s, and the
depth-270 SAT problem is OOM-killed). Two sound abstractions are used
instead, each documented in a banner comment in its file:

- Refusal model: instruction memory, waveform bank data and FIFO data are
  replaced by free (`$anyseq`) values. The claimed control outputs
  (play_start, meas_start, fault, fault_code, dac_valid, adc_trig, busy) do
  not depend on memory data, and the fetched instruction word is
  over-approximated as an arbitrary word each cycle, so a proof on this
  model covers the real design. All control logic is unchanged.
- Zeroize model: for the instruction memory and for each waveform bank only
  the single word at an arbitrary solver-chosen probe address (`$anyconst`)
  is kept; reads at any other address return free values and the FIFO data
  is free. Writes at the probe address follow the real conditions exactly
  and the zeroize sweep control is unchanged, so a proof on this model
  covers the real design at every address and channel. Helper assertions
  (flag consistency, and probe words zero once the sweep has passed the
  probe) are included to strengthen induction; they are scaffolding, not
  claims.

## Fuzz coverage — checked first, not duplicated

The sibling package `galactus255-per-block-fuzz-2026-12-31` (item C12, on its
own branch `cursor/galactus255-per-block-fuzz-2026-12-31` at the time of this
build) already carries seeded fuzz benches for `qubit_pulse_sequencer`
(`tb_qubit_pulse_sequencer_fuzz.v`) and `q9_control_fsm`
(`tb_q9_control_fsm_fuzz.v`). Those are deliberately NOT duplicated here.
The sibling package has no `u9_bridge` bench, so this package adds exactly
one light seeded bench for that gap: `tb_u9_bridge_fuzz.v` (iverilog,
plusarg seed and cycle count; pin-level invariants on the convst, rd, sync,
sclk, ldac, adc_valid and tdm_oe strobes). Recorded run (`fuzz_u9_bridge_results_2026-12-31.log`): 8 seeds
(20261231, 777, 424242, 13579, 24680, 999331, 5150, 8675309) x 20,000 cycles
= 160,000 cycles, 1,440,000 invariant checks, 0 fails; every seed exercised
real traffic (50-157 convst cycles, 2,818-7,704 sync-window cycles and
66-196 adc_valid cycles per seed). The pytest suite reruns the bench at
3 seeds x 3,000 cycles.

## Reproduce

```sh
python3 run_proofs.py
python3 -m pytest test_formal_q9_pulse_package.py -q
```

`run_proofs.py` reruns the full-model preprocessing attempt and all eight
solver scripts with per-run timeouts and rewrites the results log and
summary JSON; a run that times out, fails, or is killed is recorded as not
discharged, never as proven. Depths: refusal BMC 40, induction unrolling
16; zeroize BMC 270 (a full zeroize sweep is 256 cycles, so the depth
covers request to readback), induction unrolling 30; FSM BMC 20, induction
unrolling 12; bridge BMC 90 (covers a full ADC readout and a full 24-bit
DAC transfer), induction unrolling 40.

## Scope notes

- The sequencer zeroize claims are stated on the module read ports at an
  arbitrary solver-chosen probe address and channel, under the stated
  conditions that the probe inputs are held and no new instruction or
  waveform writes, no new start and no new zeroize request are issued after
  the request under test. That is the observable form of "zeroize clears
  the memories": every address and channel is reachable by the probe,
  because the solver chooses the probe freely.
- This is a paper/simulation result about the RTL as filed. It does not
  change any register map, board file or build step, and it is not a
  hardware result.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 25 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [bridge_proof_bmc.ys](bridge_proof_bmc.ys)
- [bridge_proof_induction.ys](bridge_proof_induction.ys)
- [formal_q9_pulse_proof_results_2026-12-31.log](formal_q9_pulse_proof_results_2026-12-31.log)
- [formal_q9_pulse_proof_summary_2026-12-31.json](formal_q9_pulse_proof_summary_2026-12-31.json)
- [fsm_proof_bmc.ys](fsm_proof_bmc.ys)
- [fsm_proof_induction.ys](fsm_proof_induction.ys)
- [fuzz_u9_bridge_results_2026-12-31.log](fuzz_u9_bridge_results_2026-12-31.log)
- [pulse_full_preprocess.ys](pulse_full_preprocess.ys)
- [pulse_proof_bmc.ys](pulse_proof_bmc.ys)
- [pulse_proof_induction.ys](pulse_proof_induction.ys)
- [pulse_zeroize_bmc.ys](pulse_zeroize_bmc.ys)
- [pulse_zeroize_induction.ys](pulse_zeroize_induction.ys)
- [q9_control_fsm.v](q9_control_fsm.v)
- [q9_control_fsm_formal.v](q9_control_fsm_formal.v)
- [qubit_pulse_sequencer.v](qubit_pulse_sequencer.v)
- [qubit_pulse_sequencer_formal.v](qubit_pulse_sequencer_formal.v)
- [qubit_pulse_sequencer_refusal_model.v](qubit_pulse_sequencer_refusal_model.v)
- [qubit_pulse_sequencer_zeroize_model.v](qubit_pulse_sequencer_zeroize_model.v)
- [README.md](README.md)
- [run_proofs.py](run_proofs.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_u9_bridge_fuzz.v](tb_u9_bridge_fuzz.v)
- [test_formal_q9_pulse_package.py](test_formal_q9_pulse_package.py)
- [u9_bridge.v](u9_bridge.v)
- [u9_bridge_formal.v](u9_bridge_formal.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
