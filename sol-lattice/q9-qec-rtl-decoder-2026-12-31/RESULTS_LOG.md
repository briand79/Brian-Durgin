# Results log (2026-12-31)

Recorded run of `test_q9_qec_rtl.py` in this package, Python 3.12.3,
pytest 9.2.0, Icarus Verilog (iverilog and vvp), on branch
cursor/q9-qec-rtl-decoder-2026-12-31 from main head 3c61d9f.

## Pytest runner

6 tests, 6 passed, 0 failed (5.30 s):

- test_decoder_tb_directed_checks_and_fault_counts PASSED
- test_rtl_matches_python_decoder_on_all_triples PASSED
- test_rtl_matches_python_on_injected_fault_sets PASSED
- test_fsm_integration_tb_passes PASSED
- test_existing_q9_rtl_testbenches_still_pass PASSED
- test_python_and_existing_rtl_sources_unmodified PASSED

## RTL directed bench (tb_q9_qec_decoder)

- TB_Q9_QEC_DECODER_PASS checks=451 errors=0
- No-fault passthrough: 9 of 9 values, syndrome 00, fault_code 0
- Single-unit faults: 216 of 216 corrected (9 values x 3 units x 8
  shifts), syndrome pair checked per fault position and shift
- Out-of-range readout (value 9) flagged by inputs_valid: checked

## RTL versus Python cross-check

Python code of record: `syndrome` and `correct_single_shift` in
`chip_complete.py`, loaded from its original location, unmodified.

- All readout triples compared: 729
- Full agreement (syndrome pair, fault code, corrected triple,
  corrected value): 729 of 729
- No-fault subset agreement: 9 of 9
- Injected single-fault subset agreement: 216 of 216
- Status distribution over all 729 triples, identical in RTL and
  Python: no fault 9, unit0 72, unit1 72, unit2 72, uncorrectable 504

## Multi-unit fault behaviour (RTL counts, matched by Python)

- Double faults: total 1728, detected uncorrectable 1512, aliased to a
  wrong correction 216, returned as original 0
- Triple faults: total 4608, detected uncorrectable 3024, aliased or
  clean-looking wrong 1584, returned as original 0

## FSM integration bench (tb_q9_qec_fsm_integration)

- TB_Q9_QEC_FSM_INTEGRATION_PASS
- Unit1 fault at READOUT: FSM enters CORRECT, correct_enable latches
  corrected triple (5, 5, 5) with fault_code 2 (unit1), stage done
  pulses for exactly one cycle in DONE, FSM returns to IDLE
- Clean readout: syndrome zero, CORRECT skipped, FSM goes to DONE

## Existing Q9 RTL benches, unmodified sources

- tb_q9_control_fsm: Q9_CONTROL_FSM_PASS
- tb_u9_bridge: PASS tb_u9_bridge

## Source integrity

`git status --porcelain` over
`sol-lattice/sol_ai_lattice-2026-12-20/q9` is empty in the working
tree: no Python Q9 code and no existing Q9 RTL was modified.

Paper and simulation only. No hardware was built or flashed.
