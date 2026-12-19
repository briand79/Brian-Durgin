# Plane Base Omega OS Specification

| Field | Value |
|---|---|
| Document | SPEC-06 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Scope

Plane Base Omega is the operating system layer of Plane Omega Prime (formerly C-Base/Seabase): it hosts the envelope builder/verifier, Cage/Verifier, ledger, band/VLAN policy enforcement, Q9 advisory client, Galactus propose-only interface, and operator console. Brian's running Plane Base Omega built with Gemini on his own host is his system; Muse has no access to it and this specification is the design record, not a claim about that host's live state. The 46-OS registry and 72 AI adapters of record are paper registries; adapters are USER_SUPPLY and no third-party AI is enrolled by this document. Master-computer re-solve of the engine negative-balance formula at startup (Linux, C Omega; Q9 advisory only) is an engine-programme paper requirement carried here for interface completeness (SPEC-08).

## 2. Requirements

**REQ-OS-001** — Plane Base Omega OS shall provide envelope build/verify, Cage/Verifier, ledger, policy and operator-console services as specified in ICD-12.

- Verification: **D — simulation**
- Notes: API surface in ICD-12.

**REQ-OS-002** — The OS shall enforce deny-by-default band/VLAN policy (SPEC-02) and shall drop Act 0-addressed traffic.

- Verification: **T — simulation harness**
- Notes: Network policy enforcement point.

**REQ-OS-003** — The OS shall fail closed: on verifier, ledger or policy-service failure it shall reject acts rather than execute unchecked.

- Verification: **T — simulation harness**
- Notes: Fail-closed rule.

**REQ-OS-004** — Q9 integration in the OS shall be advisory-only with timeout and malformed-output rejection (REQ-Q9-005).

- Verification: **T — simulation harness**
- Notes: No direct actuation path.

**REQ-OS-005** — Galactus functions in the OS shall be propose-only and operator-chip gated (REQ-LAW-008).

- Verification: **D — simulation**
- Notes: Human approval required.

**REQ-OS-006** — AI adapters (72-adapter registry of record) shall be USER_SUPPLY, sandboxed, and shall have no act authority except through the envelope/Cage path.

- Verification: **I**
- Notes: Registry is paper; nothing enrolled.

**REQ-OS-007** — The 46-OS registry shall be maintained as a paper registry; listing shall not imply installation, licensing or deployment.

- Verification: **I**
- Notes: Paper registry boundary.

**REQ-OS-008** — All-stop/zeroize shall be implemented in OS design: session keys zeroized, actuation halted, receipt emitted.

- Verification: **D — simulation**
- Notes: Paper design.

**REQ-OS-009** — OS logs shall be append-only and hash-chained consistent with the act ledger; log deletion shall be detectable.

- Verification: **T — simulation harness**
- Notes: Law 6 transparency.

**REQ-OS-010** — No OS component shall generate production private keys; key operations shall use USER_SUPPLY / future hardware-born keys via ICD-11.

- Verification: **I**
- Notes: Key custody (SPEC-03).

**REQ-OS-011** — The OS shall not connect to SCADA, live plant or third-party control systems under this specification.

- Verification: **I**
- Notes: No SCADA boundary.

**REQ-OS-012** — Cheat-sheet/post material about the OS shall be labelled Plane Base Omega OS (separate from lattice-alone material) and shall carry honest paper/simulation status.

- Verification: **I**
- Notes: Naming/status accuracy.
