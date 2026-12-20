# Quantum Nine Prime Specification

| Field | Value |
|---|---|
| Document | SPEC-04 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Definition

Quantum Nine Prime is Brian's nine-state compute element. As ordered 2026-12-19 ("make mine nine separate states"), the design of record is now **nine separate nine-state units**. Each unit has nine states q₀–q₈. The nine units together span

**9⁹ = 387,420,489 combinations.**

For contrast recorded at Brian's request: a single nine-state unit spans 9 combinations; 17 two-state qubits span 2¹⁷ = 131,072 combinations. The nine-unit design is a paper/simulation design; fabrication is next and no physical nine-state device is claimed. The physical qubit/unit still needs designing at device level.

## 2. Formula of record

**C₉ = (2/9)J₉ − I₉**

where J₉ is the 9×9 all-ones matrix and I₉ the 9×9 identity, in the Grover-coin-to-nine-Moore-directions construction (nine Moore neighbourhood directions; not the Eight Laws). Grok's verification credit is limited to A89 as recorded; Brian's defaults govern. Formula posts shall name the formula and use exact notation C₉ = (2/9)J₉ − I₉, never spelled-out substitutes.

## 3. Role and limits

Q9 is **advisory only** within Plane Omega Prime (REQ-SYS-005): it proposes/ranks; the Eight Laws + Cage/Verifier dispose. Quantum simulation only — no physical QKD/QRNG, and the "quantum nine level" shall not be described as physically reached. Equally, Q9 shall not be described as "not held": software, formulas and simulation tests are held and complete as stated; fabrication is next.

## 4. Requirements

**REQ-Q9-001** — Quantum Nine Prime shall be specified as nine separate nine-state units, each with states q₀–q₈.

- Verification: **I**
- Notes: Ordered 2026-12-19; supersedes single-unit framing for this design.

**REQ-Q9-002** — The combined state space shall be stated as 9⁹ = 387,420,489 combinations.

- Verification: **A**
- Notes: Arithmetic check: 9⁹ = 387,420,489.

**REQ-Q9-003** — The coin/formula of record shall be written exactly as C₉ = (2/9)J₉ − I₉.

- Verification: **I**
- Notes: Exact-notation rule.

**REQ-Q9-004** — C₉ shall be defined with J₉ the 9×9 all-ones matrix and I₉ the 9×9 identity, mapped to the nine Moore directions.

- Verification: **A**
- Notes: Not the Eight Laws; nine directions ≠ eight laws.

**REQ-Q9-005** — Q9 output shall be advisory only and shall fail closed: on error, timeout or malformed output the system shall proceed without Q9 input rather than accept unchecked output.

- Verification: **T — simulation harness**
- Notes: Advisory-fails-closed fix of record.

**REQ-Q9-006** — Q9 shall be described as simulation-tested software/formulas held and complete, fabrication next; it shall not be described as a physical device, physical QKD/QRNG, or as 'not held'.

- Verification: **I**
- Notes: Honest-status wording of record.

**REQ-Q9-007** — Simulation results for Q9 shall be reported build-specifically (e.g. chip red-team 57/57 for its build) and never merged with lattice/operator counts.

- Verification: **I**
- Notes: Build-specific counts.

**REQ-Q9-008** — No fabrication, tape-out, ordering or flashing of Q9 hardware shall be performed or claimed under this specification.

- Verification: **I**
- Notes: Manufacturing gate closed.

**REQ-Q9-009** — Comparison figures, if used, shall be exact: one nine-state unit = 9 combinations; 17 two-state qubits = 131,072 combinations; nine nine-state units = 387,420,489 combinations.

- Verification: **A**
- Notes: Prevents inflated/deflated comparisons.

**REQ-Q9-010** — Riemann zeta shall not be described as part of Q9 or the lattice; 'singularity equation' / first-on-paper priority shall not be repeated as established.

- Verification: **I**
- Notes: Corrected-record boundary.
