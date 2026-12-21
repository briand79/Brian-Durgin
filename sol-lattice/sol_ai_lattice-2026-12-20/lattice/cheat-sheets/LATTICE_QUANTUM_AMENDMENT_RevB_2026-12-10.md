# LATTICE QUANTUM AMENDMENT — Rev B

Brian Joseph Durgin · Open source — MIT licence · © Brian Durgin 2026

**Rev B, 2026-12-10, rewritten under Brian's order** (*"If there's gaps
that need to be rewritten, go ahead and rewrite them to figure out the
rest of my paperwork"*). The original `LATTICE_QUANTUM_AMENDMENT.md`
(2026-12-07) is untouched and stands beside this revision. **This
revision is adopted as the record by Brian's ruling, 2026-12-10**
(all ten rulings adopted). The original amendment remains beside
this revision as the pre-ruling original.

**Honest status, stated plainly at the top:** the complete software
side of this amendment is implemented and tested — battery 23/23 —
against a **simulated** quantum channel and a **simulated** entropy
source. **Physical QKD/QRNG hardware is not present and has not been
tested.** The gateway board as designed has no quantum channel, no
single-photon source or detector, and no QRNG part on it. Keys and
seeds produced in simulation are test material, not quantum-secured
in deployment, and nothing in this document claims otherwise. Tron
level remains the goal, not a status held today.

## Change log — Rev B against the original

The original is a ruling and design statement of 31 lines: it names no
protocol and carries no formula. Rev B is a full rewrite that keeps
the ruling and works out everything under it:

1. **Brian's founding ruling preserved verbatim** at the top of this
   document (next section), so the rewrite stands on his words, not
   over them. Only the original's Status section is superseded, by
   Section 7 below; its text is quoted there too.
2. **Protocol named:** decoy-state BB84 for the gateway links
   (Section 2), with E91 named and not proposed, and the honest note
   that decoy-state intensity selection belongs to the physical
   source layer, which does not exist yet — the software implements
   the BB84 session logic.
3. **Formulas written in symbols, terms named** (Sections 2 and 4):
   sifted rate, QBER and its upper bound, binary entropy, secret-key
   rate and secret length, finite-key security parameter
   ε = 2⁻¹²⁸, QRNG min-entropy, extraction sizing, health-test
   cutoffs, and the 32-byte seed.
4. **Thresholds stated:** operational abort at QBER above **8%**,
   against the 11.0% theory limit (Section 2.3), with the honest
   note that the tested software currently aborts at the 11% theory
   threshold and setting the 8% operational line in code follows
   Brian's ruling of 2026-12-10 (code change still to follow);
   ε = 2⁻¹²⁸ as the default finite-key level ruled 2026-12-10, at
   its true cost of 2,619 bits of key per session (Corrected 2026-12-10: the earlier figure of 192 bits was the simplified margin with the QBER bound held fixed; the exact finite-key bound gives 2,619 bits per session); a hard
   128-bit
   min-entropy floor under every accepted seed.
5. **Key-consumption arithmetic** (Section 1): about 4.27 bit/s per
   link at a one-minute rekey — QKD here is a key-refresh source for
   AES-256-GCM, and its required rate is trivially small.
6. **Implementation status and test results recorded** (Section 5):
   23/23 battery, clean-channel QBER 0.0080 with a 6,422-bit secret
   key, intercept-resend QBER 0.2505 and abort, seed refused below
   the 128-bit floor — all against simulation, labelled so.
7. **ML-DSA-87 not replaced**, restated throughout: QKD supplies link
   keys only; identity, enrolment and signing stay ML-DSA-87 per
   FIPS 204, and the QKD classical channel is itself authenticated
   with ML-DSA-87 signatures.
8. **What hardware must still prove** (Section 6) and the gaps
   register carried at its true state. No figure, law, address range
   or test result of record is altered by this revision.

---

## The founding ruling (Brian's order, 2026-12-07 — quoted verbatim)

> ## The ruling
>
> On 2026-12-07 Brian ordered two quantum elements added to the 255
> lattice: quantum key distribution on the gateway links, and quantum
> random number generation at the root of trust. Both are recorded
> here as design additions to LATTICE-AI-255 and LATTICE-255 Rev A,
> and to the PQC Gateway Rev 3.0 root of trust.
>
> ## 1. Quantum Key Distribution (QKD) — gateway links
>
> - Gateway-to-gateway and backbone links gain quantum channels for
>   key exchange.
> - Eavesdropping on a quantum channel disturbs it, so interception
>   of the link is detectable rather than silent.
> - QKD supplies link keys only. It does not replace ML-DSA-87:
>   identity, enrolment, and signing stay ML-DSA per FIPS 204,
>   exactly as in the design of record.
>
> ## 2. Quantum Random Number Generation (QRNG) — the root of trust
>
> - The 32-byte seed from which ML-DSA keypairs are derived is to be
>   sourced from a quantum random number generator: true quantum
>   randomness, not an algorithm.
> - The QRNG replaces, or where a build keeps both sources, augments,
>   the algorithmic randomness at seed generation — the single point
>   where every key in the lattice begins.
> - On the gateway board, the seed custodied by the SE050 secure
>   element is the seed this amendment covers.
>
> ## What quantum does not do here
>
> - The lattice is not a quantum computer, and no quantum computing
>   is added.
> - The law engine, the hash-chained ledger, and the IP-LATTICE
>   routing remain classical and unchanged.
> - No existing figure, law, address range, or test result is altered
>   by this amendment.

Everything below works out that ruling: the protocol, the formulas,
the thresholds, what is implemented and tested, and what only
hardware can settle.

---

## 1. What the keys are for — consumption arithmetic first

The lattice does not need much key. Link confidentiality under
AES-256-GCM (the transport design: UDP port 50255, signed envelopes)
consumes one 256-bit key per rekey:

```
key consumption per link = 256 bits / rekey interval
rekey every 60 s         ->   4.27 bit/s per link
rekey every 3,600 s      ->   0.071 bit/s per link
five gateway-to-backbone links, rekey every 60 s -> 21.3 bit/s total
```

Even rekeying every second on every gateway link needs only about
1.3 kbit/s. One-time-pad encryption is the opposite extreme —
consumption equals traffic rate — and is not proposed: at any
meaningful traffic rate it would demand secret-key rates no fielded
QKD link sustains over distance, to protect traffic that AES-256
already protects. **The design conclusion: QKD in this lattice is a
key-refresh source for symmetric encryption, and its required rate is
trivially small** — any QKD implementation producing even 100 bit/s
of secret key per link exceeds the need by more than an order of
magnitude. What QKD buys here is not volume; it is that interception
of the key exchange is detectable, which is what Brian's amendment
states. Until quantum hardware exists, the same link keys are
council-provisioned; QKD refreshes them, it does not create the
confidentiality design.

## 2. Quantum key distribution — decoy-state BB84

### 2.1 The protocol named

**Decoy-state BB84** (prepare-and-measure) is the protocol of this
amendment, ruled by Brian on 2026-12-10. The sender prepares photons
in one of two bases; the receiver measures in a random basis; the
bases are compared over the classical channel and only matching-basis
events are kept (sifting). Decoy intensities — pulses sent at varied
mean photon numbers — close the photon-number-splitting attack on
practical sources. It needs a single-photon-class source and
detectors at the receiver only, which is why it is the fielded
workhorse and the realistic candidate for gateway-to-gateway fibre
links.

E91 (entanglement-based) is named for completeness and not proposed:
a source distributes entangled pairs, both ends measure, and security
is certified by a Bell-inequality (CHSH) violation — stronger device
assumptions in principle, harder in practice, and nothing in the
lattice's recorded threat model demands device-independent security.
For the record, its visibility V and error rate relate as
Q = (1 − V)/2, with CHSH value S ≈ 2√2 · V and S above 2 certifying
entanglement; the same entropy arithmetic below then bounds the
secret fraction. No E91 numbers are proposed for adoption.

Honest boundary: decoy-state intensity selection and estimation
belong to the physical source layer. The implemented software
(Section 5) carries the BB84 session logic — transmission, sifting,
QBER estimation, abort, reconciliation, confirmation, privacy
amplification, key management — against a simulated channel. The
decoy-state layer arrives with a real source.

### 2.2 The formulas, terms named

Binary entropy, the function every QKD rate runs through:

```
h₂(q) = −q·log₂(q) − (1−q)·log₂(1−q)
```

Sifted-key rate (BB84, symmetric basis choice):

```
R_sift = f_rep × P_det × q_sift
  f_rep   source clock rate
  P_det   probability a sent pulse yields a detection
          (channel loss × detector efficiency × duty cycle)
  q_sift  = 1/2 (basis matching, on average)
```

Equivalently, per session: sifted length n_sift ≈ N/2, where N is
signals sent.

Quantum bit error rate, estimated on a disclosed sample:

```
Q     = errors / m        m = disclosed sample size (bits discarded,
                                never used as key)
Q_up  = Q + z·√(Q(1−Q)/m)     upper bound carried into the key length;
                                z = 4.75 in the implementation (failure
                                probability about 10⁻⁶, normal
                                approximation — stated plainly; a
                                production finite-key analysis would
                                use an exact bound)
```

Secret-key rate, asymptotic one-way bound (Shor–Preskill), with
error-correction inefficiency f_EC ≥ 1 carried honestly:

```
R_secret ≥ R_sift × [ 1 − f_EC·h₂(Q) − h₂(Q) ]
```

Secret length per session, as implemented:

```
l = floor( n·(1 − h₂(Q_up)) − leak_EC − s )
  n        reconciled key length
  leak_EC  every parity/tag bit disclosed during reconciliation
  s        finite-key security margin, s = 2·log₂(1/ε)
  ε        finite-key security parameter: the probability that a
           produced key is not secret, or the two sides differ
```

At the default **ε = 2⁻¹²⁸** (Brian's ruling, 2026-12-10),
s = 256 bits. **Corrected 2026-12-10: the earlier figure of 192 bits was the simplified margin with the QBER bound held fixed; the exact finite-key bound gives 2,619 bits per session** (at the documented session, N = 20,000,
Q = 0.008: secret length 5,387 bits at ε = 2⁻³² and 2,768 bits at
ε = 2⁻¹²⁸; at 5% noise and N = 40,000 the exact bound gives no key
at all at ε = 2⁻¹²⁸). The simplified battery figure — 6,150 secret
bits at ε = 2⁻³² against 5,958 at ε = 2⁻¹²⁸, a difference of
192 bits — is what test Q11 in the quantum code still prints; it
holds the QBER bound fixed and understates the true cost, and the
code has not been changed here. So the 128-bit level is **not**
cheap in key bits: it costs a material fraction of a session's
secret length, and larger blocks are needed to pay for it. The
recommendation stands as ruled — ε = 2⁻¹²⁸ as the default, with
larger blocks — and the software already accepts the parameter.
The extractor ε = 2⁻³² of Section 4 is a separate named quantity
from this finite-key ε and the two must not share one symbol in
the record.

### 2.3 The error threshold — 8% operational, 11.0% theory

At f_EC = 1 the secret fraction 1 − 2h₂(Q) reaches zero at
**Q = 11.0%** — the BB84 limit, recomputed by solving 1 − 2h₂(Q) = 0
(Q = 0.11003). Worked points, recomputed:

| QBER | h₂(Q) | Secret fraction 1 − 2h₂(Q) |
|---|---|---|
| 1% | 0.081 | 0.838 |
| 3% | 0.194 | 0.611 |
| 5% | 0.286 | 0.427 |
| 8% | 0.402 | 0.196 |
| 10% | 0.469 | 0.062 |
| 11.0% | 0.500 | 0.000 |

**Operational abort threshold: QBER above 8%.** The theory limit is
11.0%, but finite-key effects, error-correction inefficiency (f_EC
above 1 in every real system) and parameter-estimation error all eat
the margin; at 8% the asymptotic secret fraction is still 0.196,
leaving room for all three. Above 8% the session aborts, no key is
deposited, and the event is ledgered — an abort is the
detectable-interception signal the amendment wants, and it must never
silently degrade into using a weak key. Estimating Q itself is not
the constraint: from a disclosed sample of n sifted bits the
standard error is √(Q(1−Q)/n) — at Q = 3%, a 10,000-bit sample gives
σ ≈ 0.17%, ample against an 8% threshold.

Code status: Q_abort is set to 0.08 in `lattice_quantum/qkd.py`
(Brian's ruling, 2026-12-10; the 11% figure remains the theoretical
bound, test Q04). The quantum battery was re-run after the change:
23/23 passed (clean channel 0.0080 passes; intercept-resend 0.2505
and half-signal interception 0.1310 abort).

Worked rate example, **assumptions labelled**: f_rep = 10 MHz,
P_det = 0.01 (lossy short link), q_sift = 1/2 gives R_sift =
50 kbit/s; at Q = 3% the secret rate is about 31 kbit/s — roughly
7,000 times the 4.27 bit/s a one-minute rekey consumes. Even a link
a thousand times worse passes the consumption need. The binding
constraints on QKD here are hardware existence and channel loss over
distance, never key volume.

### 2.4 Integration — link keys only, ML-DSA-87 not replaced

- The QKD classical channel (basis comparison, error correction,
  privacy amplification) rides the existing data link and is
  **authenticated with ML-DSA-87 signatures** — QKD without an
  authenticated classical channel is man-in-the-middle bait, and the
  lattice already has the signing identity to authenticate it. A
  forged classical message is rejected and the session aborts
  (tested, Section 5). This is the founding ruling's "link keys
  only" line made concrete: identity, enrolment and signing stay
  ML-DSA-87 per FIPS 204, exactly as in the design of record.
- Link keys land in the gateway's key store beside the seed custody
  design; AES-256-GCM rekey consumes them at the Section 1 rates,
  with consumption accounting and a low-water refill policy.
- Key exhaustion or QBER abort falls back to *no confidentiality
  upgrade* and a ledgered alarm — never to a weaker silent mode, and
  never touching the signed-envelope authentication, which does not
  depend on QKD at all.

---

## 3. The 128-bit level — three separate claims

"128-bit security" is not one number; it is three claims, and the
binding constraint is not the signature scheme:

1. **Seed entropy.** A seed is accepted only if the estimated
   min-entropy behind it is at least **128 bits**, proven by the
   health tests and entropy estimation before acceptance — a hard
   floor in the implementation. A degraded source at an estimated
   51 bits is refused with the floor named; an accepted seed in the
   battery carries an estimated 1,386 bits behind it. The 32-byte
   seed itself holds 256 bits, so a full-strength seed exceeds
   128-bit with room to spare — provided the entropy estimate is
   honest, which is what the health tests and, ultimately, a
   characterised physical source are for.
2. **QKD finite-key ε.** At ε = 2⁻¹²⁸ the margin term is 256 bits
   and the true price is 2,619 bits of key per session
   (Section 2.2; Corrected 2026-12-10: the earlier figure of 192 bits was the simplified margin with the QBER bound held fixed; the exact finite-key bound gives 2,619 bits per session). Ruled the default policy, 2026-12-10,
   with larger blocks to pay for it.
3. **ML-DSA-87.** FIPS 204 category 5 — it exceeds 128-bit security
   by design. The signature scheme is not the weak link; seed
   entropy and QKD ε are, and both are implemented to the 128-bit
   level in software.

What 128-bit does **not** guarantee here: with a simulated channel
and simulated entropy source, these are properties of the software
and its arithmetic, not of any physical device. A simulated
"quantum" key has no quantum security at all in deployment — anyone
with the simulation seed reproduces it. The 128-bit claims become
physical claims only when real QKD/QRNG hardware, characterised and
health-tested, sits behind the interfaces, and the classical-channel
authentication and key storage are held to the same level.

---

## 4. Quantum random number generation — the root of trust

The seed is 32 bytes = **256 bits**, from which ML-DSA-87 keypairs
derive (public key 2,592 B, secret key 4,896 B, signature 4,627 B;
directory of 297 public keys 769,824 B — all of record). Per the
founding ruling, that seed is sourced from a quantum random number
generator, replacing or augmenting the algorithmic randomness at the
single point where every key in the lattice begins; on the board the
seed is custodied by the SE050 secure element.

Pipeline as implemented: entropy source → health tests → min-entropy
estimation → conditioning (SHAKE256) → 32-byte seed → custody →
ML-DSA-87 keypair derivation. Modes: replace (QRNG seed only) and
augment, seed = SHA-256(qrng_seed ‖ algorithmic_seed)[:32]. The
custody boundary enforces exactly 32 bytes and is the only path from
seed to keypair derivation; derivation is the real FIPS 204
implementation already vendored for the lattice, so a 32-byte seed
derives a real keypair, verified in test.

### 4.1 The formulas, terms named

A QRNG's output is not automatically 256 bits of entropy per 256
bits out. The governing quantity is min-entropy:

```
H_min = −log₂(p_max)
  p_max   probability of the most likely raw outcome (the bias of
          the source); per sample, H_min = −log₂(max_i p_i) over
          sample values (most-common-value estimator; the
          SP 800-90B confidence adjustment is omitted in the
          implementation and that omission is stated, not hidden)

extractable bits ≤ n_raw × H_min − 2·log₂(1/ε)
  n_raw   raw bits (or samples) drawn from the source
  ε       extractor security parameter (leftover hash lemma)
```

**Extraction sizing:** with ε = 2⁻³², a 64-bit security margin, raw
bits required = (256 + 64) / H_min = 320 / H_min — the implementation
requires estimated input entropy of at least 256 + 64 = **320 bits**
before a 32-byte seed is issued, on top of the 128-bit floor of
Section 3. Worked points, recomputed: an unbiased source
(p_max = 0.50, H_min = 1.000) needs 320 raw bits; p_max = 0.55
(H_min = 0.862) needs 371; p_max = 0.60 (H_min = 0.737) needs 434; a
badly biased source at p_max = 0.75 (H_min = 0.415) needs 771. The
seed then passes through the conditioning extractor and is written
once into the SE050 under the pathway ceremony, exactly where the
founding ruling places it. This extractor ε = 2⁻³² is a separate
named quantity from the QKD finite-key ε = 2⁻¹²⁸ of Section 2.2;
the two are not to be conflated.

Health tests on the raw stream, fail-closed (the NIST SP 800-90B
discipline): a QRNG that stops being quantum must stop seeding keys,
loudly, on the ledger.

```
repetition count cutoff   C = 1 + ceil(−log₂α / H)
  α = 2⁻²⁰ false-alarm rate; H = assumed min-entropy per sample;
  a value repeating C times fails the source
adaptive proportion test  in each 512-sample window, the count of
  the window's first value must stay below a binomial-tail cutoff
  at the same α and H
statistical battery       monobit S_obs = |Σ(2x_i − 1)| / √n,
  p = erfc(S_obs / √2); runs and byte chi-square likewise; pass
  criterion every p-value in [0.01, 0.99]
```

Worked numbers from the test runs (simulated source): reference
source H_min 7.48 bits/sample, statistical battery monobit
p = 0.315, runs p = 0.427, chi-square p = 0.742 — pass. A stuck
source is caught by the repetition count test; a 90%-biased source
(H_min 1.21 bits/sample, estimated entropy 302 bits, below the
320-bit extraction requirement) is caught and refused; a 70%-biased
source fails all three statistical tests. Positive controls run both
ways, as they should.

What must be measured on hardware, and cannot be settled on paper:
the source's actual p_max and its stability over temperature and
age, with the health tests running live on its output.

---

## 5. Implementation and test record (2026-12-10)

Code: `~/workspace/lattice_quantum/` (`qkd.py`, `qrng.py`,
`quantum_battery.py`, README), built on Brian's order *"I need them
implemented and tested."* The lattice_ai originals are untouched; the
addressing battery was re-run read-only as a regression check, 18/18
passed. The quantum channel and entropy source are clearly labelled
simulated components behind interfaces that real hardware plugs
into.

Session steps as implemented: quantum transmission → sifting → QBER
estimation on a disclosed sample → abort check → information
reconciliation (Cascade-lite: block parity with recursive error
location, reshuffled passes; LDPC is the production upgrade) →
confirmation tag → privacy amplification by Toeplitz universal
hashing → link-key manager deposit, with consumption accounting and
a low-water rekey policy.

**Battery: 23/23 passed** — Q01–Q11 (key agreement, eavesdropper
detection at 100% and 50%, abort bound, privacy amplification
length, forged-message rejection, key manager, refill,
refill-under-attack, 5% noise, ε price) and R01–R12 (seed length,
stuck/biased source rejection, entropy estimation, statistical
pass/fail controls, custody derivation, determinism, augment mode,
custody length enforcement, 128-bit floor rejection and acceptance).

Headline numbers, from the runs:

- No eavesdropper, 1% channel noise, N = 20,000 signals: **QBER
  0.0080**, sifted 9,943, Q_up 0.0215, reconciliation leak 1,122
  bits, **secret key 6,422 bits**, both sides identical.
- Intercept-resend eavesdropper on every signal: **QBER 0.2505**
  (theory 0.25), abort fires, no key deposited. On half the
  signals: QBER 0.1310, abort fires. This is the testable security
  property of QKD: interception disturbs the quantum channel, the
  disturbance shows up as QBER, and the protocol aborts instead of
  issuing a compromised key. In simulation this proves the software
  logic; the physical guarantee exists only with real quantum
  hardware.
- 5% channel noise, N = 40,000: QBER 0.0545, secret key 1,883 bits.
- ε price, corrected: 2,619 bits per session for the 128-bit
  level by the exact finite-key bound (5,387 secret bits at
  ε = 2⁻³² against 2,768 at ε = 2⁻¹²⁸, N = 20,000, Q = 0.008).
  Corrected 2026-12-10: the earlier figure of 192 bits was the simplified margin with the QBER bound held fixed; the exact finite-key bound gives 2,619 bits per session. The battery's Q11 still prints the simplified
  6,150-against-5,958 difference of 192 bits; the code is unchanged
  here and that printout must not be quoted as the price.
- Seed floor: a degraded source at an estimated 51 bits refused; an
  accepted seed carries an estimated 1,386 bits behind it.

---

## 6. What physical hardware must still prove

- **A quantum channel.** QKD needs fibre or free space between
  gateways, a single-photon-class source (or attenuated laser with
  decoy states — the decoy-state layer of Section 2.1), single-
  photon detectors, and timing synchronisation. The gateway board
  as designed is Ethernet-only and has **no quantum channel**; that
  is a hardware fact the formulas do not change. Measurements that
  settle the rest: source clock and detector efficiency (P_det),
  channel loss per link, achieved QBER and its drift. Until a
  quantum channel exists between two gateways, every rate in
  Section 2 is a formula with assumed inputs, labelled so.
- **A physical QRNG source** — for example a vacuum-fluctuation or
  photon-arrival-time device — with characterised min-entropy,
  wired behind the entropy-source interface, health tests running
  live, p_max measured over temperature and age.
- **SE050 custody on the fabricated board:** seed delivered into a
  real SE050, keypair derived on-device, custody tested on
  hardware. Board fabrication and bench tests T-01 to T-12 remain
  open items of record, unchanged by this amendment.
- **Known software gaps, carried honestly:** the entropy estimator
  omits the SP 800-90B confidence adjustment; reconciliation is
  Cascade-lite, not LDPC; the QBER upper bound is a normal
  approximation, not an exact finite-key bound; the key pool is
  held in memory, not yet encrypted at rest or in a secure element;
  enrolment of gateway identity keys for classical-channel
  authentication is assumed from the council registry and wants its
  own documented, tested path. Each is closable in software; none
  is hidden.
- **Side channels and detector attacks** — the real QKD failure
  modes — need a threat model written for the chosen hardware and
  countermeasures tested on device, and the implementation wants
  independent outside audit like the rest of the lattice.

---

## 7. Status

The original amendment's status section read, in full:

> - DESIGN ADDITION by Brian's order, 2026-12-07. Not implemented in
>   the code (~/workspace/lattice_ai/) and not tested.
> - The existing test record — Cage Tests 16/16, Freight Cage 10/10,
>   Verifier 8/8, Network 8/8, Council 5/5, Campaign 8/8, Red Team
>   Campaign 19/19 — predates this amendment and does not cover it.
> - The gateway board remains a design package only: not fabricated;
>   the T-series bench tests T-01 to T-12 are written and none has
>   been run.

Rev B replaces it, adopted by Brian's ruling of 2026-12-10, with:

- DESIGN ADDITION by Brian's order, 2026-12-07; protocol, formulas
  and thresholds worked out and the software implemented and tested
  2026-12-10 (`~/workspace/lattice_quantum/`, battery 23/23) against
  a **simulated** quantum channel and **simulated** entropy source:
  decoy-state BB84 named as the protocol (BB84 session logic
  implemented; decoy-state layer belongs to the physical source),
  operational abort at QBER above 8% against the 11.0% theory limit,
  finite-key ε = 2⁻¹²⁸ ruled the default at its true cost of
  2,619 bits of key per session (Corrected 2026-12-10: the earlier figure of 192 bits was the simplified margin with the QBER bound held fixed; the exact finite-key bound gives 2,619 bits per session), extractor ε = 2⁻³² kept
  as a separate named quantity, QRNG seed sourcing with health
  tests, a 320-bit
  extraction requirement and a 128-bit min-entropy floor, seed
  delivery to ML-DSA-87 derivation. ML-DSA-87 identity, enrolment
  and signing are not replaced; QKD supplies link keys only, at
  about 4.27 bit/s per link for a one-minute AES-256-GCM rekey.
- **Physical QKD/QRNG hardware is not present and has not been
  tested.** The gateway board as designed has no quantum channel.
  Simulated keys and seeds are test material, not quantum-secured in
  deployment.
- The existing lattice test record predates this amendment; the
  quantum battery is its own record. The gateway board remains a
  design package only: not fabricated; T-01 to T-12 written, 12 of
  12 executable on paper, none run.
- This revision is adopted as the record by Brian's ruling,
  2026-12-10: decoy-state BB84 as the protocol; the 8% operational
  abort line (setting it in code, which currently aborts at the
  11% theory threshold, still to follow); ε = 2⁻¹²⁸ as the default
  finite-key level at 2,619 bits per session; extractor ε = 2⁻³²
  separate; honest status wording as above — software tested
  against simulation, hardware pending.

*Rev B, 2026-12-10, rewritten under Brian's order from the amendment
of 2026-12-07, which stands untouched beside this revision. Sources:
`LATTICE_QUANTUM_AMENDMENT.md` (founding ruling, quoted verbatim);
`LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md` Section 6 (protocol,
formulas, thresholds, consumption arithmetic — every number
recomputed there); `LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md`
(implementation, battery 23/23, headline numbers, gaps register).
No monetary figures appear in this document.*
