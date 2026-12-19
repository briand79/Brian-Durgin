# Risk Register — Plane Omega Prime Deep Paper Layer

Date: 2026-12-19. Designs, laws, architecture and rulings: Brian Durgin. Paper assembly by Muse under his orders.

Honest status: paper risk register. Likelihood and impact are scored 1 to 5 on paper judgement. Score equals likelihood times impact. Every risk stays open while the system is paper and simulation; closing a risk needs built, tested evidence Brian can see. Fabrication, hardware-born keys, real nodes, deployment, certification and independent audit are next steps, not held.

| Risk ID | Risk | Cause | Likelihood | Impact | Score | Mitigation | Residual likelihood | Residual impact | Residual score | Requirement IDs | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RISK-01 | Paper status read as deployed readiness | Strong claims travel without honest status | 4 | 5 | 20 | Honest status on every document; simulation and paper labels | 2 | 5 | 10 | REQ-SYS-005, REQ-BRD-006 | Brian | Open — paper / simulation |
| RISK-02 | Hardware-born keys delayed; software keys tempt shortcut | No fabrication yet; keys USER_SUPPLY | 3 | 5 | 15 | Hardware-born rule; no key material in documents | 2 | 5 | 10 | REQ-CRY-003, REQ-CRY-004 | Brian | Open — paper / simulation |
| RISK-03 | VLAN design not yet proven on live switch | Paper network design only | 4 | 4 | 16 | Simulation probe matrix; live deployment is a later gate | 3 | 4 | 12 | REQ-NET-001, REQ-NET-005 | Brian | Open — paper / simulation |
| RISK-04 | WireGuard allocation collision with future bands | Address plan grows beyond six bands | 2 | 4 | 8 | Reserved /24 and validator overlap check | 1 | 4 | 4 | REQ-NET-002 | Muse paper | Open — paper / simulation |
| RISK-05 | ML-DSA-87 implementation error | Post-quantum signature complexity | 3 | 5 | 15 | Fail-closed verifier; mutation tests; independent audit later | 2 | 5 | 10 | REQ-CRY-001, REQ-CRY-006 | Brian | Open — paper / simulation |
| RISK-06 | Q9 simulation mistaken for quantum hardware | Nine-state language read as nine qubits | 4 | 3 | 12 | Simulation-only labels; 9^9 count stated with paper status | 2 | 3 | 6 | REQ-Q9-001, REQ-Q9-002 | Brian | Open — paper / simulation |
| RISK-07 | Law precedence conflict in novel disaster case | Eight Laws meet unlisted scenario | 3 | 5 | 15 | Conflict test suite; Law 0 first; operator receipt | 2 | 5 | 10 | REQ-LAW-001, REQ-LAW-007 | Brian | Open — paper / simulation |
| RISK-08 | Succession authorisation never obtained | Law 7 needs lawful external authorisation | 4 | 3 | 12 | Authorisation-not-held stated; handoff refused meanwhile | 4 | 2 | 8 | REQ-LAW-008 | Brian | Open — paper / simulation |
| RISK-09 | Adapter supply chain compromise | 72 AI adapters USER_SUPPLY | 3 | 4 | 12 | Sandbox propose-only; scoped reads; signed proposals | 2 | 4 | 8 | REQ-OS-005, REQ-OS-001 | Brian | Open — paper / simulation |
| RISK-10 | Sole-copy design record lost | Local deletions and single copies in history | 3 | 5 | 15 | Integrity-checked backups; itemised deletion rule | 2 | 5 | 10 | REQ-OS-006 | Brian | Open — paper / simulation |
| RISK-11 | Board parts unavailable or substituted | No ordering; manufacturing gate closed | 4 | 3 | 12 | Paperwork only; substitution needs design review | 4 | 2 | 8 | REQ-BRD-006, REQ-BRD-001 | Brian | Open — paper / simulation |
| RISK-12 | SE050 and ML-DSA-87 split misunderstood | Classical identity versus software signature | 3 | 3 | 9 | Identity split documented on board record | 2 | 3 | 6 | REQ-BRD-003 | Muse paper | Open — paper / simulation |
| RISK-13 | Negative-energy source never closes | Casimir balance gap 39.6 orders at 100 nm | 5 | 5 | 25 | HOLD_SOURCE_OPEN; honest odds; no flight claim | 5 | 4 | 20 | REQ-ENG-001, REQ-ENG-006 | Brian | Open — paper / simulation |
| RISK-14 | Material hoop-stress gap blocks rings | 28.4 orders gap on paper | 5 | 4 | 20 | Gap stated; hollow composite study continues on paper | 5 | 3 | 15 | REQ-ENG-005 | Brian | Open — paper / simulation |
| RISK-15 | Design drift in pictures and redraws | Generated images alter gyro, crystals, bearings | 4 | 3 | 12 | 002G master anchor; frame-check; reject drift | 2 | 3 | 6 | REQ-ENG-003 | Muse paper | Open — paper / simulation |
| RISK-16 | Ledger growth stalls act path | Receipt for every critical act and refusal | 3 | 3 | 9 | Bounded refusal receipts; rate limits | 2 | 3 | 6 | REQ-SYS-005, REQ-NET-006 | Muse paper | Open — paper / simulation |
| RISK-17 | Key revocation misses an offline gateway | Gateway offline during rotation | 3 | 4 | 12 | Revocation checked on reconnect before acts | 2 | 4 | 8 | REQ-CRY-005 | Brian | Open — paper / simulation |
| RISK-18 | Q9 advice over-trusted by operator | Advisory output looks authoritative | 3 | 4 | 12 | Advisory label; Laws and operator decide; seeded log | 2 | 4 | 8 | REQ-Q9-003, REQ-Q9-006 | Brian | Open — paper / simulation |
| RISK-19 | Adaptation drifts beyond signed policy | Law 5 adaptation pressure | 2 | 5 | 10 | Signed policy envelope; out-of-policy refusal | 1 | 5 | 5 | REQ-LAW-006 | Brian | Open — paper / simulation |
| RISK-20 | Transparency receipts leak sensitive metadata | Law 6 audit export | 3 | 3 | 9 | Receipts carry hashes and metadata only, no payloads | 2 | 3 | 6 | REQ-LAW-007, REQ-LAW-005 | Muse paper | Open — paper / simulation |
