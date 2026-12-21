# ICD — Plane Base Omega OS APIs

| Field | Value |
|---|---|
| Document | ICD-12 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. API surface (paper; signatures illustrative of contract, not a shipped SDK)

| API | Contract |
|---|---|
| `envelope_build(act_dst, payload, ttl)` | Returns unsigned envelope draft; signing requires enrolled USER_SUPPLY/hardware key via key service — OS never holds production private keys |
| `envelope_submit(envelope)` | Full receiver pipeline (ICD-09 §3); returns receipt (accept/reject + reason) |
| `cage_verdict(envelope)` | Eight Laws + policy verdict; fail closed; no side effects |
| `ledger_append(receipt)` / `ledger_verify(range)` | Hash-chained append; verification detects gaps/tampering |
| `q9_advise(query, timeout)` | Advisory only; timeout/malformed = no advice, never unchecked action |
| `galactus_propose(plan)` | Propose-only; execution requires operator approval + quorum if critical |
| `quorum_collect(envelope)` | Collects 7-of-11 enrolled signatures for critical acts |
| `all_stop()` / `zeroize()` | Authenticated; halts actuation, zeroizes session keys, emits receipt |
| `band_policy(band)` | Returns VLAN/subnet/authority for a band (SPEC-02); Act 0 returns UNROUTABLE |
| `identity_enroll(...)` | **Disabled in paper layer** — enrolment ceremony is a future, Brian-ordered step with USER_SUPPLY/hardware keys |

Error contract: every API returns a typed result; errors never fall through to execution. All APIs are simulation/paper contracts until implemented and tested build-specifically.

## 2. Requirements

**REQ-ICDA-001** — OS APIs shall be as tabulated in §1, with fail-closed typed errors and no fall-through to execution.

- Verification: **T — simulation harness**
- Notes: API contract.

**REQ-ICDA-002** — envelope_submit shall implement the ICD-09 §3 pipeline in order and always return a receipt.

- Verification: **T — simulation harness**
- Notes: Single pipeline.

**REQ-ICDA-003** — q9_advise shall be advisory-only with timeout and malformed-output rejection.

- Verification: **T — simulation harness**
- Notes: REQ-Q9-005.

**REQ-ICDA-004** — galactus_propose shall not execute; execution shall require operator approval and, for critical acts, 7-of-11 quorum.

- Verification: **D — simulation**
- Notes: Propose-only.

**REQ-ICDA-005** — band_policy(0) shall return UNROUTABLE for Sol; band_policy(256) shall return LOOPBACK_LOCAL.

- Verification: **T — simulation harness**
- Notes: Routability in API.

**REQ-ICDA-006** — identity_enroll shall remain disabled in the paper layer; no enrolment or production key generation shall occur via these APIs.

- Verification: **I**
- Notes: Keygen/enrolment gate.

**REQ-ICDA-007** — all_stop/zeroize shall require authentication, halt actuation, zeroize session keys and emit a ledger receipt.

- Verification: **D — simulation**
- Notes: Paper design.

**REQ-ICDA-008** — No API shall expose private key material, seeds or shared secrets to callers or logs.

- Verification: **I**
- Notes: Key custody.
