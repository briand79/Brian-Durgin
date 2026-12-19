# SOL Lattice / Plane — Act Lifecycle Simulation Harness

Date: 2026-12-19
Status: paper / simulation only. No flash, manufacture, deployment, real nodes, real keys, certification, or legal authority.
Authorship: designs, laws, architecture and rulings are Brian Durgin's; Muse wrote the code under his orders, open source under his name (lattice code MIT).

## Why this is the next layer

Already done 2026-12-19 and not duplicated here: VLAN mapping (`SOL_LATTICE_VLAN_MAPPING_2026-12-19`), networking complete (`SOL_LATTICE_NETWORKING_COMPLETE_2026-12-19`), crypto complete (`SOL_LATTICE_CRYPTO_COMPLETE_2026-12-19`), Plane Base Omega OS/ops audit (`PLANE_BASE_OMEGA_OS_OPS_AUDIT_2026-12-19`), SOC 2 paper pack. What none of those did: run one envelope end to end through every gate in order, for every act, with the gates interacting. That integration is this layer.

## Contents

- `code/act_lifecycle.py` — the harness: bands/VLANs, WireGuard addressing, enrolment, simulated ML-DSA-87 and AES-256-GCM interfaces, Eight Laws gate, Cage/Verifier, 7-of-11 quorum, hash-chained ledger, receipts, TTL/withdrawal, Zero Barrier, all-stop/zeroize, invariants.
- `code/test_act_lifecycle.py` — 42 deterministic tests.
- `code/benchmark.py` + `code/benchmark_results.json` — measured scaling, not asserted.
- `code/make_cheat_sheet.py` — regenerates the cheat sheet.
- `cheat-sheets/CHEAT_SHEET_SOL_LATTICE_ACT_LIFECYCLE_2026-12-19.png` — eye-checked cheat sheet.
- `MASTER_NOTE_2026-12-19.md` — note for the master file; `MASTER_FILE_COMPLETE.md` was not edited (parallel workers).

## Rules of record, as coded

- Acts 0–256. 0 = Sol, never routable, never enrolled. 256 = ZERO, loopback 127.0.0.1 only, never enrolled.
- Bands: Command 1–15 (VLAN 8), Monitoring 16–95 (VLAN 16), Intervention 96–165 (VLAN 96), Restoration 166–215 (VLAN 168), Protection 216–245 (VLAN 216), Science 246–255 (VLAN 246). Sol has no VLAN. Counts 15/80/70/50/30/10 = 255.
- WireGuard 10.99.0.0/16, hub 10.99.0.1, peers 10.99.1.<act>, UDP 51820. 10.255 is retired and appears nowhere in generated addresses (tested for all 255 acts). Envelope transport UDP 50255.
- Seed 32 bytes = 256 bits. Keys are hardware-born and USER_SUPPLY: `HardwareKeyInterface` fails closed with `UserSupplyRequired`. No real key is supplied, generated for use, or implied.
- Envelope order, every time: enrolment → route check (Sol rejected) → TTL → replay → signature verify → decrypt-tag verify → Eight Laws gate → Cage/Verifier (command allowlist, 4096-byte payload cap) → quorum 7-of-11 if critical or ALL_STOP → Zero Barrier advisory gate → hash-chained ledger append → receipt → withdrawal / all-stop / zeroize effects.
- Invariants checked after every accept and every reject: Sol never routed or enrolled, 256 never enrolled, accepted = nonces = receipts = ledger length, last ledger link hashes correctly, every enrolled act in 1–255 with its 10.99.1.<act> address, Zero Barrier calm count in {0,1,2}. Full-chain verification is a separate call, tested including tamper detection.

## Formulas, exact notation

- Band(act) ∈ {Command, Monitoring, Intervention, Restoration, Protection, Science} for 1 ≤ act ≤ 255; Band(0) = Sol; Band(256) = ZERO loopback
- addr(act) = 10.99.1.act for 1 ≤ act ≤ 255; addr(256) = 127.0.0.1; addr(0) = undefined (never routable)
- Accept ⟺ enrolled ∧ dst ≠ 0 ∧ t_issued ≤ t ≤ t_issued + TTL ∧ nonce ∉ seen ∧ nonce ∉ withdrawn ∧ Verify_sig ∧ Verify_tag ∧ law_violations = ∅ ∧ command ∈ Cage ∧ (¬critical ∨ 7 ≤ votes ≤ 11) ∧ ¬(barrier_tripped ∧ command = SECTOR_CONTROL)
- H_0 = 0⁶⁴; H_n = SHA-256(H_{n−1} ‖ index ‖ entry); receipt_id = H_n[0:16]
- Zero Barrier: tripped_{t+1} = (|stressed_t| ≥ 2) ∨ (tripped_t ∧ calm_t < 3); calm resets on |stressed_t| ≥ 2; u_t = 0
- Seed: 32 bytes = 256 bits = 2 × 128-bit floor

## Zero Barrier integration (delegated ruling 2026-12-19)

Sectors: markets, banking, chips, computers, housing, utilities. Every sector alone never trips (tested: each sector alone for 10 ticks). Sectors together trip (tested: all 15 pairs). Three calm ticks clear; renewed stress resets the calm count. u_t = 0, advisory only: while tripped, SECTOR_CONTROL envelopes are rejected and observation (STATUS) still passes — no trading, utility, or sector control. Fedwire appears only as a US prefix → region map (01 Boston region … 12 San Francisco region), region only; no LPX, no trading/control path exists in the code.

## Measured results (deterministic seed, this machine)

- Tests: 42 run, 42 pass, 0.61 s. Includes all 255 acts enrolling and sending, band edges, every law 0–8 blocked, quorum 0/6/12 rejected and 7/11 accepted, replay, bad signature, tampered ciphertext, TTL early/expired/boundary, Sol destination, unenrolled source/destination, withdrawal, ledger tamper, all-stop quorum + zeroize (secrets verified all-zero), and a 2,550-envelope deterministic adversarial sweep mixing Sol-routing, law, quorum-short and bad-signature attacks with valid traffic.
- Scaling (submit path, invariants on): 255 envelopes 2,084/s; 2,550 at 2,109/s; 12,750 at 1,929/s — linear, no cliff. Full ledger verify of 12,750 entries 0.28 s. 100,000 Zero Barrier ticks 0.39 s. Enrolling all 255 acts ≈ 0.02 s.
- Honest note on speed: the per-envelope invariant sweep over all 255 enrolled acts is the main cost. That is a deliberate correctness-first choice for a simulation harness, not a production throughput claim.

## Honest limits

- ML-DSA-87 and AES-256-GCM are interfaces here, simulated with HMAC-SHA256 / SHA-256 keystream stand-ins, labelled SIM in every identity string. This proves gate ordering and failure behaviour, not cryptographic strength. Real ML-DSA-87 signing waits for hardware-born USER_SUPPLY keys; nothing checked generates ML-DSA-87 on-device yet.
- The Eight Laws gate consumes declared law violations; it does not decide real-world harm. Law scopes remain Brian's record (0 Earth/disaster incl. humans; 1 plant life/animals/environment; 2 signature/obedience; 3 self-preservation below 0–2; 4 information integrity = Plane; 5 adaptation; 6 transparency; 7 succession, Congress USB, none obtained; 8 → 255 Science → 256 Loopback → 0 Sol).
- No sockets are opened, no node runs, nothing is flashed or deployed. Quantum Nine Prime is not exercised here; quantum work remains simulation only, fabrication next.
- Zero Barrier sector stress is an input, not a live feed. No market, banking, or utility system is connected or controlled.
