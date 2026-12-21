# Quantum Nine Prime — Fault Injection and QEC Recovery Across Nine Units

Brian Durgin, 2026-12-19. Designs, laws, architecture and rulings: Brian.
Code written by Muse under Brian's orders, open source under Brian's name.
Paper and simulation only. Software, formulas and tests held and complete;
fabrication is next. No physical qubit, QKD, QRNG or chip is claimed, and
the quantum nine level is not reached physically.

## Why this layer

The nine-units package of 2026-12-19 closed with entangling gates between
units and error correction named as next, not done. The chip-complete
package held a SUM mod 9 gate and a three-unit repetition code. This layer
is the genuinely next step: error correction spanning all nine separate
nine-state units at once, with fault injection measured exhaustively where
exhaustion is possible and by seeded trials where it is not.

## The code

Nine units laid out as a 3 by 3 grid. Four data symbols, five check
symbols, every row sum and every column sum equal to 0 mod 9.

- Units: 9 separate nine-state units, q0 to q8, nine Moore directions
  (not the Eight Laws).
- Coin per unit: C9=(2/9)J9-I9, unitary and Hermitian, verified.
- State space: 9^9 = 387,420,489, verified by combinatorics and closed
  form, not by allocating the 6,198,727,824-byte complex128 state vector.
- Codewords: 9^4 = 6,561. Rate 4/9. Minimum distance 4, verified by
  enumerating every codeword.
- Syndrome: three row sums and three column sums mod 9. A single shift
  fault of any magnitude 1 to 8 lights exactly one row and one column
  with equal syndrome values, which names the unit and the magnitude.

## Measured results, exhaustive where stated

- Single shift faults: 472,392 of 472,392 corrected
  (every codeword, every unit, every magnitude 1 to 8). Rate 1.0.
- Double shift faults: 2,304 of 2,304 detected as uncorrectable,
  0 miscorrected to a wrong codeword. The decoder refuses rather than
  guesses.
- Triple shift faults: 42,720 of 43,008 detected (99.33 percent);
  288 silent-wrong, named honestly. Distance 4 cannot catch every
  triple, and this layer does not claim it does.
- Stuck-at faults: 531,441 of 531,441 recovered to the original word
  (every codeword, every unit, every stuck value 0 to 8).
- Erasures, known positions: every pattern of 1, 2 and 3 erasures
  recovered (9, 36 and 84 patterns); 117 of 126 four-erasure patterns;
  81 of 126 five-erasure patterns; none at 6 or more. A 2 by 2 block
  erasure is refused, not guessed.
- Correlated bursts, 5,000 seeded trials each: one row, one column and
  diagonal bursts detected 5,000 of 5,000; a two-row six-unit burst
  detected 4,961 of 5,000 with 39 silent-wrong, named honestly.

## Seeded recovery sweep

20,000 seeded trials per point, seed 20261219, independent shift fault
probability p per unit. Logical failure means detected-uncorrectable or
silent-wrong. The analytic column is the exact probability of two or
more faults, an upper bound on the expected logical failure rate because
zero and one fault always recover.

| p per unit | clean | corrected | detected | silent-wrong | measured failure | analytic bound |
|---:|---:|---:|---:|---:|---:|---:|
| 0.001 | 19,840 | 159 | 1 | 0 | 0.000050 | 0.000036 |
| 0.003 | 19,470 | 525 | 5 | 0 | 0.000250 | 0.000319 |
| 0.01 | 18,240 | 1,673 | 87 | 0 | 0.004350 | 0.003436 |
| 0.03 | 15,272 | 4,196 | 532 | 0 | 0.026600 | 0.028158 |
| 0.1 | 7,591 | 7,876 | 4,526 | 7 | 0.226650 | 0.225159 |
| 0.2 | 2,631 | 6,192 | 11,144 | 33 | 0.558850 | 0.563792 |

Measured values track the analytic bound within sampling variation.
Silent-wrong outcomes stay at zero until p reaches 0.1.

## Entangling check

SUM mod 9, |a,b> to |a, a+b mod 9>, built as an explicit 81 by 81
matrix: unitarity error 0.0. Applied to a uniform first unit and zero
second unit it produces Schmidt rank 9 with all nine coefficients equal
to 1/3, entanglement entropy log2(9) = 3.1699 bits, the maximum for two
nine-state units. This is a simulation of the gate, not a physical
entanglement claim.

## Operator-chip gate, Galactus propose-only

Recovery is proposed, never self-executed. The gate returns
PROPOSAL_ONLY_AWAITING_OPERATOR until the operator chip is present and
the operator approves. Holds, each tested: no operator chip, unsigned,
replay, expired, quorum below 7 of 11, unknown proposal rejected. Law
denials follow Brian's order with Law 3 last, so Law 0 denial beats
Law 3. Galactus remains the Eight Laws branch, operator-chip gated;
the operator AI proposes only.

## Honest limits

- This code corrects shift faults in the computational basis. Phase
  faults are modelled and measured for unit modulus but are not
  corrected by this layer; dual-basis phase correction is a named next
  layer, not claimed here.
- Arithmetic is mod 9, a composite ring: syndrome decoding works
  because the syndrome value itself carries the fault magnitude, but
  there is no division by 3 or 6, and no claim is made that needs it.
- Triple faults and large correlated bursts can pass silently at the
  measured rates above. Detection, not correction, is the guarantee
  past one fault.
- Board of record unchanged: ULX3S ECP5, NUCLEO-H753ZI STM32, SE050
  classical identity, Nitrokey operator and anchor keys, ML-DSA-87 in
  software until the chip is built; nothing checked generates ML-DSA-87
  on-device. LPF pins fixed on paper, bitstream local only.
- Paper only, no flash, no quoting, no ordering, no manufacturing.

## Files

- q9_fault_qec.py — runnable deterministic simulation, no placeholders.
- test_q9_fault_qec.py — 6,095 checks, PASS, including negative and
  fault cases and the 9^9 count by combinatorics.
- q9_fault_qec_report.json — full measured report from one run.
- BOARD_BRINGUP_PAPER_CHECKLIST_2026-12-19.md — board paper update.
- Q9_FAULT_QEC_CHEAT_SHEET_2026-12-19.png — cheat sheet, eye-checked.
- MASTER_NOTE_2026-12-19.md — note for the master file, not an edit to it.
