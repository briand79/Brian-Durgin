# Omega Q9 Phase Advisory — Lattice / Omega Tie-In for the Plane Omega Prime Harness

Date: 2026-12-19. Paper and simulation only. Not for any film. No deployment, no fabrication done.

Authorship: the designs, Eight Laws, architecture and rulings are Brian Durgin's. Muse wrote the code implementation under his orders, open source under his name.

## What this package is, and what already existed

The existing harness package (PLANE_OMEGA_PRIME_AI_SYSTEM_2026-12-19) already carries a Quantum Nine Prime advisory: a deterministic advisory score over nine nine-state units, marked advisory only with no authority, recorded on the receipt. Its counts belong to that build alone: harness 47/47, scenarios 18/18, seeded 2,000 trials with 1,051 executed / 949 denied / 0 invariant violations. None of those counts are merged into this build.

What that harness does not have — the genuine gap this package builds — is a Q9 **phase-fault status** on the advisory path. The prior Q9 layer corrects shift faults; phase faults were not corrected there. A new phase-fault layer is being built in parallel (Q9_PHASE_FAULT_CORRECTION_2026-12-19). This package does not read its files; it is designed against its interface only: one advisory status value per act proposal, one of PHASE_CLEAN, PHASE_CORRECTED, PHASE_DETECTED_UNCORRECTABLE, PHASE_UNKNOWN. A report with a missing or invalid status value is treated as PHASE_UNKNOWN.

## The rule

Every act proposal passing the existing envelope path also carries a Q9 advisory phase status:

- **Q9 advisory only.** The phase status never authorises an act by itself.
- **PHASE_CLEAN or PHASE_CORRECTED** — passing advisory: the normal gates decide.
- **PHASE_DETECTED_UNCORRECTABLE or PHASE_UNKNOWN** — the act fails closed: denied, a ledger entry carrying the reason, and no execution.
- **All-stop overrides everything**, every phase status included.

## The full path each act still passes

1. Enrolled identity. ML-DSA-87 signed order and AES-256-GCM envelope are simulated interfaces, labelled as such in the code; real keys are USER_SUPPLY, and a missing or short key fails closed at enrolment, and an unenrolled sender fails closed at execution.
2. Eight Laws gate in Brian's order **0, 1, 2, 4, 5, 6, 7, 8, 3** — Law 3 (self-preservation) is evaluated last, below Laws 0–2. The order is tested, including reason ordering when Laws 0, 4 and 3 all fire.
3. Cage / Verifier — envelope-to-proposal match on action name, critical flag, routable sender act, and phase status (a phase mismatch between proposal and envelope is denied).
4. Quorum — critical acts need 7 of 11 distinct votes.
5. Zero Barrier advisory — advisory only, recorded state, never authority.
6. Q9 phase advisory gate — blocking statuses deny with the reason "Q9 phase advisory [status] fail closed".
7. Hash-chained ledger and receipt — every execution and every denial is ledgered; tampering breaks verification. Receipts record the phase status, q9_advisory_only true, q9_authority false, and the Zero Barrier state.
8. All-stop / zeroize — each needs 7 of 11. Zeroize clears all key material and blocks restart until re-enrolment restores at least seven enrolled acts.

Acts 0 (Sol) and 256 (ZERO loopback) are never routable. WireGuard 10.99.0.0/16; 10.255 retired. UDP 50255 simulated. Q9 state space 9^9 = 387,420,489.

## Measured results — this build only

- Tests (test_omega_q9_phase_advisory.py, runnable check script): **39/39 PASS**.
- Named scenarios: **20/20 PASS** — each of the four phase statuses crossed with critical and non-critical acts (passing statuses execute when the other gates pass; blocking statuses denied fail-closed with a ledgered reason); flip-only-phase proof; clean-phase-alone proofs against a failing Eight Laws gate and a failing quorum; corrected-phase-alone against a failing quorum; all-stop overriding PHASE_CLEAN and PHASE_CORRECTED; invalid status treated as PHASE_UNKNOWN; interface report-status mapping; unenrolled USER_SUPPLY sender failing closed; zeroize blocking a clean-phase act; Law order 0, 1, 2, 4, 5, 6, 7, 8, 3; invariants all pass.
- Seeded trials: **2,000 trials, seed 20261219 — 576 executed, 1,424 denied, 0 invariant violations**, ledger valid across 2,008 entries.
  - Executed by phase: PHASE_CLEAN 358, PHASE_CORRECTED 218. No PHASE_DETECTED_UNCORRECTABLE or PHASE_UNKNOWN act ever executed.
  - Denied by phase: PHASE_CLEAN 331, PHASE_CORRECTED 211, PHASE_DETECTED_UNCORRECTABLE 454, PHASE_UNKNOWN 428. Every blocking-status trial was denied.
  - Denials by reason (reasons overlap per trial, so they sum above 1,424): Q9 phase advisory PHASE_DETECTED_UNCORRECTABLE fail closed 454; Q9 phase advisory PHASE_UNKNOWN fail closed 428; quorum below 7 of 11 388; Law 1 life harm 174; Law 0 earth harm 165; Law 4 information integrity 106; Law 1 cognitive harm 99; Law 2 unsigned order 98; Law 6 transparency 99; signature tag mismatch 96.

## The two proofs the task required

- **Flip proof:** an otherwise-passing critical act with PHASE_CLEAN executes; the identical act with only the phase status flipped to PHASE_DETECTED_UNCORRECTABLE is denied, with no execution. The same flip to PHASE_UNKNOWN denies a non-critical act.
- **Advisory-only proof:** a PHASE_CLEAN (or PHASE_CORRECTED) status alone never executes — an act failing the Eight Laws gate, and a critical act failing the 7-of-11 quorum, are both denied even with a passing phase status.

## Contents

- omega_q9_phase_advisory.py — the harness layer (Proposal, Eight Laws gate in order 0, 1, 2, 4, 5, 6, 7, 8, 3, Envelope, CageVerifier, Q9PhaseAdvisory, ZeroBarrierAdvisory, Ledger, OmegaQ9PhaseHarness, run_scenarios, run_seeded_trials).
- test_omega_q9_phase_advisory.py — 39 tests, runnable check script.
- make_cheat_sheet.py — builds the cheat sheet PNG from live runs of the tests, scenarios and seeded trials.
- CHEAT_SHEET_OMEGA_Q9_PHASE_ADVISORY_2026-12-19.png — cheat sheet, eye-checked.
- OMEGA_Q9_PHASE_ADVISORY_2026-12-19.md — this report.
- MASTER_NOTE_OMEGA_Q9_PHASE_ADVISORY_2026-12-19.md — note file only, for filing alongside the master record. MASTER_FILE_COMPLETE.md was not edited.

## Honest status

Paper and simulation only. Quantum Nine Prime is simulation only: no physical qubit, no QKD, no QRNG. The ML-DSA-87 / AES-256-GCM envelope is simulated with labelled tags; real keys are born only on Brian's hardware and stay USER_SUPPLY until then. Nothing here was deployed, fabricated, flashed, filmed or posted. Fabrication is next, not done.
