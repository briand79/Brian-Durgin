# Event Horizon startup/shutdown: Quantum 9 helper cleanup (2026-12-20)

Brian authorized this on the 2026-12-20 call ("Go ahead and clean 'em up"). The goal is for Event Horizon to stand alone, with no Quantum 9 code in it.
The originals in source_pull/ were not changed. The cleaned files are in fixes/11_Master_Computer_Code/.

## startup_shutdown_sim.py
Removed:
- Q9_CANDIDATE_GAPS_NM
- q9_grover_matrix()
- q9_advisory() and the ten q9_* fields it wrote into every log entry
- the Inputs.q9_disagree field
- the call to q9_advisory() in step() and entry.update(advisory)
- the tick 69-70 scenario branch that set q9_disagree and logged the event Q9_ADVISORY_DISAGREE_MASTER_USES_CLASSICAL_SOLVER

Everything else is unchanged. The summary matches the original on every field except log_head_hash, which changes because the log entries no longer carry the q9_* fields: a5b58d03...6b26 before, d757df3e...c5b6 after.

## test_startup_shutdown_sim.py
The 7 tests that covered the Q9 helpers were removed. 3 Event Horizon tests replace them:
- test_master_safe_floor_held
- test_classical_solver_holds_source_open_through_tick_70
- test_log_has_no_external_advisory_fields

Result: 39/39 PASS. The original suite had 43 tests.

## startup_shutdown_sim.c
The 5 printf lines that printed q9_* values were removed. The earlier crystal-ledger fix (23.2/24.0) is kept. The file compiles clean with -Wall -Wextra -Werror -fsanitize=address,undefined and runs with rc=0.

## Verification
- grep for q9, quantum or grover in the three cleaned files: 0 matches.
- run_advanced_test.py --target fixes: 73/73 PASS, 0 regressions.
