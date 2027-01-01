# Results log (2027-01-01)

Recorded run of `test_q9_phase_fault_rtl.py` in this package,
Python 3.12.3, pytest 9.2.0, Icarus Verilog 14.0 (iverilog and
vvp), on branch q9-phase-fault-rtl-2027-01-01 from main head
bbffdd58f6afd345d3034a88ef21bbb2e73a967c.

## Pytest runner

10 tests, 10 passed, 0 failed (79.04 s):

- test_corrector_tb_directed_checks_and_exhaustive_counts PASSED
- test_encoder_matches_python_on_all_data_words PASSED
- test_rtl_matches_python_on_all_clean_codewords PASSED
- test_rtl_matches_python_dual_syndrome_table PASSED
- test_rtl_matches_python_on_double_fault_audit_set PASSED
- test_rtl_matches_python_on_triple_fault_reference_set PASSED
- test_rtl_matches_python_on_sampled_singles_and_random_words PASSED
- test_correct_stage_tb_passes PASSED
- test_existing_q9_rtl_testbenches_still_pass PASSED
- test_python_and_existing_rtl_sources_unmodified PASSED

## RTL directed bench (tb_q9_phase_corrector)

- TB_Q9_PHASE_CORRECTOR_PASS checks=153 errors=0
- Encoder directed values: (0,1,2,3) gives (0,1,8,2,3,4,7,5,6);
  zero data gives the zero word; all-eight data gives
  (8,8,2,8,8,2,2,2,5); data symbol 9 flagged by inputs_valid
- Single phase faults on the reference codeword: 72 of 72 with
  syndrome values, fault position and correction value checked
  per fault
- Directed detected cases (two faults in one row, two in one
  column): status DETECTED_UNCORRECTABLE, word unchanged
- Directed aliased triple (exponents 1, 8, 8 at units 0, 1, 3):
  miscorrected at unit 4, as the syndrome requires
- Out-of-range readout (value 9) flagged by inputs_valid: checked

## Exhaustive single-fault proof (inside the RTL bench)

- SINGLE total=472392 corrected=472392 errors=0
- Every codeword (6,561), every unit (9), every exponent (1-8):
  the corrected word is the original codeword, the fault position
  is the faulted unit, and the correction value is minus the
  exponent mod 9, on all 472,392 cases

## Multi-unit fault behaviour (RTL counts, matched by Python)

- Double faults over the reference codeword: total 2304,
  detected 2304, miscorrected 0, returned as original 0,
  passed as clean 0
- Triple faults over the reference codeword: total 43008,
  detected 42720, miscorrected 288, returned as original 0,
  passed as clean 0

## RTL versus Python cross-check

Python code of record: `encode`, `syndrome`, `correct_shift` and
`dual_syndrome_table` in `q9_phase_fault.py`, loaded from its
original location, unmodified. Field-by-field agreement (syndrome
sums, status code, corrected word, fault position, correction
value) on every case:

- Encoder, all data words: 6,561 of 6,561
- Corrector, all clean codewords: 6,561 of 6,561
- Dual syndrome table entries: 72 of 72 (position and correction
  also checked against the model's own table)
- Model double-fault audit set (16 seeded data states x 2,304
  fault pairs, seed 20261219 as in the model): 36,864 of 36,864,
  every case DETECTED_UNCORRECTABLE, matching the model's audit
- Triple faults over the reference codeword: 43,008 of 43,008
- Sampled single faults (64 seeded codewords x 72): 4,608 of 4,608
- Seeded random words: 20,000 of 20,000
- Total comparisons: 117,674, agreement on every one

## Registered stage bench (tb_q9_phase_correct_stage)

- TB_Q9_PHASE_CORRECT_STAGE_PASS checks=9 errors=0
- Faulty readout (reference codeword, unit 4 shifted by 3):
  correct_enable latches the reference codeword with status
  CORRECTED, fault_position 4, correction_value 6; done pulses
  for exactly one cycle; latched result held while enable low
- Clean readout latched as CLEAN; reset clears outputs and done

## Existing Q9 RTL benches, unmodified sources

- tb_q9_control_fsm: Q9_CONTROL_FSM_PASS
- tb_u9_bridge: PASS tb_u9_bridge

## Lint and synthesis smoke

- Verilator 5.055 `--lint-only -Wall`: clean on all three tops
  (q9_phase_corrector, q9_phase_encode, q9_phase_correct_stage).
  One waiver in q9_phase_correct_stage: UNUSEDSIGNAL on the
  decoder flag and syndrome readout wires, carried for a control
  layer as in q9-qec-rtl-decoder-2026-12-31
- Yosys 0.71 `synth`: completes on all three tops. Local cell
  counts excluding submodules: q9_phase_encode 198,
  q9_phase_corrector 281, q9_phase_correct_stage 47

## Source integrity

`git status --porcelain` over
`sol-lattice/sol_ai_lattice-2026-12-20/q9` is empty in the working
tree: no Python Q9 code and no existing Q9 RTL was modified.
SHA-256 of the Python model of record, before and after this
build, identical:
d6c17c2d65a1fe483b2137ab0ccca178a9eb3fc3970dbc0954d1407b3bd4821b
(`q9_phase_fault.py`).

Paper and simulation only. Quantum simulation only. No hardware
was built or flashed.
