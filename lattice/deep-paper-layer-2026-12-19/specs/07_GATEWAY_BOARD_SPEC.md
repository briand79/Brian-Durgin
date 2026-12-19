# Gateway Board Specification (Paper)

| Field | Value |
|---|---|
| Document | SPEC-07 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Board of record (paper)

| Element | Part / board of record | Role |
|---|---|---|
| FPGA board | ULX3S (ECP5-85k) | Lattice/Q9 logic prototyping target; ECP5 synthesis/PnR passed at 25 MHz in simulation/local bitstream only (A150) |
| MCU board | NUCLEO-H753ZI (STM32H753) | Gateway MCU; STM32 bare-metal paper default (A153); simulated 56/56, nothing flashed |
| Secure element | SE050 (NXP) | Classical hardware-born identity |
| Operator/anchor keys | Nitrokey (design) | Operator, anchor, zero-base administrator key hardware (A127); none enrolled/bought |
| Network | WireGuard hub role | 10.255.0.1, UDP 51820 (SPEC-02) |

**Known gap of record:** nothing checked generates ML-DSA-87 on-device; ML-DSA-87 therefore remains in software with USER_SUPPLY keys until Brian's chip is built. Builder state of record: NOT_READY_USER_SUPPLY. Paperwork/coding proceeded **without ordering parts**; Brian: "I can't do any manufacturing" — reopening manufacture is his word alone.

Licensing of record: Lattice MIT; gateway board CERN-OHL-S + CC BY.

## 2. Requirements

**REQ-BRD-001** — The gateway board of record shall be ULX3S (ECP5-85k) + NUCLEO-H753ZI (STM32H753) + SE050 + Nitrokey-design operator keys, as tabulated.

- Verification: **I**
- Notes: Board of record.

**REQ-BRD-002** — The specification shall state that no checked part generates ML-DSA-87 on-device and that ML-DSA-87 remains software/USER_SUPPLY until Brian's chip exists.

- Verification: **I**
- Notes: Known gap, never hidden.

**REQ-BRD-003** — ECP5 synthesis/PnR results shall be described as local bitstream/simulation only (25 MHz, A150); no flashing or hardware operation shall be claimed.

- Verification: **I**
- Notes: Honest status.

**REQ-BRD-004** — STM32 results shall be described as simulated only (56/56 for its build); nothing flashed shall be claimed.

- Verification: **I**
- Notes: Build-specific count.

**REQ-BRD-005** — No parts shall be quoted, ordered, purchased or flashed under this specification; builder state remains NOT_READY_USER_SUPPLY until Brian reopens manufacturing.

- Verification: **I**
- Notes: Manufacturing gate closed.

**REQ-BRD-006** — Board interfaces shall follow ICD-11; unspecified pins/voltages shall be marked TBD-by-Brian rather than invented.

- Verification: **I**
- Notes: No invented hardware facts.

**REQ-BRD-007** — Gateway board design licensing shall be stated as CERN-OHL-S + CC BY; lattice licensing as MIT.

- Verification: **I**
- Notes: Licensing of record.

**REQ-BRD-008** — SE050 use shall be specified for classical hardware-born identity only; it shall not be described as providing ML-DSA-87.

- Verification: **I**
- Notes: Prevents overclaim.

**REQ-BRD-009** — Operator/anchor/zero-base keys shall be specified as Nitrokey-design hardware, none enrolled or bought.

- Verification: **I**
- Notes: A127 ruling; honest status.
