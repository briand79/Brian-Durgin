# Lattice cryptography in the 255 Lattice — checked note

**Date:** 2026-12-11. **Source of the pasted summary:** supplied by Brian
Durgin, sourced from **Grok** (Brian: "I got that from Gronk"). Grok's text
is not Brian's writing and is not a primary source; every claim below was
checked against the NIST standards, Brian's 255 record, and open sources.
Nothing posted; Brian posts himself. No monetary figures. No design figure
of record changed.

Sheet: `lattice_cryptography_255_white_sheet_2026-12-11.png` (3840 × 2160).

## What the Grok summary got right

- A cryptographic lattice is the set of whole-number combinations of basis
  vectors; SVP, CVP and LWE (Learning With Errors, b = A·s + e mod q) are
  the core hard problems, with Ring-LWE and Module-LWE the structured
  variants. No known quantum algorithm solves them efficiently at the
  standard sizes; Shor's algorithm breaks RSA and elliptic curves.
- NIST finalised FIPS 203 (ML-KEM, key agreement, Module-LWE), FIPS 204
  (ML-DSA, signatures, Module-LWE and Module-SIS) and FIPS 205 (SLH-DSA,
  hash-based signature backup) on 13 August 2024. Parameter sets
  ML-KEM-512/768/1024 and ML-DSA-44/65/87; ML-KEM-768 public key
  1,184 bytes. All verified.
- Two lattices, one word: the cryptographic grid is distinct from Brian's
  255 Lattice of nodes, subnets and laws.

## The Anthropic claim — verified, with limits

Verified as real, not a rumour: on 30 November 2026 Anthropic published
four papers on lattice cryptography, discovered by an internal research
Claude model, with a Lean 4 formalisation (132 main statements). The lead
paper gives a quantum quasi-polynomial algorithm for certain structured
(Module-LWE / Module-SIS) problems as ring degree n grows at fixed rank.
The Cryptography Incident Review Group (21 cryptographers) assessed it the
same day as "galactic": even 2^1000 quantum operations fall far short
against the smallest standard sets (ML-KEM-512, ML-DSA-44), under
assumptions favouring the attacker. The standards fix n = 256 and raise
rank k for security, so the asymptotic speedup does not reach ML-KEM or
ML-DSA parameter sets. No classical attack was improved; unstructured
lattices were unaffected or strengthened. Anthropic and CIRG both state
the standards stand and migration should continue. Sources: Cloud
Security Alliance research note, Quantum Computing Report, DataCamp and
CISO Platform summaries of the Anthropic repository and CIRG assessment,
checked 2026-12-11. The papers themselves were not re-derived here; the
existence, date, authorship claim and CIRG verdict are multiply
corroborated.

## Where it sits in Brian's 255 Lattice

- **Sign:** ML-DSA-87, the FIPS 204 top parameter set, NIST category 5,
  signs orders and hop receipts. Public key 2,592 bytes, expanded secret
  key 4,896 bytes, signature 4,627 bytes — all matching FIPS 204.
- **Seed:** 32 bytes = 256 bits, double the 128-bit floor. Never
  128 bytes. The seed length is the same for every ML-DSA set.
- **Encrypt:** AES-256-GCM under link keys on UDP port 50255, replay
  refused by per-sender sequence number.
- **Quantum keys:** decoy-state BB84 QKD, abort above 8% QBER (theory
  limit about 11%; intercept-and-resend about 25%, caught, no key).
  Finite-key epsilon = 2^-128 at its true cost of 2,619 bits a session
  (5,387 − 2,768), correcting the earlier simplified 192-bit figure,
  which the record already marks corrected.
- **Quantum randomness:** QRNG seed refused below 128 bits of proven
  min-entropy; extraction sized (256 + 64) / H_min. Operator security
  chips hold the private key on-chip, never exported; physical chips are
  hardware to buy, software tested against a simulated authenticator.
- **Honest boundary:** post-quantum signatures are standardised and in
  the design. QKD and QRNG software is implemented and tested against
  simulation (battery 23/23, both-ways controls). Physical quantum
  hardware is not yet built; quantum nine level is not reached; Tron
  level remains the goal.

## Internal error-check of Brian's cryptographic work (report only)

Brian dropped the error sheet; the checking was done anyway so nothing
false reached the sheet. Checker: 11/11 pass, planted error (the
128-byte confusion) caught. Recomputed: seed bits, epsilon margin
s = 256, finite-key cost 2,619, extraction 320/H_min, BB84 limit
1 − 2h(0.11) ≈ 0, secret fraction at 8% ≈ 0.196, intercept-resend
QBER 25%, ML-DSA-87 and ML-KEM-768 sizes, category mapping.

Passes: ML-DSA-87 choice and sizes; seed wording; epsilon floor and its
corrected cost; the two epsilons (extractor 2^-32, finite-key 2^-128)
kept separate in the record; 8% abort against the 11% limit; AES-256-GCM
verified against NIST vectors in the completion pass; enrolment,
replay refusal and operator-chip logic tested both ways.

Findings reported, not silently fixed (Brian's ruling needed):

1. **Operator advisory AI signs with Ed25519** (RFC 8032), a classical
   elliptic-curve scheme Shor's algorithm breaks, while the lattice
   itself signs ML-DSA-87. The build note states both plainly, so it is
   an inconsistency to rule on, not a hidden error: for a quantum-proof
   claim end to end, operator approvals should also be ML-DSA-87 (or
   hybrid), or Ed25519 should be named a classical convenience layer.
2. **SE050 wording:** most of the record correctly says the SE050C2
   custodies the seed and performs no ML-DSA (the chip supports RSA and
   ECC). A few lines say "keypair derived on-device" beside the SE050,
   which reads as derivation inside the secure element. Derivation must
   happen on the STM32H753 (or a PQC-capable element), which means the
   seed or secret key exists in processor memory at signing time — the
   custody design should say so plainly.
3. **GCM nonce construction:** the transport derives the 12-byte nonce
   by hashing (source, sequence) and truncating. Sequence uniqueness
   makes reuse unlikely, but a truncated hash is not an injective
   encoding; a counter-style nonce built directly from source and
   sequence would guarantee uniqueness by construction.
4. **Enrolment fingerprint** is 16 hex digits (64 bits) for out-of-band
   comparison — below the 128-bit floor the rest of the design holds.
   Lengthening it is a one-line ruling.
5. **Seed entropy wording:** "256 bits, double the floor" is exact for
   length; a seed accepted at exactly 128 bits of proven min-entropy
   carries 128 bits of entropy, not 256. The extraction sizing
   (320/H_min) aims at full strength; the floor is a refusal line, and
   the sheet words it that way.

None of these moves a figure of record. Items 1–4 are design rulings
for Brian; item 5 is wording care, already handled on the sheet.
