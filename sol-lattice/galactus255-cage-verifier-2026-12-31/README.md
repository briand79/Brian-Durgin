# Galactus-255 Cage/Verifier RTL (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Item C3 of the chip coding inventory: the Cage/Verifier as a Verilog block for the Galactus-255 chip line.

Paper and simulation only. No hardware was used, nothing was flashed, and no real keys are included.

## What this is

The Eight Laws gate already exists in RTL (`eight_laws_gate.v`, formally proven in earlier packages), but the Cage existed only in Python: in `act_lifecycle.py` an envelope is refused by the Eight Laws gate and by the Cage Verifier before anything is accepted, a critical act needs the gate and a quorum, TTL expiry is a refusal, and ALL_STOP zeroizes. This package writes that Cage as RTL beside the gate, following the gate and `redteam_monitor` interface conventions (registered pulse outputs, sticky counters, `all_stop` / `zeroize` / `frozen` inputs, fail-closed defaults).

`rtl/cage_verifier.v` provides:

- A 4-deep proposal queue (parameter `DEPTH`) fed by `prop_valid` / `prop_ready`, carrying proposal id, declared-effects mask, critical flag, entry PC, channel mask, and source (operator AI or Quantum Nine Prime).
- No-execute isolation: a held proposal drives no side-effect output. The only side-effect outputs (`exec_valid`, `exec_pc`, `exec_mask`) pulse for one cycle, only on a gate PASS verdict with `grant` for the head proposal, and the proposal is popped in the same cycle so a grant releases exactly once.
- Gate hand-off matching `eight_laws_gate`: the head proposal is presented on `gate_task_*` for one cycle and the cage waits in a wait state for `gate_verdict_valid` with a matching `gate_verdict_task`. A refusal drops the proposal with the gate verdict code on `drop_valid` / `drop_code`.
- Fail-closed timeout (parameter `TIMEOUT_CYCLES`, default 64): a proposal the gate does not dispose of in time is dropped with code `0xF0`. It is never released.
- Queue-full behaviour: `prop_ready` falls, the extra proposal is refused as an overflow (`overflow_valid`), and queued proposals are never displaced.
- All-stop / zeroize interaction consistent with `redteam_monitor`: either input flushes the whole queue in one cycle (`flush_valid`, `flushed_count`), zeroize overwrites the stored proposal fields, and nothing flushed is ever released. `frozen` holds gate submission while proposals stay caged.

## Deliverables

- `rtl/cage_verifier.v` — the new Cage/Verifier block
- `rtl/eight_laws_gate.v` — unmodified copy of the gate from `galactus255-eth-udp-gateway-2026-12-30/rtl_support/`, included so the bench runs from this package root
- `tb_cage_verifier.v` — Icarus Verilog bench instantiating the cage with the real gate
- `test_cage_verifier.py` — pytest runner driving iverilog and vvp
- `cage_verifier_results_2026-12-31.log` — recorded bench output
- `SHA256SUMS.txt` — hashes of the tracked files in this folder

## Test results

Bench: 31 checks, 0 failures. The bench covers proposal held without side effects (4 checks), gate grant releases exactly once (5), gate refusal drops the proposal (4), timeout refuses fail-closed (5), queue-full behaviour (5), all-stop clears the queue (3), zeroize clears the queue (3), and total counters (2). Pytest: 3 tests (bench, cage source contract, gate copy markers).

## Quickstart

```sh
python3 -m pytest -v sol-lattice/galactus255-cage-verifier-2026-12-31/test_cage_verifier.py
iverilog -g2005 -o /tmp/tb_cage.vvp sol-lattice/galactus255-cage-verifier-2026-12-31/tb_cage_verifier.v sol-lattice/galactus255-cage-verifier-2026-12-31/rtl/cage_verifier.v sol-lattice/galactus255-cage-verifier-2026-12-31/rtl/eight_laws_gate.v
vvp /tmp/tb_cage.vvp
```

Status: staged for a GitHub pull request; not merged. Originals elsewhere unchanged.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 5 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [rtl/](rtl/README.md)

## Manifest

- [cage_verifier_results_2026-12-31.log](cage_verifier_results_2026-12-31.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_cage_verifier.v](tb_cage_verifier.v)
- [test_cage_verifier.py](test_cage_verifier.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
