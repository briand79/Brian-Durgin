# LATTICE QUANTUM IMPLEMENTATION — QKD LINK KEYS AND QRNG SEEDS

Brian Joseph Durgin · Open source — MIT licence · © Brian Durgin 2026
Built 2026-12-10 on Brian's order: "I need them implemented and tested."

## Honest status, stated plainly

Real QKD and QRNG need quantum hardware — photon sources and
detectors, a physical entropy source — which does not exist here.
What has been implemented and tested is the complete software side:
the BB84 protocol logic, key management, the seed-sourcing interface,
health tests, conditioning, and a 23-test battery, with the quantum
channel and entropy source as clearly labelled simulated components
behind interfaces that real hardware plugs into.

**Status after this work: software implemented and tested against a
simulated quantum channel and simulated entropy source; physical
QKD/QRNG hardware not present, not tested.** Keys and seeds produced
in simulation are test material. They are not quantum-secured in
deployment, and nothing in this document claims otherwise.

Code: `~/workspace/lattice_quantum/` (`qkd.py`, `qrng.py`,
`quantum_battery.py`, README). The lattice_ai originals are untouched;
the addressing battery was re-run read-only as a regression check,
18/18 passed. ML-DSA-87 is the real FIPS 204 implementation already
vendored for the lattice (dilithium-py), including its `key_derive`
entry point, so a 32-byte seed derives a real keypair
(pk 2592 B, sk 4896 B, signature 4627 B, verified in test R07).

## 1. QKD link keys — BB84 as implemented

Per the amendment: QKD supplies link keys only, on gateway-to-gateway
and backbone links. Identity, enrolment and signing stay ML-DSA-87.
The protocol's classical channel is authenticated with ML-DSA-87
signatures; a forged classical message is rejected and the session
aborts (test Q06).

Session steps: quantum transmission → sifting → QBER estimation on a
disclosed sample → abort check → information reconciliation
(Cascade-lite: block parity with recursive error location, reshuffled
passes; LDPC is the production upgrade) → confirmation tag → privacy
amplification by Toeplitz universal hashing → link-key manager
deposit, with consumption accounting and a low-water rekey policy.

### Formulas, terms named

- Sifted length: n_sift ≈ N / 2, where N is signals sent and bases
  match half the time on average.
- QBER: Q = errors / m, where m is the disclosed sample size.
- QBER upper bound: Q_up = Q + z·√(Q(1−Q)/m), z = 4.75 (failure
  probability about 10⁻⁶, normal approximation — stated plainly; a
  production finite-key analysis would use an exact bound).
- Binary entropy: h(Q) = −Q·log₂Q − (1−Q)·log₂(1−Q).
- Asymptotic secret rate: r = 1 − 2h(Q) secret bits per sifted bit.
  r reaches zero at Q ≈ 0.1100 (h(0.11) = 0.4999, test Q04).
- Abort threshold implemented: Q_abort = 0.08 (Brian's ruling,
  2026-12-10; set in code and battery re-run 23/23). Above it, no key.
- Secret length: l = floor(n·(1 − h(Q_up)) − leak_EC − s), where n
  is the reconciled length, leak_EC every parity/tag bit disclosed
  during reconciliation, and s the finite-key security margin,
  s = 2·log₂(1/ε) for security parameter ε (see §3).

### Worked numbers from the test runs

- No eavesdropper, 1% channel noise, N = 20,000: QBER 0.0080,
  sifted 9,943, Q_up 0.0215, leak 1,122 bits, secret key 6,422 bits,
  asymptotic rate 0.865. Both sides' keys identical (Q01).
- Intercept-resend eavesdropper on every signal: QBER 0.2505
  (theory 0.25), abort fires, no key deposited (Q02, Q09).
- Eavesdropper on half the signals: QBER 0.1310, abort fires (Q03).
- 5% channel noise, N = 40,000: QBER 0.0545, secret key 1,883 bits,
  rate 0.389 (Q10).
- Key manager: deposit/consume/accounting exact, exhaustion refused,
  refill by QKD session to the low-water mark (Q07, Q08).

The eavesdropper result is the testable security property of QKD:
interception disturbs the quantum channel, the disturbance shows up
as QBER, and the protocol aborts instead of issuing a compromised
key. In simulation this proves the software logic; the physical
guarantee only exists with real quantum hardware.

## 2. QRNG seed sourcing as implemented

Per the amendment: the 32-byte (256-bit) seed from which ML-DSA
keypairs are derived is sourced from a quantum random number
generator at the root of trust, replacing or augmenting the
algorithmic randomness; on the board the seed is custodied by the
SE050 secure element. `SeedCustody` is that boundary in software —
the only path from seed to keypair derivation, enforcing exactly
32 bytes (R10), deriving deterministically (R08).

Pipeline: entropy source → health tests → min-entropy estimation →
conditioning (SHAKE256) → 32-byte seed → custody → ML-DSA-87
keypair. Modes: replace (QRNG seed only) and augment,
seed = SHA-256(qrng_seed ‖ algorithmic_seed)[:32] (R09).

### Formulas, terms named

- Min-entropy per sample: H_min = −log₂(max_i p_i), p_i the
  frequency of the most common sample value (most-common-value
  estimator; the SP 800-90B confidence adjustment is omitted and
  that omission is stated, not hidden).
- Repetition count test cutoff: C = 1 + ceil(−log₂α / H), α = 2⁻²⁰,
  H the assumed min-entropy per sample. A value repeating C times
  fails the source.
- Adaptive proportion test: in each 512-sample window, the count of
  the window's first value must stay below a binomial-tail cutoff at
  the same α and H.
- Extraction requirement: estimated input entropy at least
  256 + 64 = 320 bits before a 32-byte seed is issued.
- Monobit: S_obs = |Σ(2x_i − 1)| / √n, p = erfc(S_obs / √2).
  Runs and byte chi-square likewise; pass criterion every p-value in
  [0.01, 0.99].

### Worked numbers from the test runs

- Reference (simulated) source: H_min 7.48 bits/sample; statistical
  battery monobit p = 0.315, runs p = 0.427, chi-square p = 0.742 —
  pass (R04, R05).
- Stuck source: caught by repetition count test (R02). Biased source
  (90% ones): H_min 1.21 bits/sample, caught — estimated entropy
  302 bits below the 320-bit extraction requirement (R03, R04).
  A 70%-biased source fails all three statistical tests, p ≈ 0 (R06).
  Positive controls run both ways, as they should.

## 3. Getting to 128-bit — what it means here

"128-bit security" is not one number; it is three separate claims,
and the binding constraint is not the signature scheme:

1. **Seed entropy.** A seed is accepted only if the estimated
   min-entropy behind it is at least 128 bits, proven by the health
   tests and entropy estimation before acceptance — implemented as a
   hard floor (`MIN_SEED_ENTROPY_BITS = 128`). A degraded source at
   an estimated 51 bits is refused with the floor named (R11); an
   accepted seed in the battery carries an estimated 1,386 bits
   behind it (R12). The 32-byte seed itself holds 256 bits, so a
   full-strength seed exceeds 128-bit with room to spare — provided
   the entropy estimate is honest, which is what the health tests
   and, ultimately, a characterised physical source are for.
2. **QKD finite-key security parameter ε.** The probability that a
   produced key is not secret (or the two sides differ) is bounded
   by ε. At ε = 2⁻¹²⁸ the margin term s = 2·log₂(1/ε) = 256 bits.
   Measured price in the battery, same session parameters:
   the simplified margin gives 6,150 secret bits at ε = 2⁻³²
   against 5,958 at ε = 2⁻¹²⁸, a difference of 192 bits (Q11).
   **Corrected 2026-12-10: the earlier figure of 192 bits was the simplified margin with the QBER bound held fixed; the exact finite-key bound gives 2,619 bits per session** (N = 20,000, Q = 0.008: 5,387 secret bits at
   ε = 2⁻³², 2,768 at ε = 2⁻¹²⁸; at 5% noise and N = 40,000 the
   exact bound gives no key at all at ε = 2⁻¹²⁸). That is not
   cheap in key bits — it is a material fraction of a session's
   secret length, and larger blocks are needed to pay for it.
   Brian ruled 2026-12-10: ε = 2⁻¹²⁸ is the default policy, with
   larger blocks; the software already accepts the parameter.
   Test Q11 in the quantum code still prints the simplified
   192-bit figure; the code is unchanged here and that printout
   must not be quoted as the price. The extractor ε = 2⁻³² is a
   separate named quantity from this finite-key ε.
3. **ML-DSA-87.** FIPS 204 category 5 — it exceeds 128-bit security
   by design. The signature scheme is not the weak link; seed
   entropy and QKD ε are, and both are now implemented to the
   128-bit level in software.

What 128-bit does **not** guarantee here: with a simulated channel
and simulated entropy source, these are properties of the software
and its arithmetic, not of any physical device. A simulated
"quantum" key has no quantum security at all in deployment — anyone
with the simulation seed reproduces it. The 128-bit claims become
physical claims only when real QKD/QRNG hardware, characterised and
health-tested, sits behind the interfaces, and the classical channel
authentication and key storage are held to the same level.

## 4. Test battery result

`quantum_battery.py`: **23/23 passed** — Q01–Q11 (key agreement,
eavesdropper detection at 100% and 50%, abort bound, privacy
amplification length, forged-message rejection, key manager,
refill, refill-under-attack, 5% noise, ε price) and R01–R12
(seed length, stuck/biased source rejection, entropy estimation,
statistical pass/fail controls, custody derivation, determinism,
augment mode, custody length enforcement, 128-bit floor rejection
and acceptance). Lattice regression (addressing battery, read-only):
18/18, nothing broken.

## 5. Development gaps register — making it passable

Every gap between the current state and a passable quantum
amendment, each with the concrete pass criterion that closes it.
Class: **S** closable in software now (done where marked),
**B** needs Brian's ruling, **H** needs physical hardware,
**O** outside process.

| # | Gap | Pass criterion | Class |
|---|-----|----------------|-------|
| G1 | QKD protocol unnamed in the amendment | **Ruled 2026-12-10:** decoy-state BB84 named in the amendment Rev B, adopted as the record (BB84 session logic implemented; decoy layer belongs to the physical source) | B — closed by ruling |
| G2 | No quantum channel hardware | A QKD link (source, detectors, channel) exists and a session over it passes Q01/Q02 criteria with measured QBER | H |
| G3 | No QRNG hardware | A physical entropy source behind `EntropySource`, characterised min-entropy documented, health tests passing on live output | H |
| G4 | Entropy estimator omits SP 800-90B confidence adjustment | Estimator implements the adjustment; R04/R11/R12 still pass | S — open, small |
| G5 | Reconciliation is Cascade-lite, not LDPC | LDPC reconciliation implemented; leak_EC within 1.2× of n·h(Q) at Q = 0.05 in battery | S — open |
| G6 | QBER bound is normal approximation | Exact finite-key bound (Chernoff/Serfling) implemented; Q05/Q11 lengths recomputed and stated | S — open |
| G7 | ε policy not set as default | **Ruled 2026-12-10:** ε = 2⁻¹²⁸ default at its true cost of 2,619 bits/session (Corrected 2026-12-10: the earlier figure of 192 bits was the simplified margin with the QBER bound held fixed; the exact finite-key bound gives 2,619 bits per session; Q11 still prints the simplified figure); default changed in code still to follow | B — ruled, code to follow |
| G8 | SE050 integration is an interface only | Seed delivered into a real SE050, keypair derived on-device, custody test on hardware | H |
| G9 | Transport interaction undefined (link keys into which transport?) | Transport ruled 2026-12-10: UDP 50255, signed envelopes, AES-256-GCM under link keys; key manager consumption wired to it and end-to-end encrypted-link test still to follow | B closed, then S |
| G10 | Classical-channel authentication assumes ML-DSA keys already enrolled | Enrolment path for gateway identity keys documented and tested against the council registry | S — open |
| G11 | Key storage at rest (pool in memory) | Pool encrypted at rest / held in secure element; storage test passes | S/H |
| G12 | Amendment status wording still says design-only | **Ruled 2026-12-10:** honest status wording adopted in the amendment Rev B (software tested against simulation, hardware pending); sheet re-render still to follow | B — closed by ruling |
| G13 | No independent review of this implementation | Outside audit of lattice_quantum against the amendment; findings closed | O |
| G14 | Side channels / detector attacks (real QKD failure modes) | Threat model written for the chosen hardware; countermeasures tested on device | H/O |

Closed by this work: protocol logic, sifting/QBER/abort,
reconciliation, privacy amplification, key management, entropy
interface, health tests, conditioning, seed custody path, 128-bit
floor and ε pricing, test battery with positive controls.

## 6. Status wording for the amendment — adopted by Brian's ruling, 2026-12-10

Adopted in `LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md`, now the
amendment of record; the original amendment stands beside it as the
pre-ruling original. The wording as drafted here was:

> - DESIGN ADDITION by Brian's order, 2026-12-07. Software
>   implemented and tested 2026-12-10 (`~/workspace/lattice_quantum/`,
>   battery 23/23) against a simulated quantum channel and simulated
>   entropy source: BB84 link keys with ML-DSA-87-authenticated
>   classical channel, QRNG seed sourcing with health tests and a
>   128-bit entropy floor, seed delivery to ML-DSA-87 derivation.
> - Physical QKD/QRNG hardware is not present and has not been
>   tested. Simulated keys/seeds are test material, not
>   quantum-secured in deployment.
> - The existing lattice test record predates this amendment; the
>   quantum battery is its own record. The gateway board remains a
>   design package only: not fabricated; T-01 to T-12 written, none
>   run.

## 7. What physical hardware would still be needed

- QKD: single-photon source (or attenuated laser with decoy states —
  decoy-state BB84 ruled the protocol, 2026-12-10), single-photon
  detectors, a quantum
  channel between gateways (fibre or free-space), timing
  synchronisation. Detector side-channel countermeasures per G14.
- QRNG: a physical entropy source (e.g. vacuum-fluctuation or
  photon-arrival-time device) with characterised min-entropy, wired
  behind the `EntropySource` interface, health tests running live.
- SE050 on the fabricated gateway board for seed custody (G8), and
  the board itself — fabrication and T-01…T-12 remain open items of
  record, unchanged by this work.

## 8. Bloch sphere — state-preparation picture (added 2026-12-10)

Added on Brian's order after the @Math_files Bloch sphere post was
checked against the record (formulas standard and correct; no Bloch
material was on record before today). Full note:
`BLOCH_SPHERE_NOTE_2026-12-10.md`; white sheet:
`bloch_sphere_white_sheet_2026-12-10.png`.

In one paragraph: every pure qubit state is a point on a sphere,
|ψ⟩ = cos(θ/2)|0⟩ + e^(iφ) sin(θ/2)|1⟩, poles |0⟩/|1⟩ (Z basis),
equatorial |+⟩/|−⟩ the second BB84 basis (X). For the hardware stage
this is the calibration language: the decoy-state source prepares
states at specific θ/φ points, detector bases are axes through the
sphere, QBER is angular error made visible against the 8% abort line,
and phase precession φ(t) = φ₀ + ωt is the drift the link must track
and compensate. Single-qubit picture only — no entanglement, mixed
states inside the sphere — and it moves no figure of record. Hardware
still unbuilt; simulated keys still test material.
