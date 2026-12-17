# THE LATTICE ADVISORY AI — BUILD NOTE

**Built 2026-12-11 on Brian Durgin's order:** "Let's start on it now."
Package: `~/workspace/lattice_advisory/` — open source, MIT, Python 3
and numpy only. Nothing posted; Brian posts his own work.

## Brian's rulings, applied as given

1. **Operator-only read and write.** "I only want a read and write for
   the operator." Data, models, flags and configuration sit in a store
   that answers only to the one enrolled operator identity, every
   request signed with Ed25519 (RFC 8032, implemented in the package,
   verified against the RFC test vector). Non-operator read refused,
   non-operator write refused, unsigned refused, replayed refused,
   second enrolment refused — all tested.
2. **Its own AI system, apart from all other AI systems.** No external
   AI service, model or API; no network code; runs entirely on the
   operator's own hardware.

   | | This system | General external AI systems |
   |---|---|---|
   | Where it runs | Operator's own hardware | Provider's cloud |
   | Who can read/write | Enrolled operator only, signed | Provider and account holders |
   | What it can decide | Nothing; it proposes | Varies; often acts |
   | Data leaving the site | None | By design |
   | Model | Small, operator-owned, readable | Large, opaque, rented |

3. **Security by proposal, operator final permission.** The AI drafts
   firewall rule sets (default-deny, enrolled subnets, UDP 50255),
   Wi-Fi configurations, patch proposals (what, why, risk, rollback)
   and hardening checklists. State machine PROPOSED → OPERATOR
   APPROVED/REJECTED → APPLIED by operator action. No proposal reaches
   APPLIED without the operator's approval signature over its exact
   hash; tampering after approval voids the signature; the code has no
   apply path at all. **It does not create a virus**: no offensive
   capability of any kind exists in any interface, tested as absent.
4. **Wi-Fi included.** WPA3-Enterprise with 802.1X/EAP-TLS (WPA3-SAE
   only where enterprise is impossible, no transition mode), PMF
   (802.11w) required, WPS disabled, WPA/TKIP/WEP disabled, client
   isolation, per-device certificates tied to enrolment, rogue-AP
   detection that flags to the operator and never attacks.
5. **Encryption at and above the 128-bit floor.** AES-256-GCM is a
   256-bit key, which exceeds a 128-bit floor; security level
   epsilon = 2^-128; seed 32 bytes (256 bits) with at least 128-bit
   proven min-entropy; ML-DSA-87 signatures. 128 bits is the minimum
   everywhere; there is no downgrade path, and the floor check refuses
   below-floor configuration in tests.
6. **Quantum level, honestly.** The layer is specified against the
   quantum design of record: QKD link keys (decoy-state BB84, 8% QBER
   abort, epsilon = 2^-128 at 2,619 bits per session), QRNG-sourced
   seed, ML-DSA-87 signing unchanged. That quantum software is
   implemented and tested against a **simulated** quantum channel and
   source. **Physical QKD/QRNG hardware is not built, and Brian's
   quantum nine level is not reached.** Not claimed otherwise.
7. **Tron level is the goal, not held today.** Built here where paper
   and software can reach: operator-only access, signed proposals, the
   advisory boundary, this coverage map. Still unmet: gateway board
   fabrication with T-01…T-12 passed on hardware; deployment across
   the 24 regions; physical quantum hardware; legal authority
   recognised; independent outside audit passed.

## The five energy-maths pieces (note of record, 2026-12-10)

| Piece | Formula | Serves | Never |
|---|---|---|---|
| Hopfield energy | E = −½Σwᵢⱼsᵢsⱼ − Σbᵢsᵢ | Monitoring pattern recognition, gap to next-best reported | Command, law decisions |
| Boltzmann score | P = exp(−E/T)/Z | Monitoring anomaly flagging | Enrolment, keys, quorum |
| Contrastive learning | Δw = rate×(⟨xᵢxⱼ⟩_data − ⟨xᵢxⱼ⟩_dream); InfoNCE implemented | Offline Science training on approved data | Live self-training on field traffic |
| Diffusion score | score = ∇log p(x); x_clean = x + σ²·score | Sensor denoising, raw kept untouched | Rewriting the record |
| Muon optimizer | W ← W − rate·orthogonalise(momentum) | Bench training only | Anywhere in the running lattice |

Advisory boundary, hard in code: outputs are flags, scores and
suggestions in a frozen report with no order field; an AST
import/interface audit proves no module imports or calls law, quorum,
keys, ledger, enrolment, all-stop, network or external-AI interfaces.

## Test results — both-ways controls, exact counts

**Advisory battery: 56/56 passed** (`python3 -m lattice_advisory.battery`).

- Hopfield: corrupted pattern recalled exactly; energy −6.950 →
  −20.350, never rising; exact pattern unflagged.
- Boltzmann: injected anomaly flagged (energy 130.1 vs threshold 7.0);
  clean data 4/200 flagged at the 99th-percentile threshold, as
  calibrated.
- Contrastive: InfoNCE loss 14.170 → 0.174; matched similarity 0.950
  vs mismatched −0.014.
- Diffusion: SNR 3.42 dB → 4.85 dB on a synthetic noisy sine; raw
  array byte-identical afterwards.
- Muon: update singular values 1.000–1.000 (square and rectangular);
  bench-only flag set.
- Boundary: audit clean; report carries no actuation field.
- Operator-only: operator read/write succeed in all four sections;
  non-operator, unsigned and replayed requests refused.
- Proposals: unapproved cannot be applied; unsigned and non-operator
  approvals refused; operator approval then operator-applied record
  succeeds; rejection final; tamper voids approval; no offensive
  interface names.
- Floor: AES-256 passes; 64-bit configurations refused; quantum and
  Tron honesty statements present in code.

- Operator chip: approval without chip refused, wrong PIN refused,
  chip + PIN succeeds, no key-export interface, revoked chip cannot
  sign and is refused by the registry, spare chip stays active and
  writes with possession and PIN.
- Red team against this layer: **22/22 attacks refused** (apply
  without approval, self-approval, non-operator read/write, revoked
  chip, leak path, replay/forgery, downgrade, offensive output);
  legitimate operator path still works. Extends the existing red team
  (Acts 17-36; campaign 19/19; 2,850 proposals, 0 disagreements),
  referenced, not redone.

**No regression in the lattice core** (untouched by this build):
addressing 18/18, node 11/11, freight 10/10, Cage battery 16/16.

## Security coverage map — current practice, honestly marked

A coverage map of the security the planet has right now, not a claim
of certification. Standards checked against open sources 2026-12-11:
NIST CSF 2.0 (Feb 2024); SP 800-53 Rev. 5, release 5.2.0 (Aug 2025);
SP 800-207 zero trust (2020); CIS Controls v8.1; FIPS 203/204/205
ML-KEM/ML-DSA/SLH-DSA (Aug 2024); TLS 1.3 (RFC 8446); WPA3 with PMF
required.

| Control | Status |
|---|---|
| NIST CSF 2.0 / SP 800-53 families | Proposal-only: coverage mapped here; no certification claimed |
| CIS Controls v8.1 | Proposal-only: hardening checklists draft against it |
| Zero trust (SP 800-207) | Already in lattice record in substance: enrolled identity, signed orders, least privilege; named here |
| TLS 1.3 (RFC 8446) | Proposal-only where TLS is used; lattice transport is signed UDP envelopes of record |
| AES-256-GCM | Already in lattice record |
| ML-DSA-87 (FIPS 204) signatures | Already in lattice record |
| ML-KEM (FIPS 203) hybrid key establishment | Proposal-only for TLS use; QKD link keys are the design of record on gateway links |
| FIDO2/WebAuthn | Proposal-only for operator sign-in; operator signature gate added by this build |
| TPM / secure element | Already in lattice record: SE050C2 in the gateway design |
| Secure boot / measured boot | Proposal-only: gateway hardware not yet fabricated |
| SBOM + signed updates | Added by this build as proposal requirements; signed update path already in lattice record |
| Firewall, default-deny allow-list | Added by this build as drafted proposals, operator-approved |
| Wi-Fi WPA3/802.1X-EAP-TLS/PMF/rogue-AP detection | Added by this build as drafted proposals |
| IDS/IPS concepts | Added by this build in advisory form: anomaly flags for a human, never automatic blocking |
| EDR concepts | Proposal-only: endpoint agents are outside this package |
| DNS security (DoH/DoT, DNSSEC) | Proposal-only where DNS is used; lattice addressing is private/loopback of record |
| Email SPF/DKIM/DMARC | Out of scope: no mail system in the lattice; relevant only if the operator runs one |
| Backup 3-2-1 | Proposal-only: operator practice, checklist item |
| Least privilege / RBAC | Already in lattice record; operator-only AI access added by this build |
| Audit logging / SIEM | Already in lattice record: hash-chained ledger; flags feed the operator, not a SIEM product |
| Patch management with rollback | Added by this build as signed proposals |
| Physical security, tamper response | Already in lattice record: IP55 cabinet, zeroize, all-stop hardware paths |

## Operator security chip

Each operator gets their own security chip, a hardware key they carry
(FIDO2/WebAuthn-class authenticator or SE050-class secure element).
Private key generated and held on-chip, never leaves it; operator
read/write and proposal approval require the physical chip present
(possession) plus PIN or biometric (second factor). Enrolment
registers the chip public key; a lost or stolen chip is revoked the
same day and every later signature from it is refused; each operator
enrols a spare chip kept apart. Hardware to buy per operator plus a
spare; no pricing. Software side implemented and tested against a
simulated authenticator -- honest limit: the physical chips are not
yet bought or tested.

## Honest limits

Synthetic data only. No field data, nothing trained on real plant
data, no model fitted to a live baseline. Advisory only: a wrong flag
is the worst this layer can do, and a human judges every flag. Quantum
hardware unbuilt, quantum nine level not reached, Tron level the goal
and not held. The lattice core was not modified. No pricing anywhere.
