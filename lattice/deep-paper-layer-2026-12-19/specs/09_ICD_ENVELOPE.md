# ICD — Act Envelope

| Field | Value |
|---|---|
| Document | ICD-09 |
| Date | 2026-12-19 |
| Author of designs, laws, architecture and rulings | Brian Durgin |
| Code / document drafting | Muse, under Brian Durgin's orders, open source under his name |
| Status | **Paper / simulation only** |
| Classification | Formal specification — not a deployment, fabrication, certification or operating authority |

> **Honest status (applies to every document in this set).** Software, formulas, design and simulation are done/tested only where expressly stated in the record. Fabrication, hardware-born keys, real nodes, live deployment, independent audit and legal authority are **next, not held**. Quantum work is simulation only: no physical QKD/QRNG and no physical nine-state device is claimed. **SOC 2: not compliant, not audited, not certified** — never self-declared. Nothing in this set authorises a quote, order, purchase, flashing, deployment, posting, key generation, or SCADA / live control action. Those steps require Brian Durgin's explicit separate order, and several require external authority that has not been obtained.

**Verification methods** used for every requirement: **I** = Inspection, **A** = Analysis, **D** = Demonstration (simulation), **T** = Test (simulation / local test harness unless expressly stated otherwise). A verification method marked D/T in this paper layer means simulation or local harness only; it does not imply hardware, live-network or field verification.

**Requirement language.** "shall" = binding paper requirement. "shall not" = binding prohibition. Requirements are numbered `REQ-<area>-<nnn>` and traced in `13_REQUIREMENTS_TRACEABILITY_MATRIX.md`.

---

## 1. Purpose

Defines the single envelope every lattice act travels in. An act without a valid envelope does not exist as far as any node is concerned.

## 2. Logical format (canonical, paper)

| Field | Type | Notes |
|---|---|---|
| `version` | u8 | Envelope version; unknown version = reject |
| `alg_id` | u16 | Algorithm suite identifier (ML-DSA-87 / ML-KEM-1024 / AES-256-GCM suite of record) |
| `act_src` | u16 | Source act 1–255 (0 and 256 invalid as routable source) |
| `act_dst` | u16 | Destination act 1–255 (0 invalid; 256 loopback-local only) |
| `band_vlan` | u16 | VLAN of destination band (SPEC-02) |
| `identity_id` | bytes | Enrolled identity reference (not key material) |
| `counter` | u64 | Monotonic per-identity replay counter |
| `issued_at` / `ttl` | i64 / u32 | Issue time and time-to-live; expired = reject |
| `withdrawal_ref` | bytes, optional | Reference allowing TTL/withdrawal before execution |
| `quorum` | list | 7-of-11 signatures for critical acts; empty only for non-critical |
| `payload_ct` | bytes | AES-256-GCM ciphertext, fresh nonce in `nonce` |
| `nonce` | bytes | Unique per envelope (REQ-CRY-003) |
| `signature` | bytes | ML-DSA-87 over canonical header + payload hash |
| `prev_receipt_hash` | bytes | Hash-chain link to previous ledger receipt |

Canonical encoding (field order, endianness, length prefixes) shall be fixed in the implementation profile before any interoperability claim; until then this ICD is a logical format, paper only. No production keys exist to sign with (USER_SUPPLY).

## 3. Processing order (receiver)

Parse → version/alg check → Act 0/256 routability check → band/VLAN authority → TTL → replay counter → ML-DSA-87 verify → quorum (if critical) → AES-256-GCM open (header as AAD) → Eight Laws + Cage/Verifier → execute or reject → receipt to hash-chained ledger either way.

## 4. Requirements

**REQ-ICDE-001** — Every act shall be carried in the envelope defined in §2; unenveloped acts shall be rejected.

- Verification: **T — simulation harness**
- Notes: Single choke point.

**REQ-ICDE-002** — Envelopes with act_src or act_dst = 0 shall be rejected as unroutable (Sol); act_dst = 256 shall be accepted only as local loopback.

- Verification: **T — simulation harness**
- Notes: SPEC-02 routability.

**REQ-ICDE-003** — The ML-DSA-87 signature shall cover the canonical header and payload hash; any field mutation shall invalidate the envelope.

- Verification: **T — simulation harness**
- Notes: Tamper-evidence.

**REQ-ICDE-004** — AES-256-GCM shall use a fresh nonce per envelope with the header as AAD.

- Verification: **T — simulation harness**
- Notes: REQ-CRY-003.

**REQ-ICDE-005** — Replayed counters, expired TTLs and withdrawn envelopes shall be rejected with a receipt.

- Verification: **T — simulation harness**
- Notes: Replay/TTL/withdrawal of record.

**REQ-ICDE-006** — Critical-act envelopes shall carry 7-of-11 quorum signatures; fewer shall be rejected.

- Verification: **D — simulation**
- Notes: Quorum of record.

**REQ-ICDE-007** — Every envelope outcome (accept/reject) shall emit a receipt linked by prev_receipt_hash into the hash-chained ledger.

- Verification: **T — simulation harness**
- Notes: Law 6.

**REQ-ICDE-008** — Unknown version or alg_id shall be rejected, never guessed.

- Verification: **T — simulation harness**
- Notes: Fail closed / agility.

**REQ-ICDE-009** — The envelope shall contain no private key material, seeds or shared secrets.

- Verification: **I**
- Notes: Key custody.
