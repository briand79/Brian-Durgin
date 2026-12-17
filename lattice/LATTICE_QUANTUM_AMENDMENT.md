# LATTICE QUANTUM AMENDMENT

Brian Joseph Durgin · Open source — MIT licence · © Brian Durgin 2026

## The ruling

On 2026-12-07 Brian ordered two quantum elements added to the 255 lattice: quantum key distribution on the gateway links, and quantum random number generation at the root of trust. Both are recorded here as design additions to LATTICE-AI-255 and LATTICE-255 Rev A, and to the PQC Gateway Rev 3.0 root of trust.

## 1. Quantum Key Distribution (QKD) — gateway links

- Gateway-to-gateway and backbone links gain quantum channels for key exchange.
- Eavesdropping on a quantum channel disturbs it, so interception of the link is detectable rather than silent.
- QKD supplies link keys only. It does not replace ML-DSA-87: identity, enrolment, and signing stay ML-DSA per FIPS 204, exactly as in the design of record.

## 2. Quantum Random Number Generation (QRNG) — the root of trust

- The 32-byte seed from which ML-DSA keypairs are derived is to be sourced from a quantum random number generator: true quantum randomness, not an algorithm.
- The QRNG replaces, or where a build keeps both sources, augments, the algorithmic randomness at seed generation — the single point where every key in the lattice begins.
- On the gateway board, the seed custodied by the SE050 secure element is the seed this amendment covers.

## What quantum does not do here

- The lattice is not a quantum computer, and no quantum computing is added.
- The law engine, the hash-chained ledger, and the IP-LATTICE routing remain classical and unchanged.
- No existing figure, law, address range, or test result is altered by this amendment.

## Status

- DESIGN ADDITION by Brian's order, 2026-12-07. Not implemented in the code (~/workspace/lattice_ai/) and not tested.
- The existing test record — Cage Tests 16/16, Freight Cage 10/10, Verifier 8/8, Network 8/8, Council 5/5, Campaign 8/8, Red Team Campaign 19/19 — predates this amendment and does not cover it.
- The gateway board remains a design package only: not fabricated; the T-series bench tests T-01 to T-12 are written and none has been run.
