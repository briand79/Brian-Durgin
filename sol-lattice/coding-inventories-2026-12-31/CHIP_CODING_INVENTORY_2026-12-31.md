# Chip Coding Inventory — Quantum Nine Prime Chip and Galactus Operator Chip
Date: 2026-12-31. Inventory only — read-only job. No code written, nothing pushed, no PRs or branches touched.
Repo: briand79/Brian-Durgin. Live state verified via the GitHub connector / public API at inventory time: main head 704ca987ba69 (PR #111 merged). Open PRs: #108, #109, #110, #112, #113, #114, #115, #116, #117, #118 (the ten-item job's filings; its item 2, the envelope proof, has no PR yet).
Scope: chip-specific coding only. The ten items in CODING_INVENTORY_TO_BUILD_MODE_2026-12-31.md are NOT repeated here; where an item below touches the same package it is a different piece of work and says so.
Status language: paper and simulation only throughout. No fabrication, no flashing, no hardware-born keys, no ordering is authorised by this inventory.

## 1. What chip code exists today

### Galactus-255 FPGA / operator-chip line (the chip the lattice runs on)
All under sol-lattice/, in the 2026-12-30/31 packages and vendored in rtl_support/ of the gateway package. RTL is Verilog, simulated with Icarus, synthesized for the ECP5 (ULX3S) paper target.

- sol_lattice_envelope.v — envelope parser/validator: framing, Sol 0 / routable-only address rules, TTL, nonce replay slots, sequence, Eight Laws effects byte, heartbeat watch with route withdrawal at 20 missed proofs. Signature checking is NOT in this block: it takes an auth_ok input (see section 2).
- eight_laws_gate.v — the Eight Laws grant gate. Formally proven unbounded (see below).
- galactus_crypto.v — the operator-chip block: 8 KB crypto RAM key store, SEAL (verifies the Sol 0 anchor HSS/LMS signature over SHA-256 of the key store before use), OP_AUTH operator-token challenge-response over SPI (salted SHA-256 PIN, constant-time compare, attempt counter commits before any check, lockout at 5), quorum VOTE_VERIFY (each member's HSS/LMS signature checked, distinct voters counted, 7-of-11 enforced by the consumer), ZEROIZE (overwrite all 8192 bytes, read-back, clear secret registers). Boot nonce comes from an entropy_in input that is a documented board placeholder.
- lms_verify.v, sha256_core.v, sha256_stream.v — HSS/LMS verification and SHA-256 in RTL.
- aead_chacha20_poly1305.v, chacha20_core.v, poly1305_core.v, sol_lattice_aead_rx.v — ChaCha20-Poly1305 AEAD in RTL.
- ledger_hash_chain.v — hash-chained ledger in RTL.
- quorum_7of11.v, act_band_decode.v, security_state.v, token_spi_slave.v, cdc_sync.v — in the A150 / REMAINING_CODING RTL trees (sol_ai_lattice-2026-12-20/lattice/code/): quorum counter, act band decode, security state with zeroize, token SPI slave, clock-domain crossing.
- qubit_pulse_sequencer.v — 16-channel deterministic pulse sequencer, classical control side for the Galactus-255 16-qubit first module: PLAY/WAIT/SYNC/MEASURE/LOOP/HALT, unknown or undeclared opcodes refused, zeroize of instruction and waveform memory.
- redteam_monitor.v — freeze / all-stop / zeroize latching monitor. Formally proven unbounded.
- Formal verification (galactus255-formal-verification-2026-12-30, SymbiYosys/Z3, real solver runs): eight_laws_gate, redteam_monitor (both sensor modes) and the CDC blocks are PROVEN unbounded. sol_lattice_envelope is bounded only (depth 34) — that is item 2 of the ten-item inventory, not repeated here. The galactus255_top NODE register is not discharged — item 1 of the ten-item inventory, not repeated here.
- Board paper status: pin-constrained place-and-route passed 2026-12-20 at 43.27 MHz against the 25 MHz requirement, all 166 ports on real ULX3S sites; bitstream paper only, never flashed.

### Quantum Nine Prime chip (sol_ai_lattice-2026-12-20/q9/)
- quantum_nine_prime.py and quantum_nine_nine_units.py — the nine separate nine-state units, C₉ = (2/9)J₉ − I₉ coin, tensor coin, measurement/sampling, Eight Laws gate (Law 3 last, quorum 7-of-11). Python simulation. Q9 chip audit of record: 6,043 checks PASS for that build.
- chip_complete_2026-12-19/ — entangling SUM-mod-9 gate with Schmidt proof, controlled-phase gate, 3-unit repetition error correction, 9×9 readout confusion model (assignment fidelity 0.967, model not measured), DRAG-style control pulses, calibration fits, 64-pin pinout.csv, power/thermal stage budgets (models), packaging and fabrication paper. test_chip_complete.py: 565 checks PASS for that build.
- rtl/q9_control_fsm.v with tb/tb_q9_control_fsm.v — the one Q9 RTL block: calibrate → gate → readout → correct → done, holds on no-quorum / all-stop. Testbench PASS (Q9_CONTROL_FSM_PASS).
- rtl/u9_bridge.v with testbench — ADC/DAC bridge for the unit interface.
- q9_fault_qec.py and q9_phase_fault.py with tests and reports — fault injection and phase-fault correction, Python only.
- Chip red-team suite: 57/57 for its build (SPEC-04, REQ-Q9-007 — build-specific, never merged with lattice/operator counts).

## 2. Coded in software today that the design intends to live on the chip

1. **ML-DSA-87 signature verification.** The envelope's signing of record is ML-DSA-87, but no RTL performs it: sol_lattice_envelope.v states that AEAD decryption and ML-DSA-87 verification "are performed by the upstream crypto engine / operator chip, which drives auth_ok" — a simulation stand-in input. On the software side, ML-DSA-87 is a hook only: MLDSA87Provider in 255_LATTICE_MASTER_2026-12-13.py requires liboqs plus Brian's hardware HSM/TPM/FIDO2 (A68), and nothing checked generates ML-DSA-87 on-device. Moving it on-chip means writing an ML-DSA-87 verify RTL core (Keccak/SHAKE, NTT, polynomial arithmetic) with testbenches against published test vectors. Nothing blocks that but the work itself; it is the single largest missing chip-coding item.
2. **AES-256-GCM.** The envelope cipher named in the lattice specification is AES-256-GCM. The FPGA line implements ChaCha20-Poly1305 instead, and AES-GCM exists only as a C reference (advanced_coding_2026_12_18/c_crypto/aes_gcm.c). An AES-256-GCM RTL core (AES rounds + GHASH) is writable and simulatable here — but see the ruling list: which cipher is of record for the chip is Brian's call.
3. **The Cage / Verifier around proposals.** The Eight Laws gate exists in RTL and is proven. The Cage as a distinct sandbox — the block that holds operator-AI and Q9 proposals unexecuted until the gate disposes — exists only in Python (act lifecycle and Plane Omega advisory code). A cage/verifier RTL block (proposal queue, no-execute isolation, gate hand-off, fail-closed timeout) is writable here.
4. **Q9 advisory fail-closed path (REQ-Q9-005).** Tested in the Python harness only. A small RTL wrapper that drops Q9 input on error/timeout/malformed output and proceeds without it is writable here.
5. **Entropy.** QRNG is simulation only. On-chip, galactus_crypto takes entropy_in from a documented placeholder, and the cosim/virtual-board packages use a placeholder LFSR. Writable here: an RTL entropy-source model with a conditioner and SP 800-90B-style health tests (repetition-count and adaptive-proportion) in simulation. Not writable here: real entropy — that is silicon, i.e. build mode.
6. **Key generation.** Keys are hardware-born, USER_SUPPLY, by design. There is no key-generation code to write for the chip itself and none should be invented: what is codable is the code AROUND the keys — enrolment/re-enrolment flows, key-store loading, seal checking — and that code already exists in galactus_crypto (SEAL, reenroll input on the envelope). Listed so the gap is named as a design boundary, not a coding gap.

## 3. Genuinely missing chip coding (no code at all yet)

1. **ML-DSA-87 verify RTL core** — as section 2.1. No RTL, no testbench, no vectors file exists.
2. **AES-256-GCM RTL core** — as section 2.2. C reference only.
3. **Cage/Verifier RTL block** — as section 2.3. Python only.
4. **Formal proofs for the unproven RTL blocks.** Proven today: eight_laws_gate, redteam_monitor, CDC blocks. Never formally verified: galactus_crypto (SEAL-before-use, PIN attempt counter commits before any check, lockout at 5, quorum distinct-voter counting, zeroize completeness), lms_verify, ledger_hash_chain, aead_chacha20_poly1305, qubit_pulse_sequencer, q9_control_fsm, u9_bridge. Each is a solver package of the same kind as the 2026-12-30 formal package. (Distinct from ten-item items 1–2, which cover only the NODE register and the envelope.)
5. **Q9 nine-unit RTL simulation model.** The nine-state units, the C₉ coin, the SUM-mod-9 entangling gate and the readout model exist only in Python. A classical RTL model of the same mathematics (state registers over nine symbols, coin and gate as combinational/sequential logic, seeded sampling) is writable and testable against the Python reports. Plainly: the PHYSICAL qubit / nine-state device still needs designing at device level — that is a design task, not coding, and no amount of RTL in this item changes it.
6. **Q9 error-correction RTL decoder.** The 3-unit repetition code and syndrome correction (q9_fault_qec.py) are Python only; an RTL syndrome decoder beside q9_control_fsm.v (whose "correct" state currently has no decoder under it) is writable here.
7. **Entropy conditioner + health-test RTL** — as section 2.5.
8. **Per-block fuzz coverage beyond the top level.** The 2026-12-30/31 fuzz suites fuzz the chip top and the gateway surfaces (133,720 RTL checks in the PR #107 suite, all passing, for that build). The Q9 control FSM, the pulse sequencer and lms_verify have testbenches but no fuzz harnesses of their own.

## 4. Galactus operator chip — what remains for it specifically

Already in place (not remaining): galactus_crypto RTL (seal, OP_AUTH, quorum vote verify, zeroize); ISO 7816 chaining bridge (galactus255-iso7816-chaining-2026-12-31, host-side Python, tests passing for that build); the PR #107 follow-through's structural 2,512-byte LMS checks before SPI reply assembly (PR #111, merged); the quorum/fault-injection soak suite (PR #104, merged).

Remaining, operator-chip specific:
1. **Token-side firmware model.** The bridge and the FPGA side exist; the card/token side that answers OP_AUTH — presenting status and PIN and producing the HSS/LMS signature over (domain ‖ challenge ‖ op_cmd) — has no code of its own. A firmware model of the token (ISO 7816 APDU handling on the card side, signature production with test keys) is writable and testable against the existing bridge. Real keys on a real token are build mode.
2. **Formal proof of galactus_crypto** — item 3.4 above; it is the operator chip's core block and the highest-value unproven one (lockout ordering and zeroize completeness are exactly the claims a proof should discharge).
3. **Operator-AI proposal channel on-chip.** operator_ai.py (host Python, proposes only) exists in the REMAINING_CODING tree; the chip-side receive path for a proposal is the Eight Laws gate plus the missing cage block (item 3.3). No additional operator-chip coding beyond the cage is identified.
4. **Android WebView copy of the phone simulator.** Noted in the PR #111 follow-through report: the WebView asset copy of the phone-simulator HTML still carries the pre-fix bit-6 drift. It is phone-simulator code, not operator-chip code, and is named here only so it is not lost; it belongs to whichever job next touches that package.

## 5. Candidate items — effort and line

| # | Item | Where it would live | Effort | Line |
|---|------|--------------------|--------|------|
| C1 | ML-DSA-87 verify RTL core + testbenches vs published vectors | New package under sol-lattice/, RTL beside galactus_crypto | Large | Pure coding |
| C2 | AES-256-GCM RTL core + testbenches | New RTL in the gateway/crypto support set | Medium–large | Pure coding (subject to ruling R1) |
| C3 | Cage/Verifier RTL block (proposal isolation, fail-closed) | New RTL beside eight_laws_gate | Medium | Pure coding |
| C4 | Q9 advisory fail-closed RTL wrapper (REQ-Q9-005) | New RTL beside u9_bridge / q9_control_fsm | Small | Pure coding |
| C5 | Formal proofs: galactus_crypto (seal, lockout, quorum, zeroize) | New formal package like galactus255-formal-verification-2026-12-30 | Medium | Pure coding |
| C6 | Formal proofs: lms_verify, ledger_hash_chain, aead_chacha20_poly1305 | Same formal package series | Medium | Pure coding |
| C7 | Formal proofs + fuzz: qubit_pulse_sequencer, q9_control_fsm, u9_bridge | Same formal package series + fuzz harnesses | Small–medium | Pure coding |
| C8 | Q9 nine-unit RTL simulation model (C₉ coin, SUM-mod-9, readout) checked against the Python reports | New RTL under q9/code/ | Medium–large | Pure coding |
| C9 | Q9 QEC RTL syndrome decoder under q9_control_fsm | q9/code/rtl/ | Small–medium | Pure coding |
| C10 | Entropy conditioner + health-test RTL (model source, 90B-style tests) | New RTL beside galactus_crypto entropy_in | Medium | Pure coding for the model; real entropy is build mode |
| C11 | Operator-token card-side firmware model (APDU + HSS/LMS signing, test keys) | New package beside galactus255-iso7816-chaining-2026-12-31 | Medium | Pure coding as a model; real keys/token are build mode |
| C12 | Per-block fuzz harnesses for Q9 FSM, pulse sequencer, lms_verify | Fuzz package series | Small–medium | Pure coding |

## 6. Needs Brian's ruling before coding (not guessed)

- **R1 — Cipher of record for the chip.** The specification names AES-256-GCM; the FPGA line implements ChaCha20-Poly1305. Rule one: (a) code the AES-256-GCM core (C2), or (b) amend the specification to ChaCha20-Poly1305 for the chip line and close C2.
- **R2 — Where ML-DSA-87 verification lives.** The envelope design says "the upstream crypto engine / operator chip" without naming which. Rule whether the ML-DSA-87 verify core (C1) goes on the Galactus FPGA/operator chip, or stays an external engine the chip trusts via auth_ok.
- **R3 — Whether the Q9 RTL simulation model is wanted.** Q9 is advisory only and the physical unit is a device-design task. Rule whether a classical RTL model of the nine-unit mathematics (C8/C9) is worth building, or whether the Python simulation remains the Q9 code of record until device design starts.
(The A149 sign-off, IHL = 5, PR #108 and Android production signing rulings are already listed in the ten-item inventory and are not repeated here.)

## 7. The build line for the chip, in one sentence

Everything in section 5 can be written, simulated, synthesized against the paper ECP5 target and formally proven here; the chip crosses into build mode the moment a step needs a fabricated die or a flashed board, a real hardware-born key or real entropy, or the physical nine-state device designed and built.
