# Driver Code vs Google Drive: Hostile / Negative Test Report

**Date:** Saturday, December 19, 2026 (America/Chicago)
**Mode:** TEST-ONLY. Isolated copies in `/workspace/driver_hostile_test_2026-12-19/`. No existing local or Google Drive file was modified, overwritten, or deleted. No fixes were applied.
**Question (Brian, voice call):** run the same hostile suite against the driver code and compare it to what is sitting on Google Drive.

## Bottom line

- The driver code was **a gap in the Dec 18 negative test run**. None of `galactus255_host_driver.py`, `sol_lattice_host_driver.py` (v1/v2/v3) or the STM32 BSP driver skeleton `bsp.c` appears in the Dec 18 results (26 modules, 314 cases), and none was touched by the Dec 19 fixes in `Negative Test Fixes 2026-12-19`.
- The driver code on the box is **byte-identical** to the driver code sitting on Drive (SHA-256 match) for the Galactus host driver (clean copy) and the Sol Lattice host driver.
- The Drive **"Tight"** copy of `galactus255_host_driver.py` has had all indentation stripped, so it **does not import** (`IndentationError`). It cannot be run at all.
- Hostile results right now:

| Driver copy tested | Cases | HELD_UP | FAILED_TO_REJECT | BROKE |
|---|---:|---:|---:|---:|
| `galactus255_host_driver.py` local omega-clean copy | 138 | 80 | 49 | 9 |
| `galactus255_host_driver.py` Drive clean copy | 138 | 80 | 49 | 9 |
| `galactus255_host_driver.py` Drive "Tight" copy | 1 | 0 | 0 | 1 (import fails) |
| `sol_lattice_host_driver.py` Drive copy (v1 = v2 = v3) | 60 | 31 | 26 | 3 |
| `sol_lattice_host_driver.py` local copy (Dec 18 extraction) | 60 | 31 | 26 | 3 |
| `bsp.c` STM32 BSP driver skeleton (Drive original) | 90 | 63 | 27 | 0 |
| `bsp.c` STM32 BSP driver skeleton (Drive CLEAN OMEGA) | 90 | 63 | 27 | 0 |

For comparison, the broader Drive codebase: Dec 18 original Drive files = 256 HELD_UP / 49 FAILED_TO_REJECT / 9 BROKE (314 cases); Dec 19 fixed copies = 314 / 0 / 0.

## 1. Driver files found

| Driver | Local copy | Drive location(s) and ID | SHA-256 | Local vs Drive |
|---|---|---|---|---|
| `galactus255_host_driver.py` (clean, 9238 B) | `/workspace/omega_clean_2026-12-14/drive_pythons/galactus255_host_driver.py` (same bytes in `/workspace/omega_clean_work/drive_in/zip/` and `CBase_Omega_Clean_Pythons_2026-12-14.zip`) | Embedded in: `Plane Base Omega - EVERYTHING combined one file, clean, no rejected 2026-12-16.md` (`1gyTiJ7iXR3s6TgjgXMLmDjd_R1IdDHYj`); `Plane Base Omega - ALL files all in one file 2026-12-16.md` (`19geF5yRqoHDbiuq1XSc8q9lCU__eVUBv`); `Plane Base Omega - ALL folders master package (zip) 2026-12-16.zip` (`1mI21j11LApPkrOWNLYOclMcTeFMmwFcN`); `AI SYSTEM CLEAN OMEGA 2026-12-16.zip` (`1yIHm54qHEFPXSMDxuehV6vvd0hBob9Mp`) | `442786106031d31b19bad4719c5ada08fabb3b960d0459e15bc55d6291c0926b` | **Identical** |
| `galactus255_host_driver.py` ("Tight", 7755 B) | not present locally | Same four Drive masters as above, section `CBase_Omega_Tight_Pythons_2026-12-14/galactus255_host_driver.py` | `8b3535f33fd9f694afde8799d4c889721df1829836191795f6423710befb6402` | Drive only. Same tokens as the clean copy but **every leading space removed**, so it fails to parse |
| `sol_lattice_host_driver.py` (v1, v2, v3; 3081 B each) | `/workspace/negative_test_2026-12-18/drive_files/extracted_from_masters/sol_lattice_suite/` | `SOL_LATTICE_255_OMEGA_VERIFICATION_SUITE_ALL_VERSIONS_UNPACKED_2026-12-15.md` (`1nQfCa0jyMBSJCyb_ok9NI-3kcwXKwXiH`), sections v1/v2/v3 | `7244e48670131e20fef8e10b429c4caa33257f95779c540d0f1a6b1e41e5ce8c` (all three versions) | **Identical**; v1, v2 and v3 are the same bytes |
| `bsp.c` / `bsp.h` STM32 BSP skeleton (UART, I2C, SPI, USB, Ethernet, SE050, DMA, GPIO) | none separately | Original: inside `Plane Base Omega - ALL folders master package (zip) 2026-12-16.zip` (`1mI21j11LApPkrOWNLYOclMcTeFMmwFcN`), `REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/` | `bsp.c` `01b83108...dd07` | n/a |
| `bsp.c` / `bsp.h` CLEAN OMEGA | none separately | `AI SYSTEM CLEAN OMEGA 2026-12-16.zip` (`1yIHm54qHEFPXSMDxuehV6vvd0hBob9Mp`) | `bsp.c` `50a87fa4...318f` | Differs from original **only in comments**; code identical, identical test results |

No standalone file with "driver" in its name exists on Drive (title search for `driver`, `host`, `drv` returned nothing); all driver code sits embedded inside the combined masters and zips above. No PCIe or USB host-driver code beyond the BSP skeleton was found.

Diff detail, Tight vs clean: `tight_vs_clean.diff` (379 diff lines). Ignoring indentation and blank lines the two are identical, so the Tight copy is the clean logic with whitespace destroyed.

## 2. How the suite was run

- Same classification as the Dec 18 harness (`run_negative_tests.py`): **HELD_UP** = hostile input cleanly rejected (ValueError / TypeError / the driver's own protocol error / its own timeout); **FAILED_TO_REJECT** = hostile input silently accepted or acted on; **BROKE** = unhandled exception, hang (per-call timeout), or import failure.
- Hardware was not attached, so each driver ran against an in-memory fake transport, and `SerialTransport` ran against a stub `pyserial` module (real pyserial is not installed). Categories: invalid types (None, bool, float, str/bytes confusion), NaN/Inf, negative / zero / out-of-range offsets, lengths, register addresses, values, commands, signature lengths, timeouts, baud; oversized and truncated frames; missing/wrong ACK; corrupted transport responses; device error states; quorum/critical-task rules; seeded random fuzz.
- C BSP compiled with `gcc -std=c11 -Wall -Wextra -fsanitize=address,undefined -g -O1`: 0 sanitizer violations.
- Normal-path checks: all passed for every runnable copy (Galactus 5/5, Sol Lattice 5/5, BSP 7/7 hostile-harness normals, plus the firmware's own host test `tests/run_firmware_host.sh`: 38 passed, 0 failed on both BSP copies).

## 3. `galactus255_host_driver.py` failures (49 FAILED_TO_REJECT, 9 BROKE)

### BROKE
| Function | Category | Input | Result |
|---|---|---|---|
| `read_cram` | CRAM bounds/types | length=1e9 (unbounded loop) | HANG/TIMEOUT (2.0s) |
| `verify_identity` | Corrupted transport response | transport returns str | Unhandled error: required argument is not an integer |
| `verify_identity` | Corrupted transport response | transport returns -1 | Unhandled error: 'I' format requires 0 <= number <= 4294967295 |
| `verify_identity` | Corrupted transport response | transport returns 2**40 | Unhandled error: 'I' format requires 0 <= number <= 4294967295 |
| `verify_quorum_votes` | Quorum votes | member_sigs=None | Unhandled AttributeError: 'NoneType' object has no attribute 'items' |
| `verify_quorum_votes` | Quorum votes | member_sigs is list | Unhandled AttributeError: 'list' object has no attribute 'items' |
| `_wait_crypto_done` | Timeouts (NaN/Inf/negative) | timeout_s=Inf | HANG/TIMEOUT (2.0s) |
| `SerialTransport.__init__` | Serial port config | port=None | Unhandled SerialException: invalid port |
| `SerialTransport.__init__` | Serial port config | port=123 int | Unhandled SerialException: invalid port |

### FAILED_TO_REJECT
| Function | Category | Input | Result |
|---|---|---|---|
| `load_cram` | CRAM bounds/types | offset=1.5 float | Silently accepted and returned None |
| `load_cram` | CRAM bounds/types | offset=True bool | Silently accepted and returned None |
| `load_cram` | CRAM bounds/types | offset=NaN | Silently accepted and returned None |
| `load_cram` | CRAM bounds/types | data='abc' str | Silently accepted and returned None |
| `load_cram` | CRAM bounds/types | data=[1,2,300] list with 300 | Accepted; wrote 4 regs incl. non-byte values [(98, 256), (99, 300)] |
| `load_cram` | CRAM bounds/types | data=[1,'x'] | Accepted; wrote 3 regs incl. non-byte values [(98, 256), (99, 'x')] |
| `read_cram` | CRAM bounds/types | length=-1 | Silently accepted and returned b'' |
| `read_cram` | CRAM bounds/types | offset=0x1FFF len=16 (past 8192 end) | Silently accepted and returned b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00' |
| `read_cram` | CRAM bounds/types | offset=0x2000 beyond CRAM | Silently accepted and returned b'\x00' |
| `read_cram` | CRAM bounds/types | length=True bool | Silently accepted and returned b'\x00' |
| `read_cram` | CRAM bounds/types | offset=Inf | Silently accepted and returned b'\x00' |
| `provision_and_seal` | Provisioning material | anchor sig str | Silently accepted and returned b'h\x11~T\x02P\xf7\x17 \x94\xfd\xf6u\xd64\x0c5\xffo\x9c\xb7\xee\x0c\x03I\x7f\x1a\tg\xb7\xe6}' |
| `run_op_auth` | Operator auth args | op_cmd=-1 | Silently accepted and returned {'cr_status': 0, 'auth_ctr': 0, 'challenge_hex': '0000000000000000000000000000000000000000000000000000000000000000', 'cfg_unlock_ |
| `run_op_auth` | Operator auth args | op_cmd=0x1FFFF (>16 bits) | Silently accepted and returned {'cr_status': 0, 'auth_ctr': 0, 'challenge_hex': '0000000000000000000000000000000000000000000000000000000000000000', 'cfg_unlock_ |
| `run_op_auth` | Operator auth args | sig_len=-1 | Silently accepted and returned {'cr_status': 0, 'auth_ctr': 0, 'challenge_hex': '0000000000000000000000000000000000000000000000000000000000000000', 'cfg_unlock_ |
| `run_op_auth` | Operator auth args | sig_len=70000 | Silently accepted and returned {'cr_status': 0, 'auth_ctr': 0, 'challenge_hex': '0000000000000000000000000000000000000000000000000000000000000000', 'cfg_unlock_ |
| `run_op_auth` | Operator auth args | sig_len=1e9 | Silently accepted and returned {'cr_status': 0, 'auth_ctr': 0, 'challenge_hex': '0000000000000000000000000000000000000000000000000000000000000000', 'cfg_unlock_ |
| `run_op_auth` | Operator auth args | op_cmd=True bool | Silently accepted and returned {'cr_status': 0, 'auth_ctr': 0, 'challenge_hex': '0000000000000000000000000000000000000000000000000000000000000000', 'cfg_unlock_ |
| `run_op_auth` | Operator auth args | sig_len=0 (no signature) | Silently accepted and returned {'cr_status': 0, 'auth_ctr': 0, 'challenge_hex': '0000000000000000000000000000000000000000000000000000000000000000', 'cfg_unlock_ |
| `open_quorum_round` | Quorum round args | purpose=0 (undefined) | Silently accepted and returned (0, b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0 |
| `open_quorum_round` | Quorum round args | purpose=4 (>2 bits) | Silently accepted and returned (0, b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0 |
| `open_quorum_round` | Quorum round args | purpose=-1 | Silently accepted and returned (0, b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0 |
| `open_quorum_round` | Quorum round args | task_id=256 | Silently accepted and returned (0, b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0 |
| `open_quorum_round` | Quorum round args | task_id=-1 | Silently accepted and returned (0, b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0 |
| `open_quorum_round` | Quorum round args | effects=256 | Silently accepted and returned (0, b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0 |
| `verify_quorum_votes` | Quorum votes | sig is str | Silently accepted and returned {'quorum_met': False, 'vote_count': 0, 'bitmap': 0} |
| `verify_quorum_votes` | Quorum votes | empty signature | Empty vote signature accepted/processed: {'quorum_met': False, 'vote_count': 0, 'bitmap': 0} |
| `submit_gated_task` | Gated task args | task_id=-1 | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | task_id=256 (>8 bits) | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | task_id=True bool | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | effects=256 (>8 bits) | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | entry_pc=256 | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | entry_pc=-1 | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | ch_mask=0x1FFFF (>16 bits) | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | op_sig_len=-5 | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | op_sig_len=0 (no operator signature) | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `submit_gated_task` | Gated task args | task_id=2**70 | Silently accepted and returned {'passed': True, 'quorum_count': 0, 'effects': 0, 'task_id': 0, 'verdict_code': 0} |
| `op_cmd_task_approve` | Gated task args | task_id=-1 | Silently accepted and returned 65286 |
| `op_cmd_task_approve` | Gated task args | task_id=256 | Silently accepted and returned 6 |
| `SerialTransport.__init__` | Serial port config | timeout=-1 | Silently accepted and returned <gal_galactus255_host_driver_py [Drive clean copy].SerialTransport object at 0x7facda348270> |
| `SerialTransport.__init__` | Serial port config | timeout=NaN | Silently accepted and returned <gal_galactus255_host_driver_py [Drive clean copy].SerialTransport object at 0x7facda348270> |
| `SerialTransport.__init__` | Serial port config | port='' empty | Silently accepted and returned <gal_galactus255_host_driver_py [Drive clean copy].SerialTransport object at 0x7facdac2b550> |
| `SerialTransport.write_reg` | Register address/value range | addr=-1 | Silently accepted and returned [b'W\xff\x00\x00\x00\x01'] |
| `SerialTransport.write_reg` | Register address/value range | addr=256 (>8 bits) | Silently accepted and returned [b'W\x00\x00\x00\x00\x01'] |
| `SerialTransport.write_reg` | Register address/value range | addr=True | Silently accepted and returned [b'W\x01\x00\x00\x00\x01'] |
| `SerialTransport.write_reg` | Register address/value range | value=-1 | Silently accepted and returned [b'W\x04\xff\xff\xff\xff'] |
| `SerialTransport.write_reg` | Register address/value range | value=2**32 | Silently accepted and returned [b'W\x04\x00\x00\x00\x00'] |
| `SerialTransport.read_reg` | Register address/value range | addr=-1 | Silently accepted and returned (1, [b'R\xff']) |
| `SerialTransport.read_reg` | Register address/value range | addr=256 | Silently accepted and returned (1, [b'R\x00']) |

### Root causes
- **Silent masking instead of range checks.** `write_reg`/`read_reg` use `addr & 0xFF`; driver methods use `task_id & 0xFF`, `effects & 0xFF`, `entry_pc & 0xFF`, `ch_mask & 0xFFFF`, `op_cmd & 0xFFFF`, `sig_len & 0xFFFF`, `purpose & 0x3`. Out-of-range or negative values are wrapped to a different valid-looking value and sent to the chip.
- **No type checks for bool / float / NaN / Inf.** `offset=1.5`, `True`, `NaN` pass the bounds comparison in `load_cram` and are written to `REG_CRAM_ADDR`; `read_cram(Inf, ...)` is accepted.
- **`read_cram` has no upper bound or length check.** Negative length returns `b''`; reads past the 8192-byte end are accepted; `length=1e9` loops for a very long time (hang under the 2 s test limit).
- **No bytes-type check on CRAM payloads.** `str` and `list` payloads are iterated and their elements (including values > 255 and strings) are handed to the transport.
- **`verify_quorum_votes` assumes a dict.** `None` or a list raises `AttributeError`; empty or `str` signatures are processed.
- **`verify_identity` trusts the transport return type.** `struct.pack(">I", ...)` raises `struct.error` (not a protocol error) on str, negative, or >32-bit values.
- **`_wait_crypto_done(timeout_s=Inf)`** never reaches its deadline, so a busy chip hangs forever.
- **`SerialTransport.__init__`** does not validate port type or timeout; pyserial's `SerialException` escapes unwrapped, and negative/NaN timeouts are accepted.

## 4. `sol_lattice_host_driver.py` failures (26 FAILED_TO_REJECT, 3 BROKE)

### BROKE
| Function | Category | Input | Result |
|---|---|---|---|
| `_wait_crypto_done` | Timeouts (NaN/Inf/negative) | timeout_s=Inf | HANG/TIMEOUT (2.0s) |
| `SerialTransport.__init__` | Serial port config | port=None | Unhandled SerialException: invalid port |
| `SerialTransport.__init__` | Serial port config | port=123 int | Unhandled SerialException: invalid port |

### FAILED_TO_REJECT
| Function | Category | Input | Result |
|---|---|---|---|
| `load_cram` | CRAM bounds/types | base_offset=-4 | Silently accepted and returned (None, [(96, -4), (97, 1684234849)]) |
| `load_cram` | CRAM bounds/types | base_offset=-1 | Silently accepted and returned (None, [(96, -1), (97, 1684234849)]) |
| `load_cram` | CRAM bounds/types | base_offset=0x2000 beyond CRAM | Silently accepted and returned (None, [(96, 8192), (97, 1684234849)]) |
| `load_cram` | CRAM bounds/types | base_offset=0x35E in keystore, 8 bytes crosses 0x360 | Silently accepted and returned (None, [(96, 862), (97, 1684234849), (96, 866), (97, 1751606885)]) |
| `load_cram` | CRAM bounds/types | base_offset=1.5 | Silently accepted and returned (None, [(96, 1.5), (97, 97)]) |
| `load_cram` | CRAM bounds/types | base_offset=True | Silently accepted and returned (None, [(96, 1), (97, 97)]) |
| `load_cram` | CRAM bounds/types | payload 100000 bytes (oversized) | Silently accepted and returned (None, [(96, 0), (97, 2021161080), (96, 4), (97, 2021161080)]) |
| `run_op_auth` | Operator auth args | op_cmd=-1 | Silently accepted and returned ({'op_cmd': '-0x1', 'verified': True, 'cr_status': '0x10002'}, [(16, 10), (32, -1)]) |
| `run_op_auth` | Operator auth args | op_cmd=0x100 (undefined) | Silently accepted and returned ({'op_cmd': '0x100', 'verified': True, 'cr_status': '0x10002'}, [(16, 10), (32, 256)]) |
| `run_op_auth` | Operator auth args | sig_len=-1 | Silently accepted and returned ({'op_cmd': '0x2', 'verified': True, 'cr_status': '0x10002'}, [(16, -1), (32, 2)]) |
| `run_op_auth` | Operator auth args | sig_len=0 (no signature) | Silently accepted and returned ({'op_cmd': '0x2', 'verified': True, 'cr_status': '0x10002'}, [(16, 0), (32, 2)]) |
| `run_op_auth` | Operator auth args | sig_len=70000 | Silently accepted and returned ({'op_cmd': '0x2', 'verified': True, 'cr_status': '0x10002'}, [(16, 70000), (32, 2)]) |
| `run_op_auth` | Operator auth args | sig_len=2**40 | Silently accepted and returned ({'op_cmd': '0x2', 'verified': True, 'cr_status': '0x10002'}, [(16, 1099511627776), (32, 2)]) |
| `run_op_auth` | Operator auth args | sig_len=None | Silently accepted and returned ({'op_cmd': '0x2', 'verified': True, 'cr_status': '0x10002'}, [(16, None), (32, 2)]) |
| `run_op_auth` | Operator auth args | sig_len=1.5 | Silently accepted and returned ({'op_cmd': '0x2', 'verified': True, 'cr_status': '0x10002'}, [(16, 1.5), (32, 2)]) |
| `run_op_auth` | Operator auth args | sig_len=True bool | Silently accepted and returned ({'op_cmd': '0x2', 'verified': True, 'cr_status': '0x10002'}, [(16, True), (32, 2)]) |
| `verify_identity` | Device identity | status 0 | Reports identity ('SOL_LATTICE_255', 0) without checking any device ID register |
| `verify_identity` | Device identity | status 0xFFFFFFFF | Reports identity ('SOL_LATTICE_255', 65535) without checking any device ID register |
| `verify_identity` | Device identity | status garbage | Reports identity ('SOL_LATTICE_255', 57005) without checking any device ID register |
| `verify_identity` | Corrupted transport response | transport returns -1 | Silently accepted and returned ('SOL_LATTICE_255', 65535) |
| `SerialTransport.__init__` | Serial port config | timeout=-1 | Silently accepted and returned <sol_sol_lattice_host_driver_py [Drive copy, v1=v2=v3].SerialTransport object at 0x7facda348380> |
| `SerialTransport.__init__` | Serial port config | timeout=NaN | Silently accepted and returned <sol_sol_lattice_host_driver_py [Drive copy, v1=v2=v3].SerialTransport object at 0x7facda348380> |
| `SerialTransport.write_reg` | Register address/value range | addr=-1 | Silently accepted and returned [b'W\xff\x01\x00\x00\x00'] |
| `SerialTransport.write_reg` | Register address/value range | addr=256 (>8 bits) | Silently accepted and returned [b'W\x00\x01\x00\x00\x00'] |
| `SerialTransport.write_reg` | Register address/value range | value=-1 | Silently accepted and returned [b'W\x04\xff\xff\xff\xff'] |
| `SerialTransport.write_reg` | Register address/value range | value=2**32 | Silently accepted and returned [b'W\x04\x00\x00\x00\x00'] |

### Root causes
- **`load_cram` has no bounds or type checks at all**: negative, float, bool, beyond-CRAM and oversized (100000-byte) payloads are written, and the raw offset (e.g. `-4`, `1.5`) is passed to the transport.
- **`run_op_auth` writes `sig_len` unmasked and unchecked**: `None`, `1.5`, `True`, negative and huge values reach `REG_SIG_LEN`; undefined/negative `op_cmd` values are written to `REG_CR_CMD`.
- **`verify_identity` never checks a device ID**: it returns `("SOL_LATTICE_255", version)` for any status register value, including 0, 0xFFFFFFFF and garbage, and turns a -1 response into version 65535.
- Same `_wait_crypto_done(Inf)` hang, unwrapped `SerialException`, unchecked serial timeout, and `addr & 0xFF` / `value & 0xFFFFFFFF` masking as the Galactus driver.

## 5. Drive "Tight" copy of `galactus255_host_driver.py`

Import fails: `IndentationError: expected an indented block after 'try' statement on line 5`. Counted as 1 BROKE. Because its tokens match the clean copy, restoring indentation would be expected to give the same results as the clean copy, but that was not run.

## 6. STM32 BSP driver skeleton `bsp.c` (27 FAILED_TO_REJECT, 0 BROKE)

The BSP is explicitly a skeleton: after its argument checks every hardware call returns `BSP_ERR_HW_NOT_PRESENT`. NULL-pointer, negative and zero checks mostly hold. Gaps are missing **upper** bounds and format checks:

| Function | Category | Input | Returned |
|---|---|---|---|
| `bsp_systick_init` | Range | tick_hz=UINT32_MAX | BSP_ERR_HW_NOT_PRESENT |
| `bsp_irq_enable` | Range | irqn=100000 (beyond NVIC) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_irq_disable` | Range | irqn=100000 (beyond NVIC) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_dma_start` | Range | stream=-1 channel=-1 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_dma_start` | Range | stream=99 channel=99 circular=7 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_dma_start` | Range | len=SIZE_MAX | BSP_ERR_HW_NOT_PRESENT |
| `bsp_dma_stop` | Range | stream=99 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_uart_init` | Range | port=1000 (nonexistent) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_uart_init` | Range | baud=UINT32_MAX | BSP_ERR_HW_NOT_PRESENT |
| `bsp_uart_write` | Range | port=1000 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_i2c_init` | Range | bus=1000 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_i2c_write` | Range | addr7=0xFF (>7 bits) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_i2c_write` | Range | addr7=0x80 (>7 bits) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_i2c_read` | Range | addr7=0xFF (>7 bits) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_spi_init` | Range | bus=1000 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_gpio_config` | Range | port=1000 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_gpio_config` | Range | pull=99 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_gpio_write` | Range | level=5 (not 0/1) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_adc_read` | Range | channel=1000 | BSP_ERR_HW_NOT_PRESENT |
| `bsp_dac_write` | Range | channel=1000 | BSP_ERR_HW_NOT_PRESENT |
| `se050_apdu` | Oversized frames | apdu_len=70000 (> extended APDU max) | BSP_ERR_HW_NOT_PRESENT |
| `se050_apdu` | Malformed headers | Lc=16 but only 2 data bytes | BSP_ERR_HW_NOT_PRESENT |
| `bsp_eth_init` | Range | broadcast MAC FF:FF:FF:FF:FF:FF | BSP_ERR_HW_NOT_PRESENT |
| `bsp_eth_init` | Range | multicast MAC 01:00:5E:... | BSP_ERR_HW_NOT_PRESENT |
| `bsp_eth_send` | Oversized frames | len=70000 (> 1518 Ethernet MTU frame) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_eth_send` | Range | len=10 (< 64 min frame) | BSP_ERR_HW_NOT_PRESENT |
| `bsp_watchdog_init` | Range | timeout_ms=UINT32_MAX | BSP_ERR_HW_NOT_PRESENT |

Note: several of these upper-bound checks (exact port/bus/channel counts, MTU) depend on board details, and with no hardware present nothing is actually driven. They are recorded as FAILED_TO_REJECT because the argument was not rejected.

## 7. Comparison with what is sitting on Drive

| Item | HELD_UP | FAILED_TO_REJECT | BROKE |
|---|---:|---:|---:|
| Broader Drive codebase, original files (Dec 18 run, 314 cases) | 256 | 49 | 9 |
| Broader Drive codebase, fixed copies in `Negative Test Fixes 2026-12-19` (314 cases) | 314 | 0 | 0 |
| `galactus255_host_driver.py` clean (local = Drive) | 80 | 49 | 9 |
| `galactus255_host_driver.py` Tight (Drive) | 0 | 0 | 1 (cannot import) |
| `sol_lattice_host_driver.py` (local = Drive) | 31 | 26 | 3 |
| `bsp.c` skeleton (Drive) | 63 | 27 | 0 |

- The driver copies on the box match Drive exactly, so there is no local-vs-Drive difference in results, except the Drive-only Tight copy, which is broken.
- The Dec 18 run tested `provision_q9p_node.py` (2 cases on `build_keystore_image`), which calls the Sol Lattice host driver, but it never tested the driver itself. The host drivers and BSP were not in scope, and the Dec 19 fixes did not include them.
- The drivers therefore still carry the same kinds of gaps the Dec 19 fixes closed elsewhere: bool-as-int, NaN/Inf, negative and out-of-range values accepted, plus driver-specific crashes (`AttributeError`, `struct.error`, hangs on Inf timeout and huge CRAM reads).

## Files

- Harness: `run_driver_hostile_tests.py`, `test_bsp_hostile.c`
- Results: `python_driver_hostile_results.json`, `cbuild/bsp_hostile_orig.jsonl`, `cbuild/bsp_hostile_clean_omega.jsonl`, `DRIVER_HOSTILE_RESULTS_2026-12-19.json`
- Drive downloads and extracted copies: `drive_copies/`, `drive_unzipped/`, `drive_extracted/`, `targets/`
