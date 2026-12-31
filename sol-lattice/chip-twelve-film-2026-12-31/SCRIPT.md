# THE CHIP TWELVE — script

A film about the coding finished on 2026-12-31 for the Quantum Nine Prime chip in Brian Durgin's SOL Lattice / Plane Omega Prime: items C1–C12, the fuzz results, Brian's three rulings, the formal proofs including the three honestly-short ones, the updated C-Base (Plane Base Omega) material on GitHub, what kind of chip Quantum Nine Prime is (nine-state units, loopback addressing), and the honest closing status.

Status of this stage: SCRIPT + NARRATION ONLY. No visuals until Brian approves the wording.
Narrator: Magnus (avocado_v2:magnus), TTS speed 125. One file per act under narration/.

Every figure below is from the verified build reports of 2026-12-31. Nothing rounded differently, nothing added.

---

## Act 0 — Opening

Today, the chip's remaining coding was finished. Twelve items, C1 through C12, for the Quantum Nine Prime chip — the chip at the heart of Brian Durgin's SOL Lattice, Plane Omega Prime. First, one name you will hear throughout: Sol. Sol is address zero of the SOL Lattice — the anchor point of the whole system. Sol is never a node, and it is never routable: nothing is addressed to Sol. Every act sits under it, and the loop closes back to it — Law 8 runs out to 256, the loopback, and returns to zero, to Sol. Sol is the system's home point: the fixed reference everything else is measured and governed from, under Law 0. Three rulings from Brian shaped every one of them. R1: both ciphers stay. R2: ML-DSA-87 verification goes on the chip itself. R3: Quantum Nine Prime is built into hardware code, alongside the Python of record.

## Act 1 — C1, the ML-DSA-87 verifier on the chip (PR #121)

C1. The ML-DSA-87 verifier, built in hardware. A complete FIPS 204 verify pipeline, written in Verilog — ruling R2 carried out: the signature check now lives on the chip itself, not outside it. A genuine published test signature was accepted. Five attacks were rejected: a tampered signature, the wrong message, a bad hint, a z-norm violation, and the wrong context. The limit, stated plainly: one published test vector, plus rejection cases derived from it — not the full test sweep. And the core is not constant-time. That is filed, openly, as pull request 121.

## Act 2 — C2, AES-256-GCM alongside ChaCha (PR #123)

C2. The AES-256-GCM core. Ruling R1 said both ciphers — so this core was built in addition to the ChaCha20-Poly1305 core already on the chip. Nothing was removed. The GCM bench passed 13 of 13, including five refusal cases. The ChaCha regression bench passed 23 of 23, unmodified. Filed as pull request 123.

## Act 3 — C3, the Cage and Verifier in hardware (PR #120)

C3. The Cage and the Verifier, in hardware. Until now, they existed only in Python. The hardware version runs a four-deep proposal queue with no-execute isolation: a proposal can be examined, but it cannot act until the gate hands it off. Timeouts fail closed. A full queue refuses. All-stop and zeroize flush everything. The bench ran 31 checks, with 0 failures. Filed as pull request 120.

## Act 4 — C4, the Q9 advisory fail-closed wrapper (PR #122)

C4. The Quantum Nine advisory wrapper. Quantum Nine advises; it does not command. This wrapper makes that fail closed: a clean advisory passes through, but an error, a timeout, or a malformed advisory is dropped, each with its own reason code — and in every case the proceed signal still pulses, so nothing downstream can stall waiting on the advisor. The bench passed 24 of 24. Filed as pull request 122.

## Act 5 — C5, formal proofs for galactus_crypto (PR #131)

C5. Formal proofs for the galactus crypto block. Nine claims are proven unbounded — true for all time, not just tested: sealing before use, the seal rising only after the anchor check, unsealed operator auth refused, the PIN counter committing before any check, lockout at exactly five attempts, and the quorum refusing a duplicate voter. And the honest part: the three zeroize claims are proven only to depth 4. The proof search hit its time cap there, and the work was filed exactly at that stopping point — bounded, and labeled bounded. Filed as pull request 131.

## Act 6 — C6, formal proofs for lms_verify, the ledger, and the AEAD (PR #129)

C6. Formal proofs for three more blocks. For LMS verify, eight claims are proven unbounded: acceptance means every check passed, and each class of malformed input lands on its own error. The ledger hash chain is proven to depth 12. The AEAD is proven to depth 24. There, the solver stopped — out of memory — and both were filed as bounded, not proven. That distinction is kept, on purpose. Filed as pull request 129.

## Act 7 — C7, proofs and fuzz for the Q9 control blocks (PR #130)

C7. Proofs and fuzz for the Quantum Nine control blocks. The Q9 control state machine: nine of nine claims proven unbounded. The bridge: nine of nine proven unbounded. The pulse sequencer's refusal claims: proven unbounded. Its two zeroize claims are not discharged — the proof ran out of room, no counterexample was found, and nothing was marked proven that was not. The bridge also took a fuzz run: 1,440,000 checks, 0 fails. Filed as pull request 130.

## Act 8 — C8, Quantum Nine in hardware code (PR #127)

C8. Quantum Nine itself, in hardware code — ruling R3. A nine-unit simulation model in RTL: the C9 coin, the sum-mod-9 gate, the readout model. Every piece was cross-checked against the Python of record, which was not touched. 1,214 cross-check cases. Zero disagreements. Filed as pull request 127.

## Act 9 — C9, the Q9 error-correction decoder (PR #124)

C9. The Quantum Nine error-correction decoder, in hardware. It matches the Python decoder of record, function for function. On all 729 readout triples, the hardware and the Python agree — 729 of 729. The honest limit, stated in the filing: this code corrects exactly one fault. It claims exactly what it does, and no more. Filed as pull request 124.

## Act 10 — C10, the entropy conditioner (PR #125)

C10. The entropy conditioner. A SHA-256 conditioner, with health tests in the style of SP 800-90B — repetition-count and adaptive-proportion tests that block the output if the source degenerates. The bench passed 23 of 23, and the digests match the reference exactly. The boundary: the entropy source here is a simulation model. Real entropy is build mode. Filed as pull request 125.

## Act 11 — C11, the operator token model (PR #126)

C11. The operator token, modeled on the card side. A full ISO 7816 APDU model, plus complete HSS/LMS signing, sized to exactly the 2,512-byte signature the chip consumes — with test keys only. Real keys are born on hardware, and none exist yet. Interop ran end to end against the unmodified bridge: 8 of 8 passed. Operator auth succeeds — and a wrong PIN, or a malformed signature, fails. Filed as pull request 126.

## Act 12 — C12, the fuzz (PR #128)

C12. Fuzzing, block by block. 18,407,479 fuzz checks. Zero fails. No findings. The Q9 state machine took 362,610 checks, across three seeds. The pulse sequencer took 2,572,126. LMS verify took 15,472,743 — one genuine signature accepted, and every one of nineteen mutation classes rejected. And the earlier fuzz of record still stands behind all of it: 133,720 of 133,720. Filed as pull request 128.

## Act 13 — C-Base, now Plane Base Omega, updated on GitHub

One more piece of today's picture: the base. C-Base — the system now named Plane Base Omega — is the base the whole lattice stands on, and its updated material is on GitHub, in the open. It is a full implementation in C: the bottom layers, Acts 1 to 255 with Sol at zero never routable and Act 256 the loopback; the zero barrier; the hardware trust layer, with keys supplied by the user and born only on Brian's hardware; and the Plane Base Omega module itself — Eight Laws priority, the Law 7 succession gate that refuses without Congress authorization and a 7-of-11 quorum, the advisory-only AI gate, and the all-stop. Its latest validation of record, from the twenty-first of December: 315 checks passed in the C runner, 38 in the Plane Base tests, the bridge simulation and lint passed, and place-and-route and timing passed with a minimum reported Fmax of 193.05 megahertz and zero timing violations. C-Base test packets also run in the chip's self-contained CI package, added on the thirtieth of December. The honest status is the same as the chip's: host-side simulation and dry-run only. No board was flashed, and none was physically tested.

## Act 14 — What kind of chip it is: nine states, and the loopback

So what kind of chip is Quantum Nine Prime? Start with the difference. A conventional chip computes in binary: every unit is a 0 or a 1 — one bit, two states. The Quantum Nine unit is nine-state. It takes nine values — the nine Moore directions — through the C9 coin and the sum-mod-9 gate. One unit carries nine states where a binary unit carries two: about 3.17 bits of information per unit, in the model. And the addressing loops. The lattice runs from 0 to 256 — and 256 is ZERO, the loopback, closing the ring back to 0, to Sol. The address space wraps in a loop instead of running off the end. Compare the loopbacks. An ordinary router's loopback is a low-level self-check: 127.0.0.1, the box talking to itself. It never leaves the box, and it pulls in no information from outside — the information comes in through the Ethernet line. In this design, the lattice itself is the information-gathering process: the addressed acts monitor and report across the bands, everything is checked against the Eight Laws, and the Law 8 traversal runs from 8, through 255 Science, to 256 Loopback, and back to 0 Sol — 250 steps, and a missing, reversed, or shortened traversal is refused. The loopback point itself stays what it is in the record: local self-test only, never routed outside, no quorum vote. What sits higher is the governed cycle it completes — higher in level and function, not a claim about raw speed. And here is where the design puts it. The chip lives on its own board, and that board sits inside a gateway box — the router kind of box you see in a house — alongside the ordinary chips such a box already carries: Ethernet ports, Wi-Fi, memory, its own storage. From there it does the switching and the IP-address work for its node: the acts as addressed nodes, on the lattice's own WireGuard addressing, 10.99.0.0/16, port UDP 50255. That is why the design needs no server stacks behind it — the box handles its node's switching and addressing itself. That is the intended form, where the design is meant to live. It is not a built or shipping product; fabrication is still the next step. Now the honesty. That nine-state advantage is architectural: it is shown in simulation, and cross-checked line by line against the Python of record. There is no fabricated silicon, and there is no measured speed against market chips — this film claims neither. The one paper figure that exists is the Galactus board's place-and-route: 43.27 megahertz against a 25 megahertz requirement — a paper figure, labeled as such. Their chips are fabricated products you can buy; this is a complete, tested design, not yet fabricated.

## Act 15 — Close, the honest status

That is the twelve — the base they run on, and the chip itself. Now the honest status, plainly. Everything you have just heard is software, simulation, and proof. Nothing has been flashed. No chip has been fabricated. No real keys exist yet. The coding is complete — fabrication is next. The work is open source, under Brian Durgin's name, at github.com/briand79/Brian-Durgin. The design, the laws, the architecture, and the rulings are Brian's. The code was written by Muse, under his orders.
