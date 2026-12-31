# Galactus-255 per-block fuzz harnesses: Q9 control FSM, qubit pulse sequencer, lms_verify (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Paper and simulation only. No physical board was used. No real keys, secrets, or keystores are included. The three target RTL blocks are unchanged; these harnesses only drive and monitor them.

## Why this package exists

The 2026-12-30/31 fuzz suites (see `sol-lattice/galactus255-security-fuzz-hardening-2026-12-31/`, 133,720 RTL checks reported for that build) fuzz the chip top and gateway surfaces. The Q9 control FSM (`q9_control_fsm.v`), the qubit pulse sequencer (`qubit_pulse_sequencer.v`), and `lms_verify.v` had directed testbenches but no fuzz harnesses of their own. This package adds one seeded fuzz harness per block, following the same patterns: Verilog benches driven by recorded seeds, an Omega-clean Python pytest runner, exact check counts, and a results log.

## Harnesses

- `tb_q9_control_fsm_fuzz.v` — random legal and illegal inputs every cycle (start attempts with random law, quorum and test flags, out-of-order done pulses, random all-stop, mid-run reset, and periodic illegal-state injection with the state forced to 7). A cycle-exact reference model runs beside the DUT. Invariants: state matches the model; `drive_enable` only in GATE, `readout_enable` only in READOUT, `correct_enable` only in CORRECT, `hold` only in HOLD; all-stop forces HOLD; a no-quorum start lands in HOLD.
- `tb_qubit_pulse_sequencer_fuzz.v` — random programs mixing legal opcodes with malformed opcodes (0x0, 0x6..0xE), random channels, random declared channel masks, random loop targets and counts, random waveform data, random ADC traffic, plus injected abort and zeroize. Invariants checked on every monitored cycle: the sequencer refuses unknown opcodes (fault code 1 with the alert) and undeclared channels (fault code 2 with the alert); `dac_valid` and `adc_trig` never assert outside the latched declared mask; DAC data is zero where valid is low; fault codes stay in 0..5; the readout FIFO count never exceeds 64; a run past its cycle budget aborts with fault code 4.
- `tb_lms_verify_fuzz.v` — mutation fuzzing against the RFC 8554 Appendix F Test Case 1 vector (HSS, L=2). Each trial restores the valid baseline and applies one seeded mutation: byte flips in the signature, public key, or message; malformed LMS/OTS typecodes; corrupted L, Nspk, or q; truncated or extended signature or message lengths; zeroed signature chunks; randomized RAM offsets. Invariants: the baseline verifies ok exactly once per seed; every mutated trial finishes with done set, ok clear, and a nonzero error; ok is never asserted while busy; `ram_addr` stays inside the 8 KiB RAM; no trial hangs past the cycle budget.
- `test_per_block_fuzz.py` — Omega-clean pytest runner: compiles and runs every harness on the recorded seeds, re-runs each block's existing directed testbench, and aggregates the exact check counts.
- `RESULTS_LOG.md` — recorded run: per-block check counts, seeds, existing-bench results, and findings.

## Seeds

FSM and sequencer campaigns: 20261231, 777001, 424242. LMS campaign: 20261231 (each LMS trial is a full HSS verification, so the LMS campaign runs one seed with 20 trials). Every failure is reproducible from its recorded seed by re-running the same bench with the same plusargs.

## Quickstart

```sh
python3 -m pytest -v sol-lattice/galactus255-per-block-fuzz-2026-12-31/test_per_block_fuzz.py
cd sol-lattice/galactus255-per-block-fuzz-2026-12-31
sha256sum -c SHA256SUMS.txt
```

Note: the LMS simulations are cycle-heavy in Icarus Verilog (each trial is a complete SHA-256 chain verification); the LMS tests can take tens of minutes on a small machine.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [README.md](README.md)
- [RESULTS_LOG.md](RESULTS_LOG.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_lms_verify_fuzz.v](tb_lms_verify_fuzz.v)
- [tb_q9_control_fsm_fuzz.v](tb_q9_control_fsm_fuzz.v)
- [tb_qubit_pulse_sequencer_fuzz.v](tb_qubit_pulse_sequencer_fuzz.v)
- [test_per_block_fuzz.py](test_per_block_fuzz.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
