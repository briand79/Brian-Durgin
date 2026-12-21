# Master Note — Q9 Phase-Fault Correction Layer, 2026-12-19

Note file only. Nothing in this note was inserted into
MASTER_FILE_COMPLETE.md or any other master file.

Brian Durgin, 2026-12-19. Designs: Brian. Code written by Muse under
Brian's orders. Paper and simulation only, quantum simulation only, no
physical qubit or chip, fabrication next and not done.

- Layer: phase-fault correction by Fourier-dual decoding over Z9, the
  named next layer after the 2026-12-19 nine-unit shift-fault layer,
  which left phase faults uncorrected.
- Construction: logical data states are Fourier encoded per unit. The
  inverse Fourier transform conjugates a phase fault of exponent e into
  a pure shift fault of amount e (verified, largest deviation 6.66e-16).
  Row and column sums of the Fourier-domain word are the dual syndromes;
  correction is applied in the Fourier domain, then the forward Fourier
  transform restores the state.
- Computational invisibility by exhaustion: 472,392 of 472,392 single
  phase faults (6,561 codewords, 9 positions, 8 exponents) leave
  computational probabilities and syndrome unchanged.
- Dual syndrome table: 72 single phase faults, 72 distinct dual
  syndromes, 0 collisions.
- Three-unit repetition sub-block, full 729-dimensional state vector:
  216 of 216 single phase faults corrected, final fidelity 1 within
  tolerance, largest fidelity error 1.53e-14; clean 9 of 9.
- Nine-unit product code, sparse product-state simulation, sample
  stated honestly: 1,024 seeded data states, all 72 single phase faults
  each, 73,728 of 73,728 corrected, largest unit fidelity error
  2.0e-15.
- Double phase faults: 36,864 trials (16 seeded states, all 2,304 fault
  pairs each): 36,864 detected uncorrectable, 0 miscorrected, 0 returned
  as original, 0 passed as clean. Detected, not corrected.
- Tests: test_q9_phase_fault.py, 6,178 checks, PASS. This build only;
  never merged with other builds or their counts.
- Limits: a phase fault on one basis codeword is only a global phase;
  correction is shown on Fourier-encoded superposition states. Sparse
  simulation stores 81 amplitudes per product state, never a 9^9
  vector. No claim for triple phase faults, or for combined shift and
  phase protection in one pass. Mod 9 composite ring, no division by 3
  or 6 anywhere.
- Package folder: Q9_PHASE_FAULT_CORRECTION_2026-12-19, with
  q9_phase_fault.py, test_q9_phase_fault.py,
  q9_phase_fault_report.json, test_q9_phase_fault_results.json,
  Q9_PHASE_FAULT_CORRECTION_2026-12-19.md, make_cheat_sheet.py and
  CHEAT_SHEET_Q9_PHASE_FAULT_2026-12-19.png, zipped alongside the
  folder. Not for any film.
