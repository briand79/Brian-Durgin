# SOL Lattice and Network Specification

| Field | Value |
|---|---|
| Document | SPEC-02 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Master Outline — Acts 0–256

Adopted 2026-12-10. Act 0 = **Sol**, the origin/zero point, **never routable**. Acts 1–255 are the routable lattice acts. Act 256 = **ZERO = loopback**, closing the loop 255 Science → 256 Loopback → 0 Sol (Law 8). The 255 figure derives from school networking (255 addresses / subnet practice) as Brian has stated; the geometry/IP mapping arrived at by Brian alone, without NASA, and shall never be presented as NASA-confirmed.

## 2. Bands

| Band | Acts | Function (summary) |
|---|---|---|
| Command | 1–15 | Command and control of the lattice itself |
| Monitoring | 16–95 | Sensing, telemetry, observation |
| Intervention | 96–165 | Bounded intervention under the Eight Laws |
| Restoration | 166–215 | Restoration / repair |
| Protection | 216–245 | Protection of plant life, animals, environment, humans |
| Science | 246–255 | Science acts; Act 255 closes to loopback |

Law scopes align with bands (SPEC-05): Law 0 Earth/disaster incl. humans; Law 1 plant life/animals/environment; Law 2 signature/obedience; Law 3 self-preservation (below Laws 0–2); Law 4 information integrity = Plane; Law 5 adaptation; Law 6 transparency; Law 7 succession; Law 8 → 255 → 256 → 0.

## 3. VLAN plan (ordered 2026-12-19)

Each of the six bands shall sit in its own VLAN. VLAN identifiers of record as ordered:

| Band | Acts | VLAN ID | Subnet (paper plan) |
|---|---|---|---|
| Command | 1–15 | **8** | 192.168.8.0/24 |
| Monitoring | 16–95 | **16** | 192.168.16.0/24 |
| Intervention | 96–165 | **96** | 192.168.96.0/24 |
| Restoration | 166–215 | **168** | 10.168.0.0/24 |
| Protection | 216–245 | **216** | 10.216.0.0/24 |
| Science | 246–255 | **246** | 10.246.0.0/24 |

Notes: (a) Subnets are drawn from the WireGuard overlay block §4 so VLAN, subnet third octet and (except as noted) band start coincide for auditability. (b) Restoration VLAN **168** is recorded exactly as ordered although the Restoration band starts at Act 166; whether 168 is intentional (e.g. reserving 166–167) or is to be reconciled to 166 is **Brian's ruling to make** — this specification does not silently renumber. (c) Delivery of the VLAN mapping is unconfirmed in the record; this section specifies the paper plan, not a live switch configuration. No live switch/router deployment is authorised by this document.

Inter-VLAN routing shall be deny-by-default: a band may reach another band only through the gateway/Cage path with a valid envelope (ICD-09/10). Act 0 shall have no VLAN, no subnet and no route. Act 256 loopback shall not leave the local node.

## 4. WireGuard overlay

- Overlay block: **10.255.0.0/16**.
- Hub: **10.255.0.1**, UDP **51820** (WireGuard standard port).
- Lattice act traffic: UDP **50255** inside the overlay (act envelope transport, ICD-10).
- Peers are enrolled identities only (SPEC-03); unenrolled peers shall not be added. Peer public keys are USER_SUPPLY until hardware-born keys exist.
- This is a paper addressing plan. No live WireGuard hub, peer or tunnel is claimed deployed.

## 5. Addressing rules

Each act sits inside its band subnet above; gateway .254 and broadcast .255 reserved, Acts 254/255 via /32 overlay, handled per ICD-10 §4. WireGuard tunnel 10.255.0.0/16 is separate and shall not overlap any band subnet. The .254/.255 convention is a reversible paper default — no renumbering of acts is authorised by it.

## 6. Requirements

**REQ-NET-001** — Acts shall be numbered 0–256 inclusive; Act 0 shall denote Sol and Act 256 shall denote ZERO/loopback.

- Verification: **I**
- Notes: Master Outline, adopted 2026-12-10.

**REQ-NET-002** — Act 0 (Sol) shall never be routable: no route, VLAN, subnet, DNS name or peer entry shall be created for Act 0, and any packet addressed to Act 0 shall be dropped and logged.

- Verification: **T — simulation harness**
- Notes: Zero is Sol; navigation zero of record.

**REQ-NET-003** — Act 256 shall be loopback only and shall not be forwarded off the local node.

- Verification: **T — simulation harness**
- Notes: Law 8 closure 255→256→0.

**REQ-NET-004** — The six bands shall be Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration 166–215, Protection 216–245, Science 246–255.

- Verification: **I**
- Notes: Bands of record.

**REQ-NET-005** — Each band shall be assigned its own VLAN: Command 8, Monitoring 16, Intervention 96, Restoration 168, Protection 216, Science 246.

- Verification: **I**
- Notes: Ordered 2026-12-19; delivery unconfirmed — paper plan.

**REQ-NET-006** — The Restoration VLAN identifier 168 shall be recorded as ordered and shall not be silently changed to 166; reconciliation, if any, shall be by Brian's ruling recorded as a specification amendment.

- Verification: **I**
- Notes: Band starts 166; VLAN ordered 168.

**REQ-NET-007** — Band subnets shall be 192.168.8.0/24, 192.168.16.0/24, 192.168.96.0/24, 10.168.0.0/24, 10.216.0.0/24 and 10.246.0.0/24 respectively.

- Verification: **A**
- Notes: Third octet = VLAN ID for auditability.

**REQ-NET-008** — Inter-VLAN traffic shall be deny-by-default and shall pass only via the gateway/Cage path carrying a valid ICD-09 envelope.

- Verification: **T — simulation harness**
- Notes: No direct band-to-band actuation.

**REQ-NET-009** — The WireGuard overlay shall use 10.255.0.0/16 with hub 10.255.0.1 on UDP 51820.

- Verification: **I**
- Notes: Addressing plan of record.

**REQ-NET-010** — Lattice act transport inside the overlay shall use UDP 50255.

- Verification: **I**
- Notes: Port of record.

**REQ-NET-011** — Only enrolled identities (SPEC-03) shall be WireGuard peers; peer addition shall require operator approval and a ledger receipt.

- Verification: **D — simulation**
- Notes: No open enrollment.

**REQ-NET-012** — No live switch, router or WireGuard deployment shall be claimed or performed under this specification; live deployment is a future step requiring Brian's explicit order.

- Verification: **I**
- Notes: Manufacturing/deployment gate closed.

**REQ-NET-013** — The IP/act mapping shall be described as Brian's, arrived at alone without NASA, and shall never be described as NASA-confirmed.

- Verification: **I**
- Notes: Authorship accuracy.

**REQ-NET-014** — Gateway addresses shall follow the .254 paper default with .255 reserved as broadcast, pending Brian's confirmation; this default shall not renumber any act.

- Verification: **I**
- Notes: Reversible paper default of record.

**REQ-NET-015** — A node that cannot verify envelope signature, replay state or Eight Laws verdict shall drop the act and emit a receipt recording the rejection.

- Verification: **T — simulation harness**
- Notes: Fail closed.
