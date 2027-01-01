# q9

Q9 is a collection of mathematical software models and classical RTL models,
not evidence of a fabricated quantum chip. Start with the command interface
below; the dated packages remain separate records rather than one hardware system.

## Run Q9

From the repository root, with Python 3.12 and NumPy installed:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\q9_cli.py prime --amplitudes "1,0,0,0,0,0,0,0,0"
python .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\q9_cli.py nine-units --seed 19 --output .\q9-report.json
```

Both commands print versioned JSON. Saving is optional. Invalid inputs and output
errors return a nonzero exit code with an error on stderr, not a success report.
The nine-unit report records the seed, generator and actual input amplitudes.
Reusing a seed in the same NumPy environment reproduces the run; recorded
amplitudes preserve the exact input independently of future RNG changes.

## Component map

| Component | Purpose | Relationship and limits |
|---|---|---|
| [Prime](code/quantum_nine_prime.py) | Nine real amplitudes, normalized probabilities, advisory spread and modeled coupling | Its `h9` map equals the C9 coin on real vectors. Coupling parameters are a separate model, not hardware calibration. |
| [Nine units](code/quantum_nine_nine_units.py) | Complex local states, C9 evolution and seeded measurement | Stores nine separate local states. This product representation does not represent general entanglement. |
| [Chip paper model](code/chip_complete_2026-12-19/README.md) | SUM/phase gates, readout, pulses, calibration and paper packaging | Its two-unit SUM gate supplies the RTL truth-table reference. Packaging and fabrication entries are paper plans. |
| [Shift-fault correction](code/Q9_CHIP_NEXT_LAYER_2026-12-19/README.md) | Modulo-9 product-code recovery | Separate coding-theory/fault model; not automatically applied by the nine-unit CLI. |
| [Phase-fault correction](code/q9_phase_fault_correction_2026-12-19/README.md) | Phase-fault and correction study | Separate from shift correction and hardware verification. Consult the dated paper for its assumptions. |
| [Nine-unit RTL](../../q9-nine-unit-rtl-model-2026-12-31/README.md) | Classical fixed-point coin, SUM and readout implementation | Existing Python/RTL checks compare the same inputs. Quantization tolerances apply; no quantum chip or physical run is demonstrated. |
| [U9 bridge](code/rtl/README.md) | ADC/DAC bus-control RTL | A distinct interface design, not the nine-unit quantum-state mathematics. |

## Memory and interpretation

Nine nine-state units have `9^9 = 387,420,489` mathematical basis states.
A dense complex128 vector alone needs 6,198,727,824 bytes (about 5.77 GiB),
before operation temporaries. The ordinary CLI keeps only nine local vectors.
Dense helpers enforce a 64 MiB working-array estimate before materializing a
product or converting a tensor; the limit is an allocation guard, not a guarantee
about total process memory. Full nine-unit tensors are refused with instructions
to use factorized states. Small dense tensors remain available for reference checks.

The comparison field retains the historical `2^17` basis count as a
mathematical reference only. A basis-count ratio is not a speed, accuracy,
capacity, or usefulness benchmark, and does not establish superiority over
D-Wave or any physical computer. No hardware advantage is demonstrated here.
Signature and quorum flags in the model are supplied simulation inputs,
not cryptographic verification or authority to control equipment.

## Focused verification

The [code README](code/README.md) gives the targeted Python and existing RTL
cross-check commands. These checks do not require rerunning the phone or laptop
simulators.

## Contents

- [cheat-sheets/](cheat-sheets/)
- [code/](code/)

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 1 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [cheat-sheets/](cheat-sheets/README.md)
- [code/](code/README.md)

## Manifest

- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
