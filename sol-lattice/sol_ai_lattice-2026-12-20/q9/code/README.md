# code

This directory index lists tracked files and subfolders. Consult the linked files and project documentation for their purpose and status.

## Commands and input contract

Use `q9_cli.py prime` for the real-amplitude advisory model, or
`q9_cli.py nine-units --seed 19` for a reproducible factorized complex-state run.
See the [Q9 component guide](../README.md) for examples and interpretation.
For a list starting with a negative amplitude, use the equals form, for example
`--amplitudes="-1,0,0,0,0,0,0,0,0"`, so argparse does not treat it as an option.

Each local state must contain exactly nine finite numeric amplitudes with a
nonzero norm. The complex model rejects booleans, strings and wrong shapes;
normalization scales real and imaginary parts before calculating the norm.
The nine-unit operations require exactly nine local states. Basis indices and
quorum counts must be integers, and gate flags must be booleans.
The fixed law order is preserved for valid inputs.

Dense operations have a 64 MiB estimated working-array budget. Full nine-unit
tensors are intentionally refused; use `apply_coin_all_units` and
`sample_all_units` instead. `apply_coin_tensor` also accepts smaller reference
tensors with one through nine axes of length nine, subject to that budget.
Explicit coin matrices remain limited to one through three units.

## Focused tests

From the repository root in PowerShell:

```powershell
$env:PYTHONPATH = (Resolve-Path .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code).Path
python -m pytest -q .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\test_quantum_nine_prime.py .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\test_quantum_nine_nine_units.py .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\test_q9_cli.py
python -m pytest -q .\sol-lattice\q9-nine-unit-rtl-model-2026-12-31\test_q9_nine_unit_rtl_model.py
python -m pytest -q .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\Q9_CHIP_NEXT_LAYER_2026-12-19\test_q9_fault_qec.py .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\q9_phase_fault_correction_2026-12-19\test_q9_phase_fault.py
python -m pytest -q .\sol-lattice\q9-phase-fault-rtl-2027-01-01\test_q9_phase_fault_rtl.py
```

Both RTL commands additionally require `iverilog` and `vvp` on PATH. The
nine-unit command
compares actual RTL results with Python for the coin, probabilities, SUM gate,
readout and nine-unit top. The Linux workflow runs both sets. Missing RTL tools
are an explicit failure, not evidence of equivalence. Historical result files
are not refreshed or treated as new measurements by these changes.
The phase-fault RTL suite also checks that the Q9 worktree is clean; run its full
suite on committed changes. Its numerical/RTL cases can be run during editing
with `-k "not python_and_existing_rtl_sources_unmodified"`.

## Contents

- [chip_complete_2026-12-19/](chip_complete_2026-12-19/)
- [Q9_CHIP_NEXT_LAYER_2026-12-19/](Q9_CHIP_NEXT_LAYER_2026-12-19/)
- [q9_phase_fault_correction_2026-12-19/](q9_phase_fault_correction_2026-12-19/)
- [rtl/](rtl/)
- [tb/](tb/)
- [quantum_nine_nine_units.py](quantum_nine_nine_units.py)
- [quantum_nine_prime.py](quantum_nine_prime.py)
- [test_quantum_nine_nine_units.py](test_quantum_nine_nine_units.py)
- [test_quantum_nine_prime.py](test_quantum_nine_prime.py)

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 5 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [chip_complete_2026-12-19/](chip_complete_2026-12-19/README.md)
- [Q9_CHIP_NEXT_LAYER_2026-12-19/](Q9_CHIP_NEXT_LAYER_2026-12-19/README.md)
- [q9_phase_fault_correction_2026-12-19/](q9_phase_fault_correction_2026-12-19/README.md)
- [rtl/](rtl/README.md)
- [tb/](tb/README.md)

## Manifest

- [q9_cli.py](q9_cli.py)
- [quantum_nine_nine_units.py](quantum_nine_nine_units.py)
- [quantum_nine_prime.py](quantum_nine_prime.py)
- [README.md](README.md)
- [test_q9_cli.py](test_q9_cli.py)
- [test_quantum_nine_nine_units.py](test_quantum_nine_nine_units.py)
- [test_quantum_nine_prime.py](test_quantum_nine_prime.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
