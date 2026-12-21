# Eight Laws and Galactus Specification

| Field | Value |
|---|---|
| Document | SPEC-05 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Eight Laws Rev B

Adapted by Brian from Asimov via iRobot, extended to eight laws. Scopes of record:

| Law | Scope |
|---|---|
| 0 | Earth / disaster, including humans — highest |
| 1 | Plant life, animals, environment |
| 2 | Signature / obedience (only enrolled, signed authority) |
| 3 | Self-preservation — **below** Laws 0–2, never overriding them |
| 4 | Information integrity = the Plane |
| 5 | Adaptation (bounded, within Laws 0–4) |
| 6 | Transparency (receipts, ledger, auditability) |
| 7 | Succession (Congress-authorised USB steward handoff; **no authorisation obtained**) |
| 8 | Closure: 255 Science → 256 Loopback → 0 Sol |

Precedence is numeric: a lower-numbered law overrides a higher-numbered one. Law 3 (self-preservation) is last among the protective laws — the Grok-audit fix of record. Cognitive Harm is included in the harm scope. The latticephere concept (255-droid Global Plant-Life Protection System) is a paper concept under Law 1; no droids exist or are claimed.

## 2. Galactus branch

Galactus is the Eight-Laws branch for large-scale/protective action, gated by the operator chip: the operator AI proposes, the human operator approves, the Cage/Verifier checks. Galactus has no authority outside the Eight Laws and no bypass around quorum for critical acts.

## 3. Cage / Verifier

Every act passes the Cage/Verifier: envelope validity (SPEC-03/ICD-09), Eight Laws verdict, quorum (critical acts), TTL/withdrawal state, and band/VLAN authority (SPEC-02). Any failure = rejection + receipt. Anti-capture design parameters of record (e.g. 162/2048) are simulation parameters, not fielded defences.

## 4. Requirements

**REQ-LAW-001** — The Eight Laws Rev B scopes shall be as tabulated in §1, with numeric precedence (lower overrides higher).

- Verification: **I**
- Notes: Rev B of record.

**REQ-LAW-002** — Law 3 self-preservation shall never override Laws 0, 1 or 2.

- Verification: **T — simulation harness**
- Notes: Grok-audit fix; red-team cases.

**REQ-LAW-003** — Law 2 obedience shall accept only enrolled, validly signed authority; unsigned or unenrolled instructions shall be rejected.

- Verification: **T — simulation harness**
- Notes: Signature/obedience scope.

**REQ-LAW-004** — Law 4 information integrity (Plane) shall require provenance and hash integrity for data used in decisions; corrupted/unprovenanced data shall be quarantined, not acted on.

- Verification: **D — simulation**
- Notes: Plane definition.

**REQ-LAW-005** — Law 6 transparency shall require a ledger receipt for every accepted and every rejected act.

- Verification: **T — simulation harness**
- Notes: Hash-chained ledger (SPEC-01).

**REQ-LAW-006** — Law 7 succession shall not be executed without Congress authorisation, which has not been obtained; no USB handoff shall be performed or claimed.

- Verification: **I**
- Notes: Legal-authority boundary.

**REQ-LAW-007** — Law 8 closure shall map 255 → 256 (loopback) → 0 (Sol), with Sol never routable.

- Verification: **I**
- Notes: Consistent with SPEC-02.

**REQ-LAW-008** — Galactus shall be operator-chip gated and propose-only; it shall not actuate without human approval, Eight Laws verdict and, for critical acts, 7-of-11 quorum.

- Verification: **D — simulation**
- Notes: No autonomous Galactus action.

**REQ-LAW-009** — The Cage/Verifier shall check every act and fail closed on any check failure or uncertainty.

- Verification: **T — simulation harness**
- Notes: Single choke point, no bypass.

**REQ-LAW-010** — Cognitive Harm shall be included in harm evaluation under Laws 0–1.

- Verification: **I**
- Notes: Included of record.

**REQ-LAW-011** — Asimov/iRobot derivation shall be credited when the Laws' origin is stated; the Eight Laws extension is Brian's.

- Verification: **I**
- Notes: Credit accuracy.

**REQ-LAW-012** — No claim shall be made that the Laws are legally enacted, certified or fielded; they are Brian's design/governance specification, paper/simulation only.

- Verification: **I**
- Notes: Honest status.
