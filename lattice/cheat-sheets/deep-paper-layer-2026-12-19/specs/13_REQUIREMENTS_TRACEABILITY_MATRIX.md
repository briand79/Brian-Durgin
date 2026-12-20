# Requirements Traceability Matrix

| Field | Value |
|---|---|
| Document | SPEC-13 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Summary

Total requirements in this paper layer: **134**. Every requirement uses "shall"/"shall not" and states a verification method (I = Inspection, A = Analysis, D = Demonstration in simulation, T = Test in simulation/local harness). No requirement is verified on live hardware, a live network or in the field, because none is deployed; D/T here mean simulation/local harness only.

## 2. Matrix

| Requirement | Source document | Verification |
|---|---|---|
| REQ-IDX-001 | `00_INDEX_AND_STATUS.md` | I |
| REQ-IDX-002 | `00_INDEX_AND_STATUS.md` | I |
| REQ-IDX-003 | `00_INDEX_AND_STATUS.md` | I |
| REQ-IDX-004 | `00_INDEX_AND_STATUS.md` | I |
| REQ-SYS-001 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-002 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-003 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-004 | `01_SYSTEM_SPECIFICATION.md` | D — simulation |
| REQ-SYS-005 | `01_SYSTEM_SPECIFICATION.md` | D — simulation |
| REQ-SYS-006 | `01_SYSTEM_SPECIFICATION.md` | D — simulation |
| REQ-SYS-007 | `01_SYSTEM_SPECIFICATION.md` | D — simulation |
| REQ-SYS-008 | `01_SYSTEM_SPECIFICATION.md` | T — simulation harness |
| REQ-SYS-009 | `01_SYSTEM_SPECIFICATION.md` | T — simulation harness |
| REQ-SYS-010 | `01_SYSTEM_SPECIFICATION.md` | D — simulation |
| REQ-SYS-011 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-012 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-013 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-014 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-015 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-016 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-017 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-SYS-018 | `01_SYSTEM_SPECIFICATION.md` | I |
| REQ-NET-001 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-002 | `02_SOL_LATTICE_NETWORK_SPEC.md` | T — simulation harness |
| REQ-NET-003 | `02_SOL_LATTICE_NETWORK_SPEC.md` | T — simulation harness |
| REQ-NET-004 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-005 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-006 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-007 | `02_SOL_LATTICE_NETWORK_SPEC.md` | A |
| REQ-NET-008 | `02_SOL_LATTICE_NETWORK_SPEC.md` | T — simulation harness |
| REQ-NET-009 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-010 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-011 | `02_SOL_LATTICE_NETWORK_SPEC.md` | D — simulation |
| REQ-NET-012 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-013 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-014 | `02_SOL_LATTICE_NETWORK_SPEC.md` | I |
| REQ-NET-015 | `02_SOL_LATTICE_NETWORK_SPEC.md` | T — simulation harness |
| REQ-CRY-001 | `03_CRYPTOGRAPHY_SPEC.md` | T — simulation harness (test vectors / library) |
| REQ-CRY-002 | `03_CRYPTOGRAPHY_SPEC.md` | T — simulation harness |
| REQ-CRY-003 | `03_CRYPTOGRAPHY_SPEC.md` | T — simulation harness |
| REQ-CRY-004 | `03_CRYPTOGRAPHY_SPEC.md` | I |
| REQ-CRY-005 | `03_CRYPTOGRAPHY_SPEC.md` | I |
| REQ-CRY-006 | `03_CRYPTOGRAPHY_SPEC.md` | I |
| REQ-CRY-007 | `03_CRYPTOGRAPHY_SPEC.md` | I |
| REQ-CRY-008 | `03_CRYPTOGRAPHY_SPEC.md` | T — simulation harness |
| REQ-CRY-009 | `03_CRYPTOGRAPHY_SPEC.md` | D — simulation |
| REQ-CRY-010 | `03_CRYPTOGRAPHY_SPEC.md` | D — simulation |
| REQ-CRY-011 | `03_CRYPTOGRAPHY_SPEC.md` | I |
| REQ-CRY-012 | `03_CRYPTOGRAPHY_SPEC.md` | I |
| REQ-Q9-001 | `04_QUANTUM_NINE_PRIME_SPEC.md` | I |
| REQ-Q9-002 | `04_QUANTUM_NINE_PRIME_SPEC.md` | A |
| REQ-Q9-003 | `04_QUANTUM_NINE_PRIME_SPEC.md` | I |
| REQ-Q9-004 | `04_QUANTUM_NINE_PRIME_SPEC.md` | A |
| REQ-Q9-005 | `04_QUANTUM_NINE_PRIME_SPEC.md` | T — simulation harness |
| REQ-Q9-006 | `04_QUANTUM_NINE_PRIME_SPEC.md` | I |
| REQ-Q9-007 | `04_QUANTUM_NINE_PRIME_SPEC.md` | I |
| REQ-Q9-008 | `04_QUANTUM_NINE_PRIME_SPEC.md` | I |
| REQ-Q9-009 | `04_QUANTUM_NINE_PRIME_SPEC.md` | A |
| REQ-Q9-010 | `04_QUANTUM_NINE_PRIME_SPEC.md` | I |
| REQ-LAW-001 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | I |
| REQ-LAW-002 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | T — simulation harness |
| REQ-LAW-003 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | T — simulation harness |
| REQ-LAW-004 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | D — simulation |
| REQ-LAW-005 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | T — simulation harness |
| REQ-LAW-006 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | I |
| REQ-LAW-007 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | I |
| REQ-LAW-008 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | D — simulation |
| REQ-LAW-009 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | T — simulation harness |
| REQ-LAW-010 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | I |
| REQ-LAW-011 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | I |
| REQ-LAW-012 | `05_EIGHT_LAWS_GALACTUS_SPEC.md` | I |
| REQ-OS-001 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | D — simulation |
| REQ-OS-002 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | T — simulation harness |
| REQ-OS-003 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | T — simulation harness |
| REQ-OS-004 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | T — simulation harness |
| REQ-OS-005 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | D — simulation |
| REQ-OS-006 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | I |
| REQ-OS-007 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | I |
| REQ-OS-008 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | D — simulation |
| REQ-OS-009 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | T — simulation harness |
| REQ-OS-010 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | I |
| REQ-OS-011 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | I |
| REQ-OS-012 | `06_PLANE_BASE_OMEGA_OS_SPEC.md` | I |
| REQ-BRD-001 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-BRD-002 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-BRD-003 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-BRD-004 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-BRD-005 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-BRD-006 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-BRD-007 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-BRD-008 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-BRD-009 | `07_GATEWAY_BOARD_SPEC.md` | I |
| REQ-ENG-001 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-002 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | A |
| REQ-ENG-003 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-004 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-005 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-006 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-007 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-008 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-009 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-010 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-011 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ENG-012 | `08_EVENT_HORIZON_ENGINE_PAPER_STATUS_SPEC.md` | I |
| REQ-ICDE-001 | `09_ICD_ENVELOPE.md` | T — simulation harness |
| REQ-ICDE-002 | `09_ICD_ENVELOPE.md` | T — simulation harness |
| REQ-ICDE-003 | `09_ICD_ENVELOPE.md` | T — simulation harness |
| REQ-ICDE-004 | `09_ICD_ENVELOPE.md` | T — simulation harness |
| REQ-ICDE-005 | `09_ICD_ENVELOPE.md` | T — simulation harness |
| REQ-ICDE-006 | `09_ICD_ENVELOPE.md` | D — simulation |
| REQ-ICDE-007 | `09_ICD_ENVELOPE.md` | T — simulation harness |
| REQ-ICDE-008 | `09_ICD_ENVELOPE.md` | T — simulation harness |
| REQ-ICDE-009 | `09_ICD_ENVELOPE.md` | I |
| REQ-ICDN-001 | `10_ICD_NETWORK_INTERFACES.md` | I |
| REQ-ICDN-002 | `10_ICD_NETWORK_INTERFACES.md` | T — simulation harness |
| REQ-ICDN-003 | `10_ICD_NETWORK_INTERFACES.md` | T — simulation harness |
| REQ-ICDN-004 | `10_ICD_NETWORK_INTERFACES.md` | T — simulation harness |
| REQ-ICDN-005 | `10_ICD_NETWORK_INTERFACES.md` | D — simulation |
| REQ-ICDN-006 | `10_ICD_NETWORK_INTERFACES.md` | I |
| REQ-ICDN-007 | `10_ICD_NETWORK_INTERFACES.md` | I |
| REQ-ICDH-001 | `11_ICD_CHIP_BOARD_INTERFACES.md` | I |
| REQ-ICDH-002 | `11_ICD_CHIP_BOARD_INTERFACES.md` | I |
| REQ-ICDH-003 | `11_ICD_CHIP_BOARD_INTERFACES.md` | T — simulation harness |
| REQ-ICDH-004 | `11_ICD_CHIP_BOARD_INTERFACES.md` | I |
| REQ-ICDH-005 | `11_ICD_CHIP_BOARD_INTERFACES.md` | I |
| REQ-ICDH-006 | `11_ICD_CHIP_BOARD_INTERFACES.md` | D — simulation |
| REQ-ICDA-001 | `12_ICD_OS_APIS.md` | T — simulation harness |
| REQ-ICDA-002 | `12_ICD_OS_APIS.md` | T — simulation harness |
| REQ-ICDA-003 | `12_ICD_OS_APIS.md` | T — simulation harness |
| REQ-ICDA-004 | `12_ICD_OS_APIS.md` | D — simulation |
| REQ-ICDA-005 | `12_ICD_OS_APIS.md` | T — simulation harness |
| REQ-ICDA-006 | `12_ICD_OS_APIS.md` | I |
| REQ-ICDA-007 | `12_ICD_OS_APIS.md` | D — simulation |
| REQ-ICDA-008 | `12_ICD_OS_APIS.md` | I |

## 3. Traceability rules

- A requirement changes only by amendment recording Brian's ruling; silent edits are prohibited.
- A test result traces to exactly one build; counts are never merged across builds.
- Open gates (SPEC-00 §5) trace to REQ-ENG-002/004, REQ-BRD-002/005, REQ-LAW-006 and REQ-SYS-013/014 and remain open until Brian/external authority closes them.
