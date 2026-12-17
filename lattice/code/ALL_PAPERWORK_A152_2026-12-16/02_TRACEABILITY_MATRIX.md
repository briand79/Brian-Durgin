# Traceability matrix - requirement to evidence

| Requirement | Evidence | Status |
|---|---|---|
| Acts 1-255 addressable, one band each | A152 test_all_acts_one_band; A149 tb 538 | PASS simulation |
| Sol 0 never routable, 256 loopback only | A152 refusals; A150 HIL 7/7 | PASS simulation |
| Eight Laws gate Law 0-8 | A152 exhaustive 512/1 allow | PASS exhaustive |
| Exact 7-of-11 quorum | A152 exhaustive 2048/562 allow; A149 tb 2086 | PASS exhaustive |
| ML-DSA-87 sizes 2592/4896/4627, seed 32 B | A150 provider self-test; A152 size check | PASS, enrolled signing refused |
| AES-256-GCM, replay, freshness | A149 B tests 25 rerun PASS | PASS simulation |
| Ledger hash chain, crash recovery | A152 ledger/replay; A149 B/C | PASS simulation |
| Zero barrier observation, no utility control | A152 no-control; A149 config guard | PASS simulation |
| Storage NVMe/eMMC, not quantum drives | A149 C tests 23 rerun PASS; A152 guard | PASS dry-run |
| STM32 BSP/bootloader skeleton | A149 C host 38 checks (record) | Skeleton, not flashed |
| OS/AI adapters advisory only | A149 D tests 40 rerun PASS | PASS simulation |
| ECP5 timing 25 MHz, bitstream file | A150 Fmax 97.40 MHz, SHA recorded | Built file, not flashed |
| Adapter routed, 0 unconnected, gerbers | A151 readiness 5/5 hashes | Paper-ready, not ordered |
| Parts 41 lines, 170 fitted, 5 DNP | A152 machine audit of parts CSV | PASS, U9 flagged |
| No quote/order/flash/deploy/post/keygen | A152 config guard tests | Refused in code |
