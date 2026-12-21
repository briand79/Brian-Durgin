# FMEA — Plane Omega Prime Deep Paper Layer

Date: 2026-12-19. Designs, laws, architecture and rulings: Brian Durgin. Paper assembly by Muse under his orders.

Honest status: paper FMEA over design and simulation. Severity S, Occurrence O and Detection D are scored 1 to 10 on paper judgement, not field data. RPN equals S times O times D. Residual scores assume the stated mitigation is implemented and tested in simulation; they are not measured reliability. No fabrication, deployment or certification is claimed.

| FMEA ID | Item | Failure mode | Effect | S | O | D | RPN | Mitigation | Residual S | Residual O | Residual D | Residual RPN | Requirement IDs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FM-SYS-01 | Act router | Act 0 routed as a node | Sol addressed as routable act; addressing invariant broken | 9 | 3 | 3 | 81 | Route guard rejects Act 0; negative tests | 9 | 1 | 2 | 18 | REQ-SYS-001 |
| FM-SYS-02 | Band table | Band boundary off by one | Act processed under wrong band policy | 8 | 3 | 4 | 96 | Single band table; boundary sweep test | 8 | 1 | 2 | 16 | REQ-SYS-002 |
| FM-SYS-03 | Envelope parser | Replayed envelope accepted | Duplicate act execution | 9 | 4 | 4 | 144 | Replay counter, TTL and receipt check | 9 | 1 | 2 | 18 | REQ-SYS-003 |
| FM-SYS-04 | Quorum verifier | Same signer counted twice | Critical act below true quorum | 10 | 3 | 4 | 120 | Distinct enrolled signer counting | 10 | 1 | 2 | 20 | REQ-SYS-004 |
| FM-SYS-05 | Ledger | Receipt deleted without detection | Audit trail gap; repudiation possible | 8 | 3 | 5 | 120 | Hash chain verification on read | 8 | 1 | 2 | 16 | REQ-SYS-005 |
| FM-SYS-06 | All-stop | Queued acts run after all-stop | Actuation after stop order | 10 | 2 | 4 | 80 | All-stop path independent of act queue | 10 | 1 | 2 | 20 | REQ-SYS-006 |
| FM-NET-01 | Band VLANs | Inter-VLAN leak between bands | Low band reaches high band | 9 | 3 | 4 | 108 | Default-deny policy matrix; probe test | 9 | 1 | 2 | 18 | REQ-NET-001 |
| FM-NET-02 | WireGuard allocation | Overlapping peer allocations | Traffic captured by wrong peer | 8 | 3 | 3 | 72 | Pinned allocation table; validator overlap check | 8 | 1 | 1 | 8 | REQ-NET-002 |
| FM-NET-03 | Gateway firewall | Non-50255 act port accepted | Act path bypasses envelope controls | 8 | 3 | 4 | 96 | Single act port; default deny | 8 | 1 | 2 | 16 | REQ-NET-003 |
| FM-NET-04 | Address plan | Node enrolls as .254 gateway | Gateway impersonation | 9 | 2 | 4 | 72 | Reserved address refusal | 9 | 1 | 2 | 18 | REQ-NET-004 |
| FM-NET-05 | Inter-band routing | Direct band-to-band route appears | Gateway policy bypassed | 9 | 2 | 5 | 90 | Gateway-only routes; route audit | 9 | 1 | 2 | 18 | REQ-NET-005 |
| FM-NET-06 | Ingress filter | Flood starves legitimate acts | Denial of service on act path | 7 | 5 | 4 | 140 | Rate limits and TTL drop at ingress | 7 | 2 | 2 | 28 | REQ-NET-006 |
| FM-CRY-01 | Signature verifier | Invalid ML-DSA-87 signature accepted | Forged act execution | 10 | 2 | 4 | 80 | Fail-closed verification; mutation tests | 10 | 1 | 2 | 20 | REQ-CRY-001 |
| FM-CRY-02 | AES-256-GCM layer | Nonce reused under one key | Confidentiality and integrity loss | 9 | 3 | 5 | 135 | Counter nonce discipline; reuse refusal | 9 | 1 | 2 | 18 | REQ-CRY-002 |
| FM-CRY-03 | Key ceremony | Seed generated in software and copied | Private key compromise from birth | 10 | 2 | 5 | 100 | Hardware-born only; USER_SUPPLY until hardware | 10 | 1 | 3 | 30 | REQ-CRY-003 |
| FM-CRY-04 | Key slots | Private key exported | Identity theft and forged acts | 10 | 2 | 4 | 80 | Non-exportable slots; zeroize triggers | 10 | 1 | 2 | 20 | REQ-CRY-004 |
| FM-CRY-05 | Revocation | Revoked key still accepted at a gateway | Removed operator retains access | 9 | 3 | 4 | 108 | Revocation propagation with receipts | 9 | 1 | 2 | 18 | REQ-CRY-005 |
| FM-CRY-06 | Algorithm policy | Downgrade to weaker algorithm | Cryptographic strength loss | 8 | 2 | 4 | 64 | Pinned algorithms; signed change only | 8 | 1 | 2 | 16 | REQ-CRY-006 |
| FM-Q9-01 | Q9 model | Nine-state unit claimed as physical qubit | False hardware claim | 7 | 3 | 3 | 63 | Simulation status stated on every Q9 record | 7 | 1 | 1 | 7 | REQ-Q9-001 |
| FM-Q9-02 | Q9 composition | Combination count misstated | Wrong capability claim 9^9 | 6 | 3 | 3 | 54 | Recomputed count 387420489 in validator tests | 6 | 1 | 1 | 6 | REQ-Q9-002 |
| FM-Q9-03 | Q9 advisory | Advisory output actuates directly | Uncommanded actuation | 10 | 2 | 4 | 80 | No actuation path; fails closed | 10 | 1 | 2 | 20 | REQ-Q9-003 |
| FM-Q9-04 | Moore mapping | Direction index out of bounds wraps | Wrong advisory direction | 6 | 3 | 4 | 72 | Bounds check 0 to 8 | 6 | 1 | 2 | 12 | REQ-Q9-004 |
| FM-Q9-05 | Q9 input | Out-of-domain state accepted | Invalid simulation result | 5 | 4 | 3 | 60 | Domain validator before run | 5 | 1 | 2 | 10 | REQ-Q9-005 |
| FM-Q9-06 | Q9 run log | Unseeded run cannot be reproduced | Unauditable advice | 6 | 4 | 4 | 96 | Seeded logged runs with hashes | 6 | 1 | 2 | 12 | REQ-Q9-006 |
| FM-LAW-01 | Law resolver | Obedience outranks Law 0 | Harmful order executed in disaster | 10 | 2 | 4 | 80 | Precedence resolver Law 0 first; conflict tests | 10 | 1 | 2 | 20 | REQ-LAW-001 |
| FM-LAW-02 | Law resolver | Law 1 blocks Law 0 rescue | Life protection delayed | 9 | 2 | 4 | 72 | Law 0 above Law 1 ordering test | 9 | 1 | 2 | 18 | REQ-LAW-002 |
| FM-LAW-03 | Obedience gate | Unenrolled order obeyed | Unauthorised actuation | 10 | 3 | 4 | 120 | Signature-gated obedience | 10 | 1 | 2 | 20 | REQ-LAW-003 |
| FM-LAW-04 | Self-preservation | System refuses zeroize | Unstoppable system state | 10 | 2 | 5 | 100 | Law 3 last; independent all-stop | 10 | 1 | 2 | 20 | REQ-LAW-004, REQ-SYS-006 |
| FM-LAW-05 | Plane integrity | Tampered data accepted as truth | Decisions on false state | 9 | 3 | 4 | 108 | Integrity refusal with receipt | 9 | 1 | 2 | 18 | REQ-LAW-005 |
| FM-LAW-06 | Adaptation gate | Self-modification beyond policy | Rules drift without authorisation | 9 | 2 | 5 | 90 | Signed policy envelope required | 9 | 1 | 2 | 18 | REQ-LAW-006 |
| FM-OS-01 | Service isolation | Adapter service reaches act service | Privilege escalation to actuation | 9 | 3 | 4 | 108 | Least-privilege matrix; isolation tests | 9 | 1 | 2 | 18 | REQ-OS-001 |
| FM-OS-02 | Update verifier | Unsigned update installed | Malicious OS code | 10 | 2 | 4 | 80 | Signed pinned updates; rollback protection | 10 | 1 | 2 | 20 | REQ-OS-002 |
| FM-OS-03 | Measured boot | Act services start on failed measurement | Untrusted boot state actuates | 9 | 2 | 5 | 90 | Boot report gate holds actuation | 9 | 1 | 2 | 18 | REQ-OS-003 |
| FM-OS-04 | Audit log | Log truncation undetected | Hidden operator actions | 8 | 3 | 5 | 120 | Hash-chained log anchored to ledger | 8 | 1 | 2 | 16 | REQ-OS-004 |
| FM-OS-05 | Adapter sandbox | Adapter actuates directly | Uncommanded actuation | 10 | 2 | 4 | 80 | Propose-only sandbox; no actuation path | 10 | 1 | 2 | 20 | REQ-OS-005 |
| FM-OS-06 | Backup | Sole-copy master deleted | Irrecoverable design record loss | 9 | 3 | 4 | 108 | Itemised deletion; integrity-checked backups | 9 | 1 | 2 | 18 | REQ-OS-006 |
| FM-BRD-01 | ECP5 bitstream | Bitstream without provenance used | Unknown logic in gateway | 8 | 3 | 4 | 96 | Provenance record with hashes | 8 | 1 | 2 | 16 | REQ-BRD-001 |
| FM-BRD-02 | STM32 firmware | Unsigned firmware flashed later | Malicious gateway firmware | 9 | 2 | 4 | 72 | Signed image gate before flashing | 9 | 1 | 2 | 18 | REQ-BRD-002 |
| FM-BRD-03 | SE050 identity | On-device ML-DSA-87 falsely claimed | False security claim | 7 | 3 | 3 | 63 | Identity split documented; software ML-DSA stated | 7 | 1 | 1 | 7 | REQ-BRD-003 |
| FM-BRD-04 | Nitrokey enrollment | Unenrolled key accepted | Unauthorised operator access | 9 | 2 | 4 | 72 | Ceremony enrollment; unenrolled refusal | 9 | 1 | 2 | 18 | REQ-BRD-004 |
| FM-BRD-05 | Watchdog | Power fault causes uncontrolled output | Unsafe gateway state | 9 | 2 | 4 | 72 | Fail-safe hold on watchdog or brown-out | 9 | 1 | 2 | 18 | REQ-BRD-005 |
| FM-BRD-06 | Manufacturing gate | Parts ordered or fabrication claimed early | Cost and false readiness claim | 6 | 3 | 3 | 54 | Gate closed statement; document scan | 6 | 1 | 1 | 6 | REQ-BRD-006 |
| FM-ENG-01 | 002G ledger | Negative source claimed closed | False physics readiness claim | 8 | 3 | 3 | 72 | HOLD_SOURCE_OPEN stated; ledger recomputed | 8 | 1 | 1 | 8 | REQ-ENG-001 |
| FM-ENG-02 | Crystal ledger | Casimir extraction term added | Energy balance falsified | 8 | 2 | 4 | 64 | Extraction term zero; ledger audit | 8 | 1 | 2 | 16 | REQ-ENG-002 |
| FM-ENG-03 | Bearing design | Race or housing added in redesign drift | Design no longer matches master | 7 | 4 | 3 | 84 | 002G master anchor; frame-check on pictures | 7 | 2 | 2 | 28 | REQ-ENG-003 |
| FM-ENG-04 | Bench interlocks | Motion command without interlock | Unsafe bench state if ever built | 9 | 2 | 4 | 72 | Interlock trip holds motion | 9 | 1 | 2 | 18 | REQ-ENG-004 |
| FM-ENG-05 | Material record | Hoop-stress gap omitted | Overstated readiness | 7 | 3 | 3 | 63 | Gap 28.4 orders stated openly | 7 | 1 | 1 | 7 | REQ-ENG-005 |
| FM-ENG-06 | Startup re-solve | Startup returns go with source open | False go decision | 9 | 2 | 4 | 72 | Re-solve returns hold while source open | 9 | 1 | 2 | 18 | REQ-ENG-006 |

## Reading rule

Highest RPN items are mitigated first. Residual RPN must never exceed initial RPN; the validator recomputes every RPN and residual RPN from S, O and D and fails on any mismatch.
