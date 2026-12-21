# Quantum Nine Prime — Phase-Fault Correction Layer

Brian Durgin, 2026-12-19. Designs, laws, architecture and rulings: Brian.
Code written by Muse under Brian's orders, open source under Brian's name.
Paper and simulation only. Quantum simulation only. Software, formulas and
tests held and complete; fabrication is next and not done. No physical
qubit, QKD, QRNG or chip is claimed, and the quantum nine level is not
reached physically. This package is not for any film.

## Why this layer

The nine-unit fault layer of 2026-12-19 (q9_fault_qec.py) corrected shift
faults in the computational basis exhaustively, and named phase faults as
the open next layer, explicitly not corrected there. This package is that
named next layer: a genuine phase-fault correction layer built on
Fourier-dual decoding over Z9.

## The construction

Nine units q0 to q8, each a nine-state unit over Z9, same 3 by 3 product
code as the shift layer: encode(data4) places four data symbols and five
check symbols so every row sum and every column sum is 0 mod 9.

- A phase fault at one unit multiplies that unit's computational-basis
  amplitudes by omega raised to (exponent times value), where
  omega = exp(2 pi i / 9) and the exponent runs 1 to 8. This is the same
  phase-fault definition the shift layer used.
- Logical data states for this layer are Fourier encoded: each unit is
  prepared in the per-unit Fourier transform of its codeword value, so
  the data word lives in the Fourier domain and the state is a genuine
  superposition in the computational basis.
- Conjugation fact, verified numerically: the inverse Fourier transform
  conjugates a phase fault of exponent e into a pure shift fault of the
  same amount e. The largest deviation of the conjugated operator from a
  pure shift permutation is 6.66e-16, at rounding level.
- Decoding: apply the inverse Fourier transform unit by unit. The phase
  fault is now a shift fault on the Fourier-domain word. The row and
  column sums of that word, the dual syndromes, name the faulted unit
  and the shift. The correction is applied as a shift in the Fourier
  domain, then the forward Fourier transform restores the state.

## Measured results

- Computational invisibility, proof by exhaustion: every codeword
  (6,561), every unit (9), every exponent (8): 472,392 of 472,392 cases
  leave the computational-basis probabilities and the computational
  syndrome exactly unchanged. A phase fault cannot be seen, or
  corrected, from the computational basis alone.
- Dual syndrome table: all 9 positions times 8 exponents give 72 single
  phase faults and 72 distinct dual syndromes, 0 collisions, verified
  computationally. One dual syndrome names one fault, so decoding never
  has to guess between two single faults.
- Full state-vector correction, three-unit repetition sub-block,
  dimension 729: every logical value (9), every position (3), every
  exponent (8): 216 of 216 phase faults corrected end to end, apply
  fault, inverse Fourier transform, repetition-syndrome shift
  correction, forward Fourier transform. Final state fidelity is 1
  within tolerance in every case; the largest fidelity error seen is
  1.53e-14. Clean states: 9 of 9 pass through untouched.
- Sparse-state simulation, nine-unit product code: product states are
  stored as nine unit vectors of nine amplitudes (81 amplitudes), never
  as a full 9^9 state vector. Sample, stated honestly: 1,024 seeded
  data states (seed 20261219), every one of the 72 single phase faults
  applied to each, 73,728 trials. Corrected: 73,728 of 73,728, rate
  1.0. Largest unit fidelity error: 2.0e-15. The sample covers data
  states, not faults: for each sampled state the fault set is complete.
- Double phase faults, stated honestly: 16 seeded data states, every
  pair of positions and every pair of exponents, 2,304 fault pairs per
  state, 36,864 trials. Detected as uncorrectable: 36,864 of 36,864.
  Miscorrected to a wrong codeword: 0. Returned as the original: 0.
  Passed as clean: 0. The decoder detects double phase faults and
  refuses; it does not correct them and does not guess.

## Scaling

- Full nine-unit state space: 9^9 = 387,420,489 dimensions, which as a
  complex128 state vector would take 6,198,727,824 bytes. It is counted
  by combinatorics and never allocated.
- Sparse product representation: 81 amplitudes stored per state.
- Three-unit sub-block: full 729-dimensional state vector, allocated
  and checked directly.

## Honest limits

- A phase fault acting on a single computational-basis codeword is only
  a global phase: it does no harm there and needs no correction there.
  Correction is demonstrated where phase faults actually bite, on
  Fourier-encoded superposition states, where a phase fault changes
  relative phases. The test suite checks this directly: a phase fault
  moves the superposition state far from the original (overlap check),
  and correction brings it back.
- The nine-unit simulation is a sparse product-state simulation. The
  logical states used are product states across units in the
  computational basis, entangled only through the code structure in the
  Fourier domain; no claim is made about correcting phase faults on
  arbitrary entangled nine-unit states. The full state-vector check is
  the three-unit block at dimension 729.
- Single phase faults are corrected. Double phase faults are detected,
  not corrected, at the counts above. No claim is made for triple phase
  faults.
- Arithmetic is mod 9, a composite ring: the decoder reads the fault
  magnitude straight from the syndrome value, and no step needs division
  by 3 or 6. No claim is made that needs it.
- This layer corrects phase faults only in the Fourier-encoded basis
  described above. A state that must be protected against both shift
  and phase faults at once needs the two layers composed, which is
  future paper work, not claimed here.
- Paper and simulation only, quantum simulation only. No physical
  qubit, chip, QKD or QRNG. Fabrication is next, not done. Board of
  record unchanged; nothing was ordered, flashed or manufactured for
  this package, and no master file, Drive or GitHub was touched.

## Files

- q9_phase_fault.py — the phase-fault correction layer, runnable, no
  placeholders.
- test_q9_phase_fault.py — 6,178 checks, PASS, this build only, never
  merged with other builds. Includes the exhaustive invisibility count,
  the dual-syndrome uniqueness check, the 729-dimensional state-vector
  audit, the sparse product audit, the double-fault audit and negative
  cases. Writes test_q9_phase_fault_results.json.
- q9_phase_fault_report.json — full measured report from one run.
- test_q9_phase_fault_results.json — test outcome record.
- Q9_PHASE_FAULT_CORRECTION_2026-12-19.md — this report.
- MASTER_NOTE_Q9_PHASE_FAULT_2026-12-19.md — note file only, for the
  master record; nothing was inserted into any master file.
- make_cheat_sheet.py — builds the cheat sheet PNG.
- CHEAT_SHEET_Q9_PHASE_FAULT_2026-12-19.png — cheat sheet, eye-checked.
