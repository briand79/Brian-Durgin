# Advanced coding ranks 4-7 — 2026-12-18
Brian Durgin designs/laws/architecture/rulings; code written under his orders, actual full commands, no simple/placeholder/stub/TODO wrappers.
Paper/simulation/local only. No manufacturing, ordering, flashing, deployment, real keys/nodes.

## Rank 4 RTL formal verification — rank4_rtl/
Eight Laws gate Law 3 last, effects_auth, final_denied latch, quorum anti-capture, Q9 parity core C9=(2/9)J9-I9, CDC/reset synchronizers, integration top.
Verified rerun exit 0: 32,188 simulation cases, 0 failures. Quorum 2,048 vectors exactly 162 passing, 4,096 tamper fail-closed. Eight Laws 16,397 combinations, latch 17 transitions 1 authorised clear. Q9 RTL/Python parity 9,594 exact. CDC/reset 30, top 6. Yosys synthesis 9,977 cells, 0 DLATCH. Yosys SAT formal 35 assertions, bounded depth 6, SUCCESS no counterexample. sby not installed, stated.

## Rank 5 STM32 bare-metal host-simulated — rank5_stm32/
A/B bootloader rollback, secure update with real ML-DSA-87 verify, quorum 7-of-11 + tests gate, zeroize, windowed watchdog, Eight Laws, mocked UART/GPIO/flash/SE050/Nitrokey/storage with real state. Signing/keygen absent, keys USER_SUPPLY hardware-born, missing key fail-closed.
Verified rerun exit 0: 56/56 tests pass, ASan+UBSan, -Wall -Wextra -Werror. Host-simulated only, nothing flashed.

## Rank 6 Repo dedupe audit — rank6_repo/
Read-only, nothing deleted/moved/modified in repo, git status clean before/after audit.
304 files, 4,577,129 bytes, 182 distinct hashes. Exact duplicates 81 groups, 203 files, 122 redundant copies, 546,349 bytes reclaimable only if Brian later orders removal. Sole masters 101 unique files never delete; never-delete set 182 paths. 4 identical nested tree groups; 1 nested dir blocks wholesale removal (8 sole masters inside). Near-duplicates 7 basename groups. Clean-code violations in existing repo counted in report (hash lines 825, dollar lines 484, Python print 63, comments 215, docstrings 49, incomplete markers 21). Scanner self-test pass, own source clean.

## Rank 7 SOC 2 evidence automation — rank7_soc2/
Paper only. NOT SOC 2 compliant, not audited, not certified, no self-declaration.
14 commits scanned, 14/14 mapped to criteria, 369 file changes, 334 distinct files. Criteria 33: 11 paper-draft, 22 gap. Templates 19 (5 blank + 14 quorum/test attestations), signatures 0 = gap. Hash-chained manifest 21 evidence files verified. Self-test 7/7 pass.

## Honest limits
Simulation/local/paper only. Fabrication, physical chip/qubit, hardware-born keys, real nodes, flashing, deployment, Congress authorisation, independent audit/certification next, not done.
