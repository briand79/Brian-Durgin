# Master Note — Q9 Fault Injection and QEC Recovery, 2026-12-19

For the master file record. MASTER_FILE_COMPLETE.md was not edited.

Quantum Nine Prime next paper layer built and tested: fault injection
and QEC recovery across the nine separate nine-state units. A 3 by 3
product code, 4 data and 5 check symbols, row and column sums 0 mod 9,
minimum distance 4, rate 4/9, 6,561 codewords. Coin C9=(2/9)J9-I9.
State space 9^9 = 387,420,489 by combinatorics.

Measured: 472,392 of 472,392 single shift faults corrected; 2,304 of
2,304 double faults detected with zero miscorrections; triple faults
99.33 percent detected, 288 silent-wrong named; stuck-at 531,441 of
531,441 recovered; all 1 to 3 erasure patterns recovered; SUM mod 9
entangling Schmidt rank 9, entropy log2(9) bits; seeded recovery sweep
20,000 trials per point tracking the analytic two-or-more-fault bound.
Tests: 6,095 checks PASS.

Honest status: simulation and paper only. Software, formulas and tests
held and complete; fabrication next. No physical qubit, QKD, QRNG or
chip; quantum nine level not reached physically. Phase-fault correction
is the named next layer. Board: ULX3S ECP5, NUCLEO-H753ZI, SE050,
Nitrokey, ML-DSA-87 in software, LPF pins fixed on paper, bitstream
local only, no flash. Pending Brian: MB1364 bench sign-off, Nitrokey
HSM 2 versus Nitrokey 3 split for the remaining 6 quorum seats, KiCad
schematic so ERC can run for the first time.

Designs and rulings Brian's; code by Muse under Brian's orders, open
source under Brian's name.
