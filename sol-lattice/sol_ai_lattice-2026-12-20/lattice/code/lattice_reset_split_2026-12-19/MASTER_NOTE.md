# Master note — Law 2 reset split — 2026-12-19

For the master file, on Brian's order of 2026-12-19 19:51 CST. Paper/simulation only. Nothing flashed, ordered, fabricated, or deployed. This note lives inside the package; the master file itself was not edited by this package.

## Ruling implemented

Industry-standard rulings of 2026-12-19, item 2 (source: LATTICE_INDUSTRY_STANDARD_RULINGS_2026-12-19/RULINGS.md): resets are split. An operator reset clears transient operational state only. Sticky Law 0/1 faults, the ALL_STOP latch, and zeroize state clear only on a steward-quorum (7-of-11) reset. This extends Brian's 2026-12-13 ruling that Law 0/1 faults are sticky until reset. Designs and rulings are Brian's; code by Muse under his orders.

## Where it lives

act_lifecycle.py in this package is the act lifecycle harness of record (your_files/SOL_LATTICE_PLANE_NEXT_LAYER_2026-12-19/code) extended in place; the original test_act_lifecycle.py is included byte-identical and still passes in full. The extension is additive: three methods on Lattice (register_fault, operator_reset, quorum_reset), a reprovision method on SimulatedSigner, two new state fields (sticky_faults, session, plus the lattice zeroized flag), one fail-closed check in the submit path, and matching invariants.

## Semantics

- Sticky fault latch: register_fault(act, law) models the node Law 0/1 fault latch of the FPGA record. Only Law 0 and Law 1 latch; any other law is rejected. While a fault is latched on an act, that act's envelopes are rejected fail-closed; other acts are unaffected. The envelope law_violations field stays what it always was in this harness — an Eight Laws gate input that blocks that one envelope — and does not by itself latch the node fault; a dedicated test pins that distinction down.
- Transient state (the only thing an operator reset clears): the per-act session activity map and the Zero Barrier trip/calm state. The Zero Barrier is advisory only (u_t = 0), so clearing its trip state grants no control.
- Held across an operator reset: sticky faults, the ALL_STOP latch, zeroize state, the hash-chained ledger, receipts, seen nonces (replay protection), withdrawals, and enrolments. A dedicated test proves a nonce replayed after an operator reset is still rejected.
- Steward quorum reset: approvals are steward ids 1..11; duplicates count once; fewer than 7 distinct valid ids is rejected and clears nothing. On success it clears the sticky fault table, releases the ALL_STOP latch, and re-provisions zeroized signers. In simulation re-provisioning re-derives the simulated signer secret from its label. On real hardware a zeroized hardware-born key cannot be un-zeroized — the quorum reset authorizes re-enrolment and re-provisioning with USER_SUPPLY keys; it does not resurrect key material.

## Tests (this package only, not merged with any other count)

- test_act_lifecycle.py — original harness suite, unchanged: 42/42 PASS against the extended harness.
- test_reset_split.py — new suite: 15/15 PASS. It shows an operator reset failing to clear a sticky Law 0 fault (the act stays blocked), a 6-of-11 reset attempt failing, a duplicate-id 7-name/6-distinct attempt failing, invalid steward ids failing, and a 7-of-11 quorum reset clearing the fault so the act routes again. It also shows the quorum reset releasing ALL_STOP and re-provisioning zeroized signers while the ledger and replay protection survive every reset type.

## Honest limits

Simulation only: the signer is a simulated ML-DSA-87 interface, keys remain USER_SUPPLY and hardware-born on Brian's hardware. No real node, reset circuit, or steward key exists yet; the steward ids here are simulation labels for the 7-of-11 quorum, not enrolled keys. Fabrication, real nodes, and hardware-born keys are the next stage.
