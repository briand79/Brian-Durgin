# Quantum Nine Prime Q9 Advisory Fail-Closed RTL Wrapper

Design by Brian Joseph Durgin. Code by Muse under Brian Durgin's orders.

Date: 2026-12-31. Paper and simulation only. No hardware was built, flashed, or deployed, and no physical quantum device is claimed.

## Requirement of record

REQ-Q9-005, from `sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/specs/04_QUANTUM_NINE_PRIME_SPEC.md`:

Q9 output shall be advisory only and shall fail closed: on error, timeout or malformed output the system shall proceed without Q9 input rather than accept unchecked output.

Ruling R3 (Brian Durgin, 2026-12-31): Q9 goes into RTL alongside the Python simulation; the Python stays untouched as code of record. This package adds new RTL only. It does not modify the existing Python Q9 code or the existing Q9 RTL (`q9_control_fsm.v`, `u9_bridge.v`).

## What this adds

`rtl/q9_advisory_failclosed.v` is a small synchronous wrapper in the interface style of the existing Q9 RTL (active-low `reset_n`, registered outputs, explicit state output):

- A downstream request (`req_valid`) opens a bounded wait window of `TIMEOUT_CLKS` cycles (parameter, default 16).
- A clean advisory word (`adv_valid`, no `adv_error`, and `adv_checksum` equal to the byte-wise XOR of the four data bytes) passes through on `out_data` with `out_valid` for exactly one decision cycle.
- On `adv_error`, the advisory input is dropped: `drop` pulses with `drop_reason` 1 (error).
- On timeout (no advisory inside the window), the input is dropped: `drop_reason` 2 (timeout).
- On a checksum mismatch, the output is malformed and is dropped: `drop_reason` 3 (malformed). An error flag takes precedence over a checksum mismatch.
- In every case, pass or drop, `proceed` pulses for one cycle, so downstream logic always proceeds: with the advisory only when it was validated, and without it in every drop case. Advisory input never blocks downstream and never passes through unvalidated.
- After a drop the wrapper returns to idle and a later clean advisory passes normally (covered by the recovery scenario in the testbench).

Data width is 32 bits in this build of record.

## Testbenches and runner

`tb/tb_q9_advisory_failclosed.v` runs six decisions and 24 checks:

1. Clean advisory passes with matching data: PASS
2. Error flag drops the input, downstream proceeds without it: PASS
3. Timeout drops the input, downstream proceeds without it: PASS
4. Malformed output (checksum mismatch) drops the input, downstream proceeds without it: PASS
5. Error flag takes precedence over a checksum mismatch: PASS
6. Recovery: a clean advisory passes after the drops: PASS

A downstream model in the testbench counts 6 proceedings in total: 2 with advisory, 4 without.

`test_q9_advisory_failclosed.py` is the Omega-clean pytest runner. It compiles and runs the new testbench with Icarus Verilog, and also runs the two existing Q9 testbenches unchanged to show they still pass:

- Existing `tb_q9_control_fsm.v`: Q9_CONTROL_FSM_PASS
- Existing `tb_u9_bridge.v`: PASS tb_u9_bridge

Run:

    python3 -m pytest -v test_q9_advisory_failclosed.py

`RESULTS.log` is the committed results log written by that runner.

## Omega audit

`test_q9_advisory_failclosed.py` has 0 hash characters, 0 comment tokens, 0 docstrings, and 0 dollar characters, and the runner asserts this itself.

Status: staged for a GitHub pull request; not merged.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [rtl/](rtl/README.md)
- [tb/](tb/README.md)

## Manifest

- [README.md](README.md)
- [RESULTS.log](RESULTS.log)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_q9_advisory_failclosed.py](test_q9_advisory_failclosed.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
