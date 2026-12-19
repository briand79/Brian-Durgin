# Event Horizon Engine — Paper Status Specification

| Field | Value |
|---|---|
| Document | SPEC-08 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Status, not redesign

This document specifies the **paper status** of Brian's Event Horizon engine design. It does not redesign the engine. Design changes move only on Brian's orders. Picture redesigns anchor on the 002G master same-engine picture of record; this specification contains no picture and authorises no regeneration.

## 2. Design of record (summary, Brian's)

Rings spin 360° around a ball of fusion; gold X/Y rings, silver-clad copper Z holds it together; 360° gyroscopic precession; core → copper → brass spine → golds, hub-connected at poles, one pair. Proton core runs the crystals; exhaust runs stern proton engines. Crystals extract **no** Casimir power; core-fed rings shape/form the shell, spin gives stability. Gold pure; graphite heat/damping/bearing only. Bearing balls only (no race/housing), hardened track strip, ceramic Si₃N₄. Hollow design shell (gold hollow ribbed composite, brass hollow lattice, copper composite; 3,503.8 t lighter machine). Spin/precession 0.50/0.50 RPM; 360° wobbler. Gyroscope Balance: **I·ω·Ω = M·g·d** (vectors, never scalars). Ship Rev 1 (Event Horizon Galactic Carrier, never "Grand"): 324.1 × 94.5 × 61.1 m, 151,696 t, 1,000 crew, no hangar/dropships, bow smooth, engine aft.

## 3. 002 bench of record and ledger

Twin tracks, crystals between tracks, bearings X/Y/Z, copper Z to wobbler, no centre bar, rings + wobbler 360°, gearing 3000:1 to 0.50 RPM, **16 crystals (8/ring)**, core **50.167 GW** (= 34.7 + 15.467 GW; per-crystal 0.967 GW in the two-ring ledger context of record; two-ring ledger 57.9 GW; six-ring removed — do not revive). Bench is simulated only.

## 4. Open physics — source open

Negative-energy balance: need ~1.73×10⁴⁰ J/m³ against Casimir π²ħc/(720d⁴); gap 39.6 orders at 100 nm, 37.5 at 30 nm. **Balance closed on paper; source open.** No known sustained negative-energy source (A108); never claim solved. Crystal tuning is not the negative source. Crystals shape/sense the shell; they do not make the bubble. Material hoop gap 28.4 orders; assembly/formation open. **HOLD_SOURCE_OPEN.**

## 5. GATE_05 HOLD (002G reconciliation, paper only)

32-bay diagonal measures 1.377× against a 1.39× floor: **GATE_05 HOLD**. A 40-bay/20-crystal fallback passes on paper (+0.5 t, 54.033 GW) but is **not adopted**: the 16-crystal / 50.167 GW baseline remains absent a bench result or Brian's ruling. No design change is made by this specification.

## 6. Requirements

**REQ-ENG-001** — Engine paper status shall be stated as: 16 crystals (8/ring), core 50.167 GW, bench simulated only.

- Verification: **I**
- Notes: 002 bench of record, 2026-12-16.

**REQ-ENG-002** — GATE_05 shall be stated as HOLD: 32-bay diagonal 1.377× vs 1.39× floor.

- Verification: **A**
- Notes: 002G reconciliation figures.

**REQ-ENG-003** — The 40-bay/20-crystal fallback (54.033 GW, +0.5 t) shall be described as paper fallback only, not adopted, pending bench/Brian ruling.

- Verification: **I**
- Notes: Baseline stands.

**REQ-ENG-004** — The negative-energy source shall be stated as OPEN (HOLD_SOURCE_OPEN); no document shall claim the source/bubble problem solved.

- Verification: **I**
- Notes: A108; balance closed, source open.

**REQ-ENG-005** — Crystals shall be described as shaping/sensing the shell, extracting no Casimir power, and not making the bubble; crystal tuning shall not be described as the negative source.

- Verification: **I**
- Notes: Settled rulings.

**REQ-ENG-006** — This specification shall not redesign the engine, ship or carrier; design changes require Brian's order and anchoring on the 002G master picture.

- Verification: **I**
- Notes: No-redesign boundary.

**REQ-ENG-007** — Six-ring configurations and the A1 gain figure shall not be revived or used.

- Verification: **I**
- Notes: Removed / non-reproducing of record.

**REQ-ENG-008** — Gyroscope Balance shall be written I·ω·Ω = M·g·d with vectors, never scalars.

- Verification: **I**
- Notes: Exact notation.

**REQ-ENG-009** — No engine fabrication, quoting, ordering or test-hardware build shall be performed or claimed under this specification.

- Verification: **I**
- Notes: Manufacturing gate closed.

**REQ-ENG-010** — Engine material shall not be inserted into system films/posts unless Brian explicitly orders an engine piece.

- Verification: **I**
- Notes: No-engine-in-films rule.

**REQ-ENG-011** — Hydrogen cooling shall be treated as done and shall not be re-offered as an open item.

- Verification: **I**
- Notes: Closed item of record.

**REQ-ENG-012** — Forks/TF-002, Tesla coils/layer and related formulas shall be described as drive/sense/shaping only, never as a negative-energy source.

- Verification: **I**
- Notes: Rhyme/sensor boundary.
