# 255 Lattice — crypto-agility / algorithm-family annex

**Date:** 2026-12-11. **Ordered by Brian Durgin** (voice call): "add all
their information to my lattice too to make sure that nothing can be
built without it." This annex puts the whole post-quantum algorithm
family into the 255 Lattice record beside the lattice material, so no
future build proceeds without it. **ML-DSA-87 remains the primary
signature of record, unchanged. No figure of record changed. Nothing
posted; Brian posts himself. No monetary figures.**

Sheet v2: `lattice_cryptography_255_white_sheet_v2_2026-12-11.png`
(original sheet untouched). Companion note:
`LATTICE_CRYPTOGRAPHY_255_CHECKED_NOTE_2026-12-11.md` (Grok-sourced
summary, checked; Anthropic result verified there).

## The rule this annex sets

Crypto-agility: every signature and key-establishment choice in the 255
Lattice is named from this family table, with its adoption status.
Nothing is built on an unnamed algorithm. If a family assumption falls,
the backup named here is the migration path, chosen in advance — not
improvised after a break.

## The family, and each scheme's place in Brian's lattice

### 1. ML-DSA (FIPS 204) — PRIMARY SIGNATURE, ADOPTED AND IMPLEMENTED

- Family / hard problem: module lattices — Module-LWE and Module-SIS.
- Role: digital signatures. Standard: FIPS 204, final 13 August 2024
  (from CRYSTALS-Dilithium).
- Parameter sets (public key / signature, bytes): ML-DSA-44 category 2
  (1,312 / 2,420); ML-DSA-65 category 3 (1,952 / 3,309); **ML-DSA-87
  category 5 (2,592 / 4,627)**.
- Strengths: final standard, integer arithmetic, comparatively simple
  and robust to implement, hedged or deterministic signing.
- Weaknesses: keys and signatures are kilobytes, far larger than
  classical ones; security rests on structured (module) lattices.
- Place in the 255: **the signature of record.** ML-DSA-87 signs every
  order and hop receipt; implemented for real in `lattice_ai`
  (vendored dilithium-py) and authenticates the QKD classical channel
  in `lattice_quantum`. Seed 32 bytes = 256 bits, double the 128-bit
  floor. Unchanged by this annex.

### 2. ML-KEM (FIPS 203) — KEY ESTABLISHMENT, ADOPTED IN DESIGN

- Family / hard problem: module lattices — Module-LWE.
- Role: key encapsulation (agree a 32-byte shared secret). Standard:
  FIPS 203, final 13 August 2024 (from CRYSTALS-Kyber).
- Parameter sets (encapsulation key / ciphertext, bytes): ML-KEM-512
  category 1 (800 / 768); ML-KEM-768 category 3 (1,184 / 1,088) — the
  general default; ML-KEM-1024 category 5 (1,568 / 1,568).
- Strengths: final standard, fast, modest sizes, widely deployed in
  hybrid TLS.
- Weaknesses: same structured-lattice assumption as ML-DSA — one
  lattice break would touch both; that is why the non-lattice backups
  below exist.
- Place in the 255: **key establishment where QKD is absent.** Already
  named in the design (`lattice_advisory/crypto_floor.py`: "ML-KEM
  (FIPS 203) hybrid where TLS is used; QKD link keys on gateway links
  as designed"). Honest status: named in design, **not yet implemented
  in code** — no ML-KEM code exists in `lattice_ai`,
  `lattice_quantum` or `lattice_advisory` as of this annex. Gateway
  links use QKD-derived keys as designed; ML-KEM-1024 is the matching
  category-5 choice beside ML-DSA-87 when it is built.

### 3. FN-DSA / Falcon (FIPS 206) — COMPACT-SIGNATURE ALTERNATIVE, WAIT FOR FINAL

- Family / hard problem: NTRU lattices, hash-and-sign with fast-Fourier
  trapdoor sampling (GPV framework); short vectors near a hashed point.
- Role: digital signatures. Standard: selected by NIST in 2022, to be
  FIPS 206; **still in draft / in development as of December 2026**
  (initial public draft submitted for approval August 2025; final
  expected late 2026 or 2027, not a NIST commitment).
- Parameter sets (public key / signature, bytes, signatures
  variable-length): Falcon-512 category 1 (897 / ~666); Falcon-1024
  category 5 (1,793 / ~1,280). Smallest signatures of any NIST-track
  scheme.
- Strengths: compactness — Falcon-1024's signature is under a third of
  ML-DSA-87's; verification is integer-only and fast.
- Weaknesses / hazards: signing needs floating-point discrete Gaussian
  sampling that is notoriously hard to make constant-time; timing or
  bias leaks can expose the private key while signatures still verify
  (laboratory attacks exist). No final standard yet, so encodings may
  still move.
- Place in the 255: **named alternative for size-constrained signing
  once FIPS 206 is final** and a vetted constant-time implementation
  exists. Not implemented, not adopted today; ML-DSA-87 stands.

### 4. FrodoKEM — CONSERVATIVE UNSTRUCTURED OPTION, BACKUP

- Family / hard problem: plain (unstructured) LWE over generic
  matrices — no ring or module structure for an attacker to exploit.
- Role: key encapsulation. Standard: not a NIST standard (dropped
  after Round 3 in 2022 for performance); **standardised by ISO in
  June 2026 as ISO/IEC 18033-2:2006/Amd 2:2026** (per the November
  2026 IRTF CFRG security-considerations draft; the ISO text itself is
  paywalled and was not opened — see limits). Recommended by BSI
  (FrodoKEM-976/-1344) and ANSSI as a conservative option.
- Parameter sets (public key / ciphertext, bytes, standard salted
  variant): FrodoKEM-640 category 1 (9,616 / 9,752); FrodoKEM-976
  category 3 (15,632 / 15,792); FrodoKEM-1344 category 5
  (21,520 / 21,696). Ephemeral variants run slightly smaller and must
  not be used for long-lived keys.
- Strengths: the most conservative lattice assumption in the family;
  the structured-lattice attacks (including the Anthropic result,
  which does not touch unstructured lattices) do not apply.
- Weaknesses: keys and ciphertexts roughly ten times ML-KEM's
  (FrodoKEM-976 public key is about 13× ML-KEM-768's), much slower.
- Place in the 255: **conservative backup for long-lived key
  establishment** if structured lattices ever weaken. Not implemented;
  its size cost is accepted in advance only for that contingency.

### 5. SLH-DSA (FIPS 205) — HASH-BASED SIGNATURE BACKUP, ADOPTED AS BACKUP

- Family / hard problem: hash functions only (Merkle trees over
  few-time signatures, from SPHINCS+). No lattice assumption at all.
- Role: digital signatures. Standard: FIPS 205, final 13 August 2024.
- Parameter sets: 12 (SHA2 or SHAKE × 128/192/256 × s small-signature
  or f fast-signing). Public keys tiny (32 / 48 / 64 bytes);
  signatures large: 7,856 (128s) to 49,856 bytes (256f);
  SLH-DSA-256s category 5 is 64 / 29,792.
- Strengths: security rests only on the hash function — the most
  conservative signature assumption available; stateless.
- Weaknesses: very large signatures and slow signing, especially the
  small-signature sets.
- Place in the 255: **the signature backup so a lattice break is not
  fatal** — root-of-trust, firmware and long-life records are its
  natural seat. Not implemented in code yet. It is also one of the two
  named replacements (with ML-DSA-87 itself) for the Ed25519 finding
  below, when Brian rules on it.

### 6. HQC — CODE-BASED KEM BACKUP, ADOPTED AS BACKUP

- Family / hard problem: error-correcting codes — quasi-cyclic
  syndrome decoding (Hamming metric). No lattice assumption.
- Role: key encapsulation. Standard: **selected by NIST on 11 March
  2025** as the fifth post-quantum algorithm and designated backup to
  ML-KEM (NIST IR 8545); draft expected around 2026, final around
  2027; FIPS number not yet assigned in most sources (some say 207 —
  unconfirmed, not relied on here).
- Parameter sets (public key / ciphertext, bytes, Round-4 submission
  sizes; the current specification renames them HQC-1/-3/-5 with
  slightly smaller keys, e.g. 2,241 vs 2,249 — final standard may
  adjust): HQC-128 category 1 (2,249 / 4,433); HQC-192 category 3
  (4,522 / 8,978); HQC-256 category 5 (7,245 / 14,421).
- Strengths: completely different mathematics from ML-KEM — the
  hedge NIST chose for exactly that reason.
- Weaknesses: keys and ciphertexts several times ML-KEM's (category-3
  ciphertext about 8.3× ML-KEM-768's), slower, standard not final.
- Place in the 255: **the key-establishment backup** beside ML-KEM.
  Not implemented; build only when the standard is final or Brian
  orders it.

### 7. South Korea KpqC: NTRU+ and SMAUG-T — NOTED ONLY, NOT ADOPTED

- Family / hard problems: lattice KEMs — NTRU+ on the NTRU problem,
  SMAUG-T on Module-LWE / Module-LWR. Selected January 2025 by South
  Korea's KpqC competition (with HAETAE and AIMer signatures), moving
  into Korean Industrial Standards; national transition target 2035.
- Sizes (public key / ciphertext, bytes): NTRU+768 level 1
  (1,152 / 1,152), NTRU+1152 level 5 (1,728 / 1,728); SMAUG-T128
  level 1 (672 / 672), SMAUG-T256 level 5 (1,440 / 1,376).
- Strengths: compact and fast, independent national evaluation.
- Weaknesses: do not interoperate with ML-KEM; less public scrutiny
  than the NIST set; specifications may still change in Korean
  standardisation.
- Place in the 255: **interoperability awareness only.** Recorded so
  the family picture is complete; not adopted, not implemented. HAETAE
  (module-lattice signature) and AIMer (symmetric MPC-in-the-head
  signature) are noted for the same reason.

## What is actually implemented today (checked in code, 2026-12-11)

- **ML-DSA-87: implemented and signing** (`lattice_ai/identity.py`,
  vendored dilithium-py; QKD classical channel authenticated with it).
- **AES-256-GCM** under link keys, UDP port 50255, replay refused.
- **Decoy-state BB84 QKD and QRNG: software implemented and tested
  against simulation** (battery 23/23); physical quantum hardware not
  built. Honest boundary stands.
- **ML-KEM: named in design only, no code yet.**
- **FN-DSA, FrodoKEM, SLH-DSA, HQC, NTRU+, SMAUG-T: not implemented.**
  They are in the record now as named backup/alternative/noted, so a
  build that needs them starts from this annex.
- **Ed25519 finding stands** (from the 2026-12-11 audit): the operator
  advisory AI signs with classical Ed25519, which Shor breaks. Not
  fixed here; Brian's ruling. The named quantum-proof replacements are
  ML-DSA-87 (primary) or SLH-DSA (backup) from this annex.

## Checker

16/16 checks pass, planted error (ML-DSA-87 signature 4,628 bytes)
caught. Recomputed: seed bits and floor, epsilon margin, finite-key
cost 2,619, size orderings across the family, HQC and FrodoKEM size
ratios against ML-KEM-768, category mappings.

## Sources (checked 2026-12-11)

- NIST FIPS 203 / 204 / 205 (final 13 August 2024) sizes and
  categories, via NIST-derived tables:
  https://mctaba.com/learn/cryptography/nist-post-quantum-standards-ml-kem-ml-dsa
  and https://jacar.es/en/fips-203-204-205-explained-ml-kem-ml-dsa-slh-dsa/
- FN-DSA / FIPS 206 draft status, Falcon sizes, floating-point hazard:
  https://www.pqaudit.org/algorithms/fn-dsa/ and
  https://fieldguide.lamarrlabs.com/FIPS-206-(FN-DSA)
- HQC selection 11 March 2025 (NIST IR 8545), sizes:
  https://www.pqaudit.org/algorithms/hqc/ and
  https://fieldguide.lamarrlabs.com/HQC-(Hamming-Quasi-Cyclic)
- FrodoKEM unstructured LWE, ISO June 2026, sizes:
  https://www.ietf.org/archive/id/draft-irtf-cfrg-frodokem-security-considerations-00.txt
  and https://www.pqaudit.org/algorithms/frodokem/
- KpqC selections January 2025, NTRU+ / SMAUG-T sizes:
  https://appliedpqc.io/blog-global-pqc-upgrade-algorithms.html and
  https://fieldguide.lamarrlabs.com/KpqC-(South-Korea)
- Brian's code: `~/workspace/lattice_ai/`, `~/workspace/lattice_quantum/`,
  `~/workspace/lattice_advisory/crypto_floor.py` and `operator.py`.

## Limits — what could not be verified

- The ISO/IEC 18033-2 Amendment 2 text is paywalled and was not
  opened; FrodoKEM's June 2026 ISO standardisation rests on the IRTF
  draft and scheme-team reporting.
- FIPS 206 and the HQC standard are not final; sizes and dates may
  move. HQC's FIPS number is unconfirmed in primary sources.
- Korean parameter sizes are from secondary tables, not the KpqC
  specifications themselves.
- No scheme here was re-derived or cryptanalysed; this annex records
  the family and its assigned places, it does not prove any scheme.
