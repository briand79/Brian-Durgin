OMEGA HW CONTRACTS
Brian Durgin - 2026-12-19

Mock only - MB1364 gate - keys USER_SUPPLY

SE050 mock exchange: APDU validate, 90 00 status
Nitrokey quorum: 7-of-11, attested, no duplicate slots
Fail-closed: MB1364 + quorum, no tamper, no all-stop
Barrier ledger: UDP 50255, Sol 0 refused, 256 refused
Replay / epoch rollback refused, all-stop latch
WireGuard record 10.99.0.0/16, retired conflict rejected

make check-rulings PASS
C tests -Wall -Wextra -Werror ASan/UBSan PASS
Python rulings 4 tests PASS
SHA256SUMS verified

Paper/simulation. Nothing flashed or deployed.
