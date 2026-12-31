# Galactus-255 NODE register formal proof — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package discharges the open item left in
`galactus255-formal-verification-2026-12-30/README.md` under "Not discharged":
the top-level NODE register claims. In that run the full-chip model timed out
and the reduced model (with `cfg_unlock` cut to a free input) hit the step-4
solver timeout, so the claims were reported unproven. They are proven here.

## Claims, all proven unbounded

1. `node_addr` is never Sol 0 (`0x00`) after reset.
2. `node_addr` is never broadcast (`0xFF`) after reset.
3. A Sol 0 write to `R_NODE` never changes `node_addr`.
4. An Act 256 write (`bus_wdata[31:8]` nonzero) to `R_NODE` never changes
   `node_addr`.
5. A broadcast (`0xFF`) write to `R_NODE` never changes `node_addr`.
6. Any refused `R_NODE` write never changes `node_addr`.
7. An accepted `R_NODE` write lands exactly on `node_addr`.

## Result

- BMC to depth 10: `SAT proof finished - no model found: SUCCESS`
- Temporal induction, length 2: base case proven, induction step proven —
  the claims hold for all time, not only to a bounded depth.

Tool: Yosys 0.33 (git sha1 2584903a060), built-in `sat` prover.
Evidence: `formal_node_proof_results_2026-12-31.log`,
`formal_node_proof_summary_2026-12-31.json`.

## Method

`galactus255_top_formal.v` is a source-identical copy of `galactus255_top.v`
(SHA-256 `baee7eac347a853aadb0b01a6d6c97e8676ff5d55b7815fb0eb26eeabd04ff7e`,
from `galactus255-option-c-cdc-2026-12-30`, byte-identical to the
`galactus255-selfcontained-ci-2026-12-30` RTL copy) with one `` `ifdef FORMAL ``
section added: a first-cycle reset assumption, a reset-seen flag, and history
registers that snapshot `node_addr`, `bus_wdata` and the write classification
(Sol 0, Act 256, broadcast, refused, accepted) each cycle, so the
write-never-changes claims are stated exactly.

The earlier attempt stalled because the full chip is too large for the solver
and the hand-reduced model still timed out. Here all eight submodule
instances (crypto, gate, sequencer, monitor, envelope, ledger, RX FIFO,
AEAD RX) are replaced by stubs whose every output is `$anyseq` — completely
free. That is a sound over-approximation for these claims: `node_addr` and
`cfg_unlock` are assigned only by top-level logic and primary inputs, so a
claim that holds for every possible submodule output holds for the real
submodules. Unlike the earlier reduced model, `cfg_unlock` itself is proven,
not cut: its next-state logic is top-level and stays in the model.

## Reproduce

```sh
python3 run_node_proof.py
```

This reruns `node_proof_bmc.ys` and `node_proof_induction.ys` and rewrites
the results log and summary JSON. `test_node_proof_package.py` checks the
recorded results and the harness contents.

## Scope notes

- Cover statements for the accepted, Sol 0, Act 256 and broadcast write
  scenarios are kept in the harness but were not re-run here: the `sat`
  prover in Yosys 0.33 has no cover mode, and an `yosys-smtbmc` cover run
  over the flattened model did not finish step 0 within 200 s. Cover
  reachability is not part of the claims.
- This is a paper/simulation result about the RTL as filed. It does not
  change any register map, board file or build step.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 18 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [formal_node_proof_results_2026-12-31.log](formal_node_proof_results_2026-12-31.log)
- [formal_node_proof_summary_2026-12-31.json](formal_node_proof_summary_2026-12-31.json)
- [g255_anchor_pk.vh](g255_anchor_pk.vh)
- [galactus255_top_formal.v](galactus255_top_formal.v)
- [node_proof_bmc.ys](node_proof_bmc.ys)
- [node_proof_induction.ys](node_proof_induction.ys)
- [README.md](README.md)
- [run_node_proof.py](run_node_proof.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [stub_eight_laws_gate.v](stub_eight_laws_gate.v)
- [stub_galactus_crypto.v](stub_galactus_crypto.v)
- [stub_ledger_hash_chain.v](stub_ledger_hash_chain.v)
- [stub_qubit_pulse_sequencer.v](stub_qubit_pulse_sequencer.v)
- [stub_redteam_monitor.v](stub_redteam_monitor.v)
- [stub_sol_lattice_aead_rx.v](stub_sol_lattice_aead_rx.v)
- [stub_sol_lattice_envelope.v](stub_sol_lattice_envelope.v)
- [stub_sync_fifo.v](stub_sync_fifo.v)
- [test_node_proof_package.py](test_node_proof_package.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
