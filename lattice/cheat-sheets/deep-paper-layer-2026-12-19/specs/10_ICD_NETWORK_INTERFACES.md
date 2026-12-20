# ICD — Network Interfaces

| Field | Value |
|---|---|
| Document | ICD-10 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Interfaces

| ID | Interface | Medium / port | Carries |
|---|---|---|---|
| NET-IF-1 | WireGuard overlay | UDP 51820, 10.255.0.0/16, hub 10.255.0.1 | Encapsulated band traffic between enrolled peers |
| NET-IF-2 | Act transport | UDP 50255 inside overlay | ICD-09 envelopes |
| NET-IF-3 | Band VLANs | VLAN 8/16/96/168/216/246, subnets SPEC-02 §3 | Band-local traffic; inter-VLAN via gateway/Cage only |
| NET-IF-4 | Operator console | Local / enrolled-peer only | Proposals, approvals, all-stop (ICD-12) |

## 2. Rules

Deny-by-default firewalling between VLANs; no route to Act 0; Act 256 loopback local only; .254 gateway paper default, .255 broadcast reserved; acts >254 in a /24 are reached via their band gateway address mapping recorded in the implementation profile (paper), never by renumbering acts. No interface in this ICD connects to the public internet, SCADA or live plant. This ICD authorises no live network build.

## 3. Requirements

**REQ-ICDN-001** — NET-IF-1 shall be WireGuard, UDP 51820, overlay 10.255.0.0/16, hub 10.255.0.1, enrolled peers only.

- Verification: **I**
- Notes: SPEC-02 §4.

**REQ-ICDN-002** — NET-IF-2 shall carry only ICD-09 envelopes on UDP 50255 inside the overlay; non-envelope payloads shall be dropped.

- Verification: **T — simulation harness**
- Notes: No side channels.

**REQ-ICDN-003** — NET-IF-3 band VLANs shall be 8/16/96/168/216/246 with subnets per SPEC-02; inter-VLAN forwarding shall require gateway/Cage approval.

- Verification: **T — simulation harness**
- Notes: Deny by default.

**REQ-ICDN-004** — No interface shall provide a route to Act 0 or forward Act 256 loopback off-node.

- Verification: **T — simulation harness**
- Notes: Routability rules.

**REQ-ICDN-005** — Operator console access (NET-IF-4) shall require enrolled identity + operator-chip gating for critical functions.

- Verification: **D — simulation**
- Notes: Galactus/critical gating.

**REQ-ICDN-006** — No network interface shall connect to SCADA, live plant or public-internet actuation under this ICD.

- Verification: **I**
- Notes: No-SCADA boundary.

**REQ-ICDN-007** — Address mapping for acts exceeding /24 host range shall be recorded in an implementation profile and shall not renumber acts.

- Verification: **I**
- Notes: Paper mapping; .254/.255 default.
