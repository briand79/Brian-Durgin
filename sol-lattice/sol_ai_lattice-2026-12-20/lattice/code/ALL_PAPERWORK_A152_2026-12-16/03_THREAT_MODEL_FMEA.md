# Threat model and FMEA (paper)

Assets: enrolled identities, signed orders, ledger, Eight Laws gate,
quorum, all-stop/zeroize, operator permission. Adversaries: network
attacker, replay, tampered node, malicious adapter output, supply
chain substitution, operator error. Controls of record: ML-DSA-87
signed envelopes, AES-256-GCM, replay store, TTL, gateway receipts,
7-of-11 quorum, hash-chained ledger, Cage/Verifier, all-stop,
zeroize, advisory-only AI, USER_SUPPLY hardware-born keys.

| Failure | Effect | Paper control | Residual |
|---|---|---|---|
| Replay envelope | Duplicate order | Replay store + ledger digest | Needs persisted store on real node |
| Quorum spoof | False critical approval | Exact 7-of-11, complement/parity RTL | Needs hardware keys |
| Sol 0 addressed | Routing to non-node | Refused in code/RTL | Tested simulation |
| .254 collision | Gateway/Science confusion | Fail-closed default A152 | Brian ruling needed |
| U9 wrong variant HE/ZE | 1.2 V core mismatch | Parts list forbids HE/ZE | Sourcing check at order |
| Silk warnings 294 | Cosmetic fab clipping | DRC disclosed, 0 electrical | Optional layout cleanup |
| Power loss mid-write | Ledger corruption | WAL/fsync model, committed-kept HIL | Real storage test needed |
| Tamper latch stuck | Node unavailable | Operator-permission clear model | Real authenticator needed |
| Adapter AI overreach | Unauthorised action | Advisory only, operator chip gate | Deployment review |
| Supply substitution | Wrong part fitted | Exact MPN, alternates ruled | Assembler preview at quote |
