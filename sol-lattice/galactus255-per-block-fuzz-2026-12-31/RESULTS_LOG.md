# Per-block fuzz results log (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Paper and simulation only (Icarus Verilog). Target RTL originals unchanged. Recorded on branch `cursor/galactus255-per-block-fuzz-2026-12-31` from `main` at 3c61d9f.

## Fuzz campaigns

### Q9 control FSM — tb_q9_control_fsm_fuzz (+cycles=20000 per seed)

| Seed | Checks | Fails | all_stop cycles | No-quorum starts | Illegal-state injections |
| --- | --- | --- | --- | --- | --- |
| 20261231 | 120861 | 0 | 889 | 919 | 4 |
| 777001 | 120878 | 0 | 909 | 923 | 4 |
| 424242 | 120871 | 0 | 896 | 869 | 4 |
| Total | 362610 | 0 | | | |

### Qubit pulse sequencer — tb_qubit_pulse_sequencer_fuzz (+nprog=60 per seed)

| Seed | Checks | Fails | Unknown-opcode refusals | Undeclared refusals | Done | Aborts | Zeroizes | Budget overruns aborted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261231 | 1274265 | 0 | 25 | 9 | 17 | 6 | 8 | 2 |
| 777001 | 439771 | 0 | 25 | 14 | 16 | 4 | 8 | 1 |
| 424242 | 858090 | 0 | 22 | 16 | 17 | 3 | 8 | 2 |
| Total | 2572126 | 0 | | | | | | |

### lms_verify — tb_lms_verify_fuzz (RFC 8554 TC1 vector, seed 20261231)

| Seed | Checks | Fails | Trials | Baseline accepted | Mutations rejected | Hangs |
| --- | --- | --- | --- | --- | --- | --- |
| 20261231 | 15472743 | 0 | 20 | 1 | 19 | 0 |

Mutation outcomes by kind (all rejected with nonzero err): signature byte flip err 6; public-key byte flip err 6; message byte flip err 6; signature truncated err 4; signature extended err 4; corrupted L err 1; malformed LMS typecode err 2; malformed OTS typecode err 4 (length); signature OTS type mismatch err 3; corrupted q err 5; message length changed err 6; randomized RAM offsets err 1; zeroed signature chunk err 6; tiny signature length err 4; corrupted Nspk err 1; four double-flip trials err 2, 6, 2, 6.

### Grand total

18407479 fuzz checks, 0 fails.

## Existing directed testbenches (re-run, still passing)

- `tb_q9_control_fsm.v`: Q9_CONTROL_FSM_PASS.
- `tb_qubit_pulse_sequencer.v`: RESULT pass=28 fail=0.
- `tb_lms_verify.v`: RESULT pass=22 fail=0 across all 22 RFC 8554 cases. On this shared VM a single-process run of that bench takes well over half an hour, so the 22 cases were executed with the unmodified bench and unmodified case list split into five parallel subset runs (5 + 7 + 5 + 4 + 1 cases, each subset reporting fail=0); the subset split changed only which `lms_cases.vh` lines were included per process, in scratch space outside the repo.

## Findings

None. No invariant violation was found in any block: the FSM never asserted an enable outside its legal states and held on all-stop and no-quorum; the sequencer refused every unknown opcode and undeclared channel access the campaigns produced and never drove an undeclared channel; lms_verify accepted only the unmutated baseline and rejected all 19 seeded mutations with a nonzero error and no hangs. Because there are no findings, there are no seed reproducers to file.

## Reproduce

```sh
python3 -m pytest -v sol-lattice/galactus255-per-block-fuzz-2026-12-31/test_per_block_fuzz.py
```

The pytest runner performs the same compilations and seeded runs recorded here and aggregates the same RESULT lines. The LMS tests are cycle-heavy and can take tens of minutes on a small shared machine.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
