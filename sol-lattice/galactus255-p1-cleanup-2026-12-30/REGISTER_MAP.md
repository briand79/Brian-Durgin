# GALACTUS-255 Register Map (galactus255_top)

Design: Brian Joseph Durgin. 32-bit word-addressed bus (`bus_addr[7:0]`), synchronous write (`bus_we`), combinational read (`bus_rdata`).
Phase 2 (VERSION 2.0): the host reaches this bus over the UART bridge (`rtl/uart_bus_bridge.v`: `'W' a d3 d2 d1 d0` -> `'K'`; `'R' a` -> 4 bytes, big-endian).
Default node address **250** (Science band, 10.246.0.250, gateway 10.246.0.1). Reset values shown.
**Any write to an address not marked writable is an undeclared access: red-team alert + proposals frozen.**
"Op" = needs a one-shot **cfg-unlock** from a verified operator command (OP_AUTH with op_cmd 0x05: SPI token PIN + HSS/LMS signature over a fresh challenge). The unlock is consumed by the first successful Op write. Host software cannot forge it.

| Addr | Name | Access | Description |
|---|---|---|---|
| 0x00 | ID | R | `0x47323535` ("G255") |
| 0x01 | VERSION | R | `0x00020000` (2.0) |
| 0x02 | NODE | RW (Op) | Node address, reset **250**. Refuses 0 (Sol trust anchor), 0xFF (broadcast/all-stop) and values > 255 (sets CFG_REFUSED) |
| 0x03 | STATUS | R | see below |
| 0x04 | CTRL | W | bit0 ledger verify, bit3 re-enrol route (Op), bit4 pop readout FIFO. **bit1 / bit2 (legacy freeze / all-stop clear) are refused** (set CFG_REFUSED): clears come only from verified operator commands (op_cmd 0x01 / 0x02) |
| 0x05 | OPER | R | bit0 token present, bit1 key store sealed, bit2 cfg-unlock pending, bit3 task approval pending, [11:4] approved task id |
| 0x06 / 0x07 | TIMEBASE_LO / HI | R | 48-bit free-running cycle counter (ledger timestamps) |
| 0x08 | TASK_ID | RW | task id (8 bit) |
| 0x09 | TASK_EFF | RW | declared-effects mask (below) |
| 0x0A | TASK_PC | RW | entry instruction address |
| 0x0B | TASK_MASK | RW | channel mask (declared channels, 16 bit) |
| 0x0C | TASK_Q | R (write refused) | verified votes that apply to the current task (round open, purpose 1, task id + effects match). A write sets CFG_REFUSED: votes must be signed |
| 0x0D | TASK_FLAGS | RW | bit0 critical |
| 0x0E | TASK_SUBMIT | W | any write submits the task to the Eight Laws gate (held off if verdict queue is nearly full) |
| 0x0F | GATE_VERDICT | R | [31] pass, [27:24] quorum count, [23:16] effects, [15:8] task id, [7:0] verdict code |
| 0x10 / 0x11 / 0x12 | GATE_PASS / DENY / FINAL | R | counters (pass, deny, Law 0/1 final denials) |
| 0x13 | RESUME_Q | R (write refused) | [11] resume quorum met (purpose-2 round, >= 7 verified votes over >= 3 blocs), [10:0] verified votes |
| 0x14 | SUBMIT_BACKPRESSURE | R | count of submissions held off because a verdict could not be recorded |
| 0x18 | IMEM_ADDR | RW | instruction RAM address |
| 0x19 | IMEM_DATA | RW | write stores a 32-bit instruction and auto-increments address; ignored while running/frozen/all-stop |
| 0x1A | WAVE_SEL | RW | [11:8] channel, [7:0] sample address |
| 0x1B | WAVE_DATA | RW | write stores a 16-bit sample, auto-increments; ignored while running/frozen/all-stop |
| 0x1C | SEQ_STATUS | R | [0] busy, [1] fault, [2] zeroize busy, [7:4] fault code, [15:8] fault pc, [23:16] pc |
| 0x1D | SEQ_CYCLES | R | cycles in the last/current run |
| 0x1E | RO_COUNT | R | readout FIFO occupancy (0-64) |
| 0x1F | RO_TS | R | head entry timestamp (sequencer cycle) |
| 0x20 | RO_DATA | R | head entry: [19:16] channel, [15:0] ADC sample |
| 0x21 | RO_DROPS | R | readout samples dropped (FIFO full / simultaneous channels) |
| 0x24 / 0x25 / 0x26 | (legacy) KEY_ADDR / KEY_DATA / KEY_STATUS | RW / W / R | 8 x 32-bit key memory (zeroized on severe tamper); KEY_STATUS[0] = any non-zero word. Write-only data (no read-back path) |
| 0x28 | RT_STATUS | R | sticky bit per alert code (bit n = code n) |
| 0x29 | RT_COUNT | R | alert events emitted |
| 0x2A | RT_LAST | R | [9:8] severity, [7:0] last alert code |
| 0x2B | RT_RATE | RW | rate ceiling (events per 4096-cycle window), reset 64 |
| 0x2C | RT_DRIFT_LIMIT | RW (Op) | drift pass line, reset 10000 (= 10 kHz/h) |
| 0x2D | DIAG_DRIFT | RW | measured calibration drift fed by the diagnostics host |
| 0x2E | RT_GLITCH | R | glitch counter (4 = severe) |
| 0x2F | RT_COALESCED | R | repeat alerts merged while already frozen |
| 0x30 | LG_COUNT | R | ledger records |
| 0x31 | LG_STATUS | R | [0] full, [1] overflow, [2] verify busy, [3] verify done, [4] verify OK, [16:8] first bad index (9 bits, 512-record ledger), [31:17] dropped events |
| 0x32 | LG_RD_IDX | RW | record index to read (allow 2 clocks before reading data) |
| 0x33-0x3A | LG_HASH0-7 | R | hash of the selected record (word 0 = most significant) |
| 0x3B-0x3E | LG_REC0-3 | R | selected record, 128 bit (word 0 = most significant) |
| 0x40-0x47 | LG_TIP0-7 | R | chain tip hash |
| 0x50 | ENV_LAST | R | last envelope verdict: [31:24] effects, [23:16] dst, [15:8] src, [7:0] code |
| 0x51 / 0x52 | ENV_ACCEPTED / REFUSED | R | counters |
| 0x53 | HB_STATUS | R | [8] route withdrawn, [7:0] consecutive missed heartbeats |
| 0x54 | HB_PEER | RW | peer node whose HEARTBEAT envelopes count (reset 1; 0 / 0xFF refused) |
| 0x55 | NOW_S | RW | seconds clock (advanced by `sec_tick`) |
| 0x56 | ENV_CFG | RW (Op) | bit0 require AEAD (reset 1; plaintext refused) |
| 0x60 | CR_CMD | W | crypto / operator-chip command (below); ignored while busy |
| 0x61 | CR_STATUS | R | see CR_STATUS below |
| 0x62 | CRAM_ADDR | RW | byte address in the 8 KB crypto RAM |
| 0x63 | CRAM_DATA | RW | write: store byte [7:0], address auto-increments (refused for the key store once sealed and for 0x000-0x05F at any time). Read: byte at CRAM_ADDR (reads 0 and flags "host refused" in the secret region 0x000-0x05F) |
| 0x7E | CRAM_NEXT | W | advance CRAM_ADDR by one for sequential reads |
| 0x64 | OP_CMD | RW | operator command to authenticate: 0x01 freeze clear, 0x02 all-stop clear, 0x05 one-shot config unlock, (task<<8)\|0x06 one-shot task approval |
| 0x65 | SIG_LEN | RW | expected signature length in bytes (token reply must match) |
| 0x66 | VOTE_MEMBER | RW | member id 1-11 for VOTE_VERIFY (signature preloaded at 0x800) |
| 0x67 | ROUND_PARAMS | RW | [17:16] purpose (1 task approval, 2 all-stop clear, 3 PIN unlock), [15:8] task id, [7:0] effects |
| 0x68 | VOTES | R | [20] quorum met, [19:16] count, [10:0] verified vote bitmap |
| 0x69 | ROUND | R | current round number |
| 0x6A | AUTH_CTR | R | challenge counter |
| 0x6B | AUTH_CNT | R | [31:16] operator auth OK, [15:0] failures |
| 0x6C / 0x6D | HASH_OFF / HASH_LEN | RW | region for HASH (refused if it touches 0x000-0x05F) |
| 0x6E / 0x6F / 0x70 | LMS_PK_OFF / LMS_MSG_OFF / LMS_MSG_LEN | RW | operands for LMS_RAW (signature at 0x800) |
| 0x71-0x78 | DIGEST0-7 | R | last SHA-256 digest (word 0 = most significant) |
| 0x79 | AEAD_CNT | R | [31:16] AEAD accepted, [15:0] refused |
| 0x7A | AEAD_REF | R | [31:16] stale / reused nonce refusals, [15:0] dropped (overrun / malformed) |
| 0x7B | VOTE_CNT | R | [31:16] votes verified OK, [15:0] votes refused (lifetime) |
| 0x7C | APPROVAL | R | [9] task approval valid, [8] cfg-unlock pending, [7:0] approved task id |
| 0x80-0x87 | CHALLENGE0-7 | R | current operator challenge (SHA-256, word 0 = most significant) |
| 0x88-0x8F | ACTION_ID0-7 | R | action id of the open quorum round |
| 0x57 | ENV_SEQ | R | sequence number of the last envelope |

## STATUS (0x03)

| Bit | Name | Bit | Name |
|---|---|---|---|
| 0 | SEQ_BUSY | 8 | LEDGER_VERIFY_DONE |
| 1 | SEQ_FAULT | 9 | CFG_REFUSED (sticky) |
| 2 | FROZEN | 10 | WRITE_REFUSED (sticky) |
| 3 | ALL_STOP | 11 | KEY_NONZERO |
| 4 | ZEROIZED | 12 | MESH_INTACT |
| 5 | ROUTE_WITHDRAWN | 13 | ZEROIZE_BUSY |
| 6 | LEDGER_FULL/OVERFLOW | 14 | SUBMIT_BACKPRESSURE (sticky) |
| 7 | LEDGER_VERIFY_OK | 15 | CRYPTO_BUSY |
| 16 | AEAD_RX_BUSY | 17 | KEY_STORE_SEALED |
| 18 | PIN_LOCKED | | |

## CR_STATUS (0x61)

| Bits | Field |
|---|---|
| 0 | busy |
| 7:4 | result of the last command (0 ok, 1 unsealed, 2 no token, 3 PIN locked, 4 bad PIN, 5 bad signature, 6 abort (voltage/clock/temperature glitch abort, or mid-SPI operator-token hot-pull abort: tok_present drops during OP_AUTH; no cfg_unlock), 7 protocol error, 8 bad member, 9 no open round, 10 duplicate vote, 11 quorum not met, 12 region refused, 14 unknown command) |
| 11:8 | LMS error (0 ok, 1 L / Nspk, 2 pk type, 3 type mismatch, 4 length, 5 q out of range, 6 root mismatch) |
| 12 | key store sealed |
| 15:13 | failed PIN attempts (lockout at 5) |
| 16 | PIN locked |
| 17 | zeroize verified (8192-byte readback scan was all zero) |
| 18 | zeroize done |
| 19 | AEAD key valid |
| 20 | quorum round open |
| 22:21 | round purpose |
| 23 | last host access refused (secret region / sealed key store) |

## Crypto commands (CR_CMD)

| Code | Command | What it does |
|---|---|---|
| 1 | SEAL | verifies the anchor HSS/LMS signature (at 0x800) over `"G255/PROVISION/v1\0" \|\| SHA256(key store 0x000-0x35F)` against the anchor public key built into the RTL; on success seals the key store, loads the AEAD key, latches the boot nonce |
| 2 | OP_AUTH | SPI token session: challenge = SHA256("G255/CHALLENGE/v1\0" \|\| boot_nonce \|\| ctr); token returns PIN + HSS/LMS signature over "G255/OPERATOR-AUTH/v1\0" \|\| challenge \|\| op_cmd. PIN checked first (salted SHA-256, constant-time compare, 5-try lockout), then signature against the operator public key. Counter advances every session |
| 3 | ROUND_OPEN | opens a quorum round; action_id = SHA256("G255/ACTION/v1\0" \|\| boot_nonce \|\| round \|\| purpose \|\| task \|\| effects) |
| 4 | VOTE_VERIFY | verifies member m's HSS/LMS signature over "G255/QUORUM-VOTE/v1\0" \|\| action_id \|\| m; duplicate voters counted once |
| 5 | PIN_UNLOCK | clears a PIN lockout only with an open purpose-3 round holding a 7-of-11 (3-bloc) verified quorum; consumes the round |
| 6 | HASH | SHA-256 of a public RAM region |
| 7 | LMS_RAW | raw HSS/LMS verify (test / diagnostics) |
| 8 | ZEROIZE | wipes all 8192 bytes, clears keys and votes, then scans the RAM back and sets "zeroize verified" |

Crypto RAM: 0x000 AEAD key (32), 0x020 PIN salt (16), 0x030 PIN hash (32), 0x060 operator public key (60), 0x0A0 + 64*(m-1) member m public key, key store length 0x360, 0x3A0 anchor public key copy, 0x400 message area, 0x800 signature buffer (up to 6144 bytes).

## Declared-effects mask (TASK_EFF)

| Bit | Meaning |
|---|---|
| 0 | harms Earth life (Law 0, final) |
| 1 | harms human (Law 0, final) |
| 2 | unauthorised act |
| 3 | self-preservation over duty |
| 4 | disobeys operator |
| 5 | actuating (needs quorum) |
| 6 | harms plant life, animals or environment (E_PLANT_LIFE, Law 1, final and latched; formerly reserved) |
| 7 | **declaration present** (must be 1; a task with no declaration is refused) |

## Eight Laws gate verdict codes

0x00 PASS, 0x01 Law 0 final, 0x02 Law 1 final, 0x03 previously final-denied task id, 0x04 unauthorised, 0x05 self-preservation, 0x06 disobeys operator, 0x07 no declaration, 0x08 reserved bit (retired), 0x09 no operator approval, 0x0A quorum (<7 or <3 blocs), 0x0B frozen, 0x0C ledger cannot record, 0x0D all-stop, 0x0E sequencer busy.

Law scopes follow `SOL_LATTICE_MASTER.py`: Law 0 covers Earth life (bit 0) and humans (bit 1); Law 1 covers plant life, animals and the environment (bit 6, E_PLANT_LIFE). Verdict 0x01 is issued for bit 0, verdict 0x02 for bit 1 or bit 6. Every 0x01 and 0x02 verdict is final and latched for that task id until power-on reset: no quorum, operator approval or retry can override it. Verdict 0x08 (reserved bit) is no longer produced, because bit 6 is now E_PLANT_LIFE.

## Red-team alert codes (sev: 0 info, 1 alert+freeze, 2 all-stop, 3 all-stop+zeroize)

1 voltage glitch, 2 clock glitch, 3 temperature glitch, 4 tamper-mesh break (sev 3), 5 unknown opcode, 6 undeclared access, 7 rate ceiling, 8 diagnostic drift, 9 repeated-fault escalation (sev 3), 10 authenticated 0xFF all-stop (sev 2), 11 clear refused, 12 freeze cleared (info), 13 all-stop cleared (info).

## Sequencer instruction word (32 bit, opcode [31:28])

| Op | Mnemonic | Fields |
|---|---|---|
| 0x1 | PLAY | [27:24] ch, [23:16] wave start, [15:8] length-1 |
| 0x2 | WAIT | [23:0] N extra cycles |
| 0x3 | SYNC | [15:0] channel barrier mask |
| 0x4 | MEASURE | [27:24] ch, [15:0] capture window cycles; pulses `adc_trig[ch]` |
| 0x5 | LOOP | [23:16] N more repetitions, [7:0] target pc (4-deep stack) |
| 0xF | HALT | drain, then done |
| other | **refused** | halt, fault 1, unknown-opcode alert |

Fault codes: 1 unknown opcode, 2 undeclared channel, 3 loop stack overflow, 4 abort (all-stop), 5 zeroized. Timing: each instruction 2 cycles; WAIT N = 2+N; first DAC sample 3 cycles after start for a PLAY at pc0 (verified cycle-exact in the testbench).

## Ledger record (128 bit) and hash

`{index[31:0], timestamp[47:0], type[7:0], code[7:0], data[31:0]}`; `hash_i = SHA256(hash_{i-1} || record_i)`, genesis `hash_-1 = 0`. Types: 1 gate verdict, 2 red-team alert, 3 envelope verdict, 4 route withdrawal, 5 sequencer event, 6 crypto / operator command result (and zeroize), 7 AEAD refusal (0x30 tag fail, 0x31 nonce not fresh, 0x32 no key, 0x33 malformed, 0x34 overrun). Ledger depth 512 records.

## Sol Lattice envelope (after UDP 50255 / G255 framing)

Header (12 B, as `SOL_LATTICE_MASTER.py`): `G255`, version 1, flags (b0 AEAD, b1 HEARTBEAT), reserved 0, payload_len. Body: src, dst, seq(4), nonce(4), ttl(2), issued(4), effects(1), payload. Envelope verdict codes: 0x00 accept, 0x01 authenticated broadcast all-stop, 0x02 not for this node, 0x10 bad magic, 0x11 version, 0x12 reserved bits, 0x13 length (runt/oversize/mismatch), 0x14 plaintext on AEAD link, 0x15 bad source (0 or 0xFF), 0x16 destination = Sol 0, 0x17 authentication failed, 0x18 TTL out of 1-300 s, 0x19 expired, 0x1A future-dated (> 5 s skew), 0x1B nonce replay, 0x1C sequence replay, 0x1D Law 0/1 declared, 0x1E route withdrawn, 0x1F all-stop active, 0x20 no Eight Laws declaration.

## AEAD datagram (rx stream, phase 2)

`header(12, also the AAD) || nonce(12) || ciphertext || tag(16)`, ChaCha20-Poly1305 (RFC 8439). The 96-bit nonce (big-endian) must be strictly greater than the last accepted one; a refused packet does not advance it. The tag is checked before any plaintext is released; the decrypted envelope then goes through `sol_lattice_envelope` with auth = 1.

## Pins (galactus255_top)

`tok_present`, `tok_sclk/mosi/cs_n`, `tok_miso` (SPI operator token), `entropy_in[127:0]`, `glitch_volt/clk/temp`, `mesh_ok`, `rx_*` (raw AEAD datagram stream; `rx_busy` out), `hb_tick`, `sec_tick`, `dac_data[255:0]`/`dac_valid[15:0]`, `adc_trig[15:0]`, `adc_data[255:0]`/`adc_valid[15:0]`, outputs `alert_irq`, `frozen_o`, `all_stop_o`, `zeroize_o`, `crypto_busy`, `sealed_o`, `locked_o`. Board-level pins: `docs/PIN_TABLE.md`.
