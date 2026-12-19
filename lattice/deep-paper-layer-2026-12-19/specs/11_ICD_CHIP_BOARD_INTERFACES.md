# ICD — Chip / Board Interfaces

| Field | Value |
|---|---|
| Document | ICD-11 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Interfaces (paper)

| ID | Between | Interface (paper) | Notes |
|---|---|---|---|
| HW-IF-1 | OS ↔ gateway MCU (STM32H753) | TBD-by-Brian (bus/pins not invented) | Simulated only; nothing flashed |
| HW-IF-2 | MCU ↔ FPGA (ECP5-85k on ULX3S) | TBD-by-Brian | Local bitstream/simulation only |
| HW-IF-3 | MCU ↔ SE050 | Secure-element channel (classical identity) | No ML-DSA-87 on-device |
| HW-IF-4 | Operator ↔ Nitrokey-design key | Operator/anchor/zero-base roles (A127) | None enrolled/bought |
| HW-IF-5 | OS ↔ Q9 unit(s) | Advisory request/response (ICD-12) | Simulation; no physical unit |
| HW-IF-6 | Gateway ↔ WireGuard overlay | NET-IF-1 (ICD-10) | Paper addressing |

Unspecified electrical/mechanical parameters are **TBD-by-Brian**; this ICD invents no pins, voltages, timings or part numbers beyond the board of record. Builder state NOT_READY_USER_SUPPLY.

## 2. Requirements

**REQ-ICDH-001** — HW-IF-1..6 shall be as tabulated; unspecified parameters shall be marked TBD-by-Brian and shall not be invented.

- Verification: **I**
- Notes: No invented hardware facts.

**REQ-ICDH-002** — SE050 interface (HW-IF-3) shall be specified for classical identity only; ML-DSA-87 shall remain software/USER_SUPPLY.

- Verification: **I**
- Notes: Known gap (SPEC-07).

**REQ-ICDH-003** — Q9 interface (HW-IF-5) shall be advisory request/response with timeout and malformed-output rejection.

- Verification: **T — simulation harness**
- Notes: REQ-Q9-005.

**REQ-ICDH-004** — Operator key interface (HW-IF-4) shall support operator, anchor and zero-base administrator roles; no key shall be enrolled under this ICD.

- Verification: **I**
- Notes: A127; enrolment is a future ceremony.

**REQ-ICDH-005** — No flashing, fabrication, ordering or hardware test shall be performed or claimed under this ICD.

- Verification: **I**
- Notes: Manufacturing gate closed.

**REQ-ICDH-006** — All-stop/zeroize signalling across HW-IF-1/2/4 shall be defined in design (assert → halt + zeroize + receipt) before any hardware build is proposed.

- Verification: **D — simulation**
- Notes: Paper design completeness.
