# Master Test Plan — Plane Omega Prime
**Author of designs/laws/architecture/rulings:** Brian Durgin  
**Code:** written by Muse under Brian's orders, open source under Brian's name  
**Date:** 2026-12-19  
**Status — honest:** Paper / simulation only. Nothing in this plan is deployed, fabricated, flashed, certified, or audited. No real nodes, no hardware-born keys, no live network. A PASS below means the named simulation/paper check passed on the named build — never that hardware or a live service passed.

Systems in scope: SOL Lattice (255 acts), Plane, Quantum Nine Prime (Q9), Plane Base Omega (OS), Plane Omega Prime (whole), Galactus (Eight Laws branch, operator-chip gated; operator AI proposes only).

Out of scope for this plan: Event Horizon engine/ship (separate record; no engine in system tests unless Brian orders an engine test), fabrication, ordering parts, flashing, live networking, XRPL Mainnet/funds, EMV certification, SOC 2 attestation.

---

## 1. Test levels

| Level | What it proves | Environment | Example evidence |
|---|---|---|---|
| Unit | One function/module/formula in isolation | Local Python/RTL sim | Test ID, input, expected, actual, log hash |
| Integration | Two+ modules exchange the real envelope | Local multi-process sim | Envelope trace, receipt chain |
| System | Whole Plane Omega Prime in simulation, end to end | Local simulator, no real nodes | Scenario log, ledger hash chain |
| Acceptance | Brian's ruling is met as written | Paper review + sim rerun in front of record | Brian sign-off line (blank until he signs) |

Counts are **build-specific and never merged**. Recorded baselines to re-verify, not assume: lattice 149/149; operator AI 56/56 + red 22/22; chip red 57/57; scenario 29/29; simulator 11,377/0 and RTL formal 32,188 (2026-12-18, reported); negative sweep 21,724 unique cases = 20,234 negative rejected + 1,490 positive, no failures (2026-12-18, simulated). If a rerun gives a different count, the new count is the truth for that build — do not edit it to match the baseline.

## 2. Entry criteria (all must hold before a test run starts)

1. Build identified: commit hash / file manifest + SHA-256 of every file under test recorded in the run sheet.
2. Ruling under test quoted verbatim with date; if no ruling exists, stop — bring Brian a clean ruling question, do not invent expected behaviour.
3. Test data is synthetic. No real keys, no real malware, no personal data. Keys/nodes marked `USER_SUPPLY`.
4. Environment is local simulation only; network egress off or loopback only; UDP 50255 bound to loopback if used at all.
5. Previous run's failures are listed; each is either fixed-and-retested or carried as a known failure in writing.
6. Entry check signed by tester (name, date, build hash). **Fail entry = do not run; record why.**

## 3. Exit criteria (all must hold to call a level done)

1. Every planned test executed or explicitly deferred with Brian's word recorded.
2. Zero open severity-1 defects (Eight Laws violation, fail-open path, key handling, all-stop failure).
3. Negative tests (Section 6) all reject as specified — a single accepted negative case fails exit.
4. Results reproducible: a second clean run from the manifest gives identical pass/fail counts.
5. Evidence filed: run sheet, raw logs, hashes — contents named, not counts alone.
6. Honest-status line written: what was simulated, what was not touched (hardware, keys, deployment, audit).

## 4. Unit tests — procedure

For each unit (formula, act handler, envelope field, Q9 transition, law check):

1. Write the case before running: ID (`UT-<module>-<nnn>`), ruling reference, input, expected output computed independently (by hand or second implementation — never copied from the code under test).
2. Run the single test in isolation; capture stdout/stderr and exit code.
3. Compare actual to expected exactly (integers exact; floats to the tolerance stated in the case, default relative 1e-9).
4. Record PASS/FAIL, actual value, and log path. A FAIL stops that module's suite until triaged.
5. Recompute spot checks: e.g. C₉ = (2/9)J₉ − I₉; seed 32 bytes = 256 bits; Q9 nine separate nine-state units: 9⁹ = 387,420,489 combinations (paper design ordered 2026-12-19; one nine-state gate q₀–q₈ = 9 combinations is the earlier unit — do not conflate).

**Pass:** actual = expected within stated tolerance, exit code 0, no warnings treated as errors ignored. **Fail:** any mismatch, crash, timeout > case limit, or expected value that cannot be traced to a ruling.

Priority unit areas: Acts 0–256 mapping (0 = Sol, never routable; 256 = ZERO = loopback); bands Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration 166–215, Protection 216–245, Science 246–255; Eight Laws precedence (Law 3 self-preservation below Laws 0–2); envelope fields (enrolled identity, ML-DSA-87 signature check, AES-256-GCM, replay counter, TTL/withdrawal, receipt); Q9 Moore-direction transitions (nine directions, not the Eight Laws); Gyroscope Balance I·ω·Ω = M·g·d as vectors, never scalars, where it appears in system code.

## 5. Integration and system tests — procedure

1. Start simulator from manifest; confirm version banner matches build hash. Mismatch = abort.
2. Enrol synthetic identities only; confirm unenrolled identity is rejected before any act executes.
3. Send a valid act in each band; verify: signature verified, decryption succeeds, law check runs before execution, receipt issued, hash-chained ledger entry appended, TTL honoured.
4. Exercise quorum path: critical act with 6-of-11 approvals must not execute; 7-of-11 must execute exactly once.
5. Exercise all-stop: issue all-stop mid-scenario; verify no further act executes, state zeroizes per design, restart requires the recovery runbook (03_OPERATOR_MANUAL_RUNBOOKS.md §6), not a silent resume.
6. VLAN mapping check (paper/sim only; ordered 2026-12-19, delivery unconfirmed): each of the six bands mapped to its own VLAN in config; a frame tagged for one band arriving on another band's VLAN is rejected and logged. **Do not claim live switch deployment from this check.**
7. Scenario suite: run the 29-scenario set (or its current successor) end to end; each scenario lists pre-state, acts, expected post-state, expected ledger length.

**Pass:** every step's expected state observed in logs; ledger chain verifies head-to-tail; no act executes without envelope + law + (where required) quorum. **Fail:** any silent drop without log, any execution out of order, any receipt missing, chain break.

## 6. Negative tests (must all reject — fail-closed)

Run each; expected result is rejection + log entry + no state change (verify state hash before/after identical):

1. Bad ML-DSA-87 signature; missing signature; signature from unenrolled identity.
2. AES-256-GCM tag tampered; ciphertext replayed (same replay counter); expired TTL; withdrawn act re-sent.
3. Act 0 addressed as routable destination; act 257–1000 (Bitcoin-band guard precedent: reject, do not wrap); negative act number; non-integer act.
4. Law-conflicting act at each precedence pair (e.g. Law 3 self-preservation vs Law 0/1/2 — lower law wins, act refused).
5. Quorum shortfall (0–6 of 11), duplicate approver counted twice, approver not enrolled, quorum reached after TTL expiry.
6. All-stop active, then any act attempted; zeroize attempted without authority.
7. Q9: illegal transition, out-of-range state (outside q₀–q₈ per unit), advisory output treated as command (Q9 advisory must fail closed — it advises, never commands).
8. Oversized payload, truncated envelope, unknown envelope version, clock skew beyond stated bound.
9. Cross-band VLAN tag mismatch; .254 gateway / .255 broadcast misuse per current paper default (reversible default pending Brian — flag, do not renumber silently).
10. Operator AI attempting direct execution (must propose only; Galactus path without operator chip must refuse).

**Pass:** 100% rejected, state unchanged, each rejection logged with reason code. **Fail:** any acceptance, any crash instead of clean rejection, any state change. One fail = severity-1, exit blocked.

## 7. Acceptance tests

1. For each ruling, one acceptance case written in Brian's words: "Given … when … then …".
2. Run in simulation; show Brian contents (inputs, outputs, logs), not counts alone.
3. Brian marks accept / reject / change-ruling. Blank = not accepted. Muse never signs acceptance for Brian.
4. Rejected acceptance returns to unit level with a defect record; ruling changes go through change control (04_CONFIGURATION_CHANGE_CONTROL.md).

## 8. Defects, regression, traceability

- Defect record: ID, build hash, test ID, expected vs actual, severity, ruling reference, fix commit, retest result.
- Every fix reruns: the failing test, its module suite, and the full negative set. No fix ships on a single green test.
- Traceability matrix: ruling → design section → code module → test IDs → last result. A ruling with no test is listed as **untested**, plainly.
- Flaky test (pass/fail on identical rerun) = FAIL until root-caused; never rerun-until-green.

## 9. Run sheet template

```
Run ID / date / tester:
Build manifest + SHA-256:
Level: unit | integration | system | acceptance
Entry criteria met? Y/N (list any N):
Tests planned / run / pass / fail / deferred:
Negative set result:
Defects opened / closed:
Honest status (simulated vs not touched):
Evidence paths:
Exit criteria met? Y/N:
```
