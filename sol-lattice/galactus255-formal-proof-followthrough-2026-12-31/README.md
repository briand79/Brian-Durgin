# Galactus-255 formal-proof follow-through (2026-12-31)

Design of record: Brian Joseph Durgin. This package retries exactly the 19
formal-proof claims that the earlier 2026-12-31 packages left short of an
unbounded proof, using strengthened setups in a NEW directory. The original
packages of record are untouched:

- C5 `galactus255-formal-crypto-proof-2026-12-31/` — 3 galactus_crypto
  zeroize claims, filed as `bounded_verified_depth_4`.
- C6 `galactus255-formal-lms-ledger-aead-proof-2026-12-31/` —
  ledger_hash_chain 5 claims at `bounded_verified_depth_12` and
  aead_chacha20_poly1305 5 claims at `bounded_verified_depth_24`.
- C7 `galactus255-formal-q9-pulse-proof-2026-12-31/` — 2
  qubit_pulse_sequencer zeroize claims filed as `not_discharged`.
- Envelope `galactus255-formal-envelope-proof-2026-12-31/` — 4 claims at
  `bounded_verified_depth_30`.

A bounded result is never relabelled unbounded here. A claim is marked
`proven_unbounded` only where the solver output in this package's results
log shows a completed temporal-induction (k-induction) proof.

## Outcomes

### C6 ledger_hash_chain — 5 of 5 PROVEN UNBOUNDED (upgraded)

Strengthened copy `ledger_hash_chain_strengthened_formal.v` (RTL identical
to the filed formal copy; one auxiliary invariant added in the FORMAL
section): while the state is L_HASH, the block register the SHA-256 core is
being fed equals pad384(tip_hash, rec_q). The filed induction failed because
the anyseq digest_valid can stall the design in L_HASH for any finite
window, so the step case could not connect the presented digest to the
block being hashed. With the invariant, Yosys `sat -tempinduct` proves the
induction step at length 3; BMC depth 12 on the strengthened copy also
passes. All 5 claims: `proven_unbounded`.

### C6 aead_chacha20_poly1305 — 5 of 5 PROVEN UNBOUNDED (upgraded)

Strengthened copy `aead_chacha20_poly1305_strengthened_formal.v` (RTL
identical; auxiliary invariants added under both assertion gates):
(a) the tag_ok register equals the sticky f_tag_verified history bit, and
on the decrypt path (states S_KS, S_DA, S_DR, S_DW) tag_ok and
f_tag_verified both hold — the filed harness gated some assertions on
f_reset_done only, which can stay 0 through a step window; and
(b) the return-state register ret is always S_IDLE or S_CT — the S_ABS
(absorb) state jumps to ret, and an anyseq p_ready stall parks the step
counterexample there. With these, `sat -tempinduct` proves the step at
length 3; BMC depth 24 on the strengthened copy also passes. All 5 claims:
`proven_unbounded`.

### C5 galactus_crypto zeroize — 3 claims REMAIN bounded_verified_depth_4

Retry setup: a probe harness `galactus_crypto_zeroize_probe_formal.v`
replaces the filed harness's 8192-iteration RAM loop with a single
$anyconst probe byte plus a shadow register that mirrors the design's only
RAM write port, so the three filed claims are restated per-byte (the filed
claims are universal over bytes, so the probe form is the same statement).
Results (SymbiYosys, smtbmc):

- BMC depth 4: PASS in about 8 s with Z3 (the filed wide harness needed
  3338 s for the same depth), and PASS with Boolector.
- Prove (k-induction): base case passes; the induction step FAILS at k=4.
  The failing assertion is the auxiliary shadow-equality invariant
  (f_shadow == cram[f_probe] once the write sweep has passed the probe),
  under both Z3 and Boolector — the probe claim set as strengthened is
  still not k-inductive, so the three claims are NOT upgraded.
- A deeper probe BMC (target depth 600) was still solving at step 17 when
  the run was stopped; no counterexample was found. The filed wide-harness
  prove had already hit its 3000 s cap in the C5 package.

The three claims therefore keep their filed status
`bounded_verified_depth_4`. They are not marked proven.

### C7 qubit_pulse_sequencer zeroize — 2 claims

Strengthened model `qubit_pulse_sequencer_zeroize_strengthened_model.v`:
(1) restores the real design's `iaddr` wire, which the filed zeroize model
used undeclared and undriven (a model defect in the filed harness);
(2) adds auxiliary swept-state invariants. Attempts:

- Yosys `sat` BMC seq 6 on the strengthened model: three auxiliary
  invariants (p_act, m_act and state restrictions after the sweep) fail in
  the `sat` flow under both Yosys 0.33 and 0.72, while the same model
  passes smtbmc/Z3 BMC depth 6 and SBY `abc bmc3` depth 6 — an unresolved
  tool-flow discrepancy. The per-claim probe variants (readout, banks,
  imem probe, imem rdata, wave rdata) pass `sat` BMC seq 6.
- SBY prove (smtbmc Z3, depth 270): TIMEOUT at 3000 s — base case had
  reached about step 22, induction still solving.
- SBY prove (smtbmc Boolector, depth 60): OOM-killed after about 319 s
  (SBY DONE (ERROR, rc=16)) — base case had reached step 39, induction was
  trying step 25. No counterexample in any attempt.

The two claims therefore REMAIN `not_discharged`, exactly as filed. They
are not marked proven.

### Envelope — 4 claims

Strengthened copy `sol_lattice_envelope_strengthened_formal.v` adds the
auxiliary invariant that an ACCEPT verdict with eval_b set implies a
routable source and destination equal to my_addr. Retry (Yosys 0.72
`sat -tempinduct`, with `async2sync` and `chformal -lower`): the base case
was proven at induction lengths 1–11 and the induction step FAILED at
lengths 1–11; the run was then OOM-killed (6 GB shared memory limit)
during length 12. The filed run had failed steps at lengths 1–3 and was
still solving at length 4, so the strengthened setup reached further, but
the 4 claims are NOT upgraded: they keep their filed status
`bounded_verified_depth_30`.

## Regression re-runs (already-proven claims)

- lms_verify 8/8: still `proven_unbounded` — original C6 scripts run
  read-only: BMC depth 24 SUCCESS; temporal induction step proven at
  length 2.
- galactus_crypto control 9/9: still `proven_unbounded` — SBY copy of the
  filed `crypto_proof.sby`: BMC depth 8 PASS, prove PASS.
- qubit_pulse_sequencer opcode refusal 3/3, q9_control_fsm 9/9 and
  u9_bridge 9/9: still `proven_unbounded` — original C7 temporal-induction
  scripts re-run under Yosys 0.72 (`async2sync` / `chformal -lower` added
  for the 0.72 $check flow): induction step proven in all three
  (seq 16, 12 and 40 respectively).

## Toolchain note

Runs in this package were made with Yosys 0.33 (built-in `sat` prover) for
the C6 retries and lms regression, and with the OSS CAD Suite (Yosys
0.72+162, SymbiYosys, Z3 4.15.5, Boolector) for the SBY runs. Yosys 0.72's
`sat` flow needs `chformal -lower` (with `async2sync` first for clocked
assertion blocks) where 0.33 handled the $check cells directly; the
adapted scripts used are recorded in the results log.

## Files

- Strengthened formal copies: `ledger_hash_chain_strengthened_formal.v`,
  `aead_chacha20_poly1305_strengthened_formal.v`,
  `galactus_crypto_zeroize_probe_formal.v`,
  `qubit_pulse_sequencer_zeroize_strengthened_model.v`,
  `sol_lattice_envelope_strengthened_formal.v`
- Submodule stubs (copies of the filed stubs): `stub_sha256_core.v`,
  `stub_sha256_stream.v`, `stub_chacha20_core.v`, `stub_poly1305_core.v`,
  `stub_lms_verify.v`
- Proof scripts: `ledger_strengthened_*.ys`, `aead_strengthened_*.ys`,
  `envelope_strengthened_*.ys`, `pulse_zeroize_strengthened_*.ys`,
  `zeroize_probe.sby`, `zeroize_probe_boolector.sby`,
  `zeroize_probe_deepbmc.sby`, `pulse_zeroize_strengthened.sby`,
  `pulse_zeroize_boolector.sby`,
  `crypto_control_regression.sby`, `zeroize_probe_smt2.ys`,
  `crypto_control_smt2.ys`, `galactus_crypto_formal.v` (regression copy)
- `run_followthrough.py` — reruns the recorded solver jobs and rewrites
  the results log and summary JSON.
- `formal_proof_followthrough_results_2026-12-31.log` — solver evidence.
- `formal_proof_followthrough_summary_2026-12-31.json` — per-claim
  outcomes.
- `test_formal_proof_followthrough.py` — package consistency tests.
- `SHA256SUMS.txt` — hashes of the package files.

## Packaging

Write `SHA256SUMS.txt` only after directory navigation has been generated,
so the recorded `README.md` hash includes the generated navigation section:

1. From the repository root, run
   `python3 tools/repository/generate_directory_navigation.py`.
2. Then run `python3 tools/repository/generate_shareable_file_index.py`.
3. From this folder, hash every package file except `SHA256SUMS.txt`
   itself and write those hashes to `SHA256SUMS.txt`.

Paper/simulation only: nothing here flashes hardware, generates keys, or
deploys anything.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 33 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [aead_chacha20_poly1305_strengthened_formal.v](aead_chacha20_poly1305_strengthened_formal.v)
- [aead_strengthened_bmc.ys](aead_strengthened_bmc.ys)
- [aead_strengthened_induction.ys](aead_strengthened_induction.ys)
- [crypto_control_regression.sby](crypto_control_regression.sby)
- [crypto_control_smt2.ys](crypto_control_smt2.ys)
- [envelope_strengthened_bmc.ys](envelope_strengthened_bmc.ys)
- [envelope_strengthened_induction.ys](envelope_strengthened_induction.ys)
- [formal_proof_followthrough_results_2026-12-31.log](formal_proof_followthrough_results_2026-12-31.log)
- [formal_proof_followthrough_summary_2026-12-31.json](formal_proof_followthrough_summary_2026-12-31.json)
- [galactus_crypto_formal.v](galactus_crypto_formal.v)
- [galactus_crypto_zeroize_probe_formal.v](galactus_crypto_zeroize_probe_formal.v)
- [ledger_hash_chain_strengthened_formal.v](ledger_hash_chain_strengthened_formal.v)
- [ledger_strengthened_bmc.ys](ledger_strengthened_bmc.ys)
- [ledger_strengthened_induction.ys](ledger_strengthened_induction.ys)
- [pulse_zeroize_boolector.sby](pulse_zeroize_boolector.sby)
- [pulse_zeroize_strengthened.sby](pulse_zeroize_strengthened.sby)
- [pulse_zeroize_strengthened_bmc.ys](pulse_zeroize_strengthened_bmc.ys)
- [pulse_zeroize_strengthened_induction.ys](pulse_zeroize_strengthened_induction.ys)
- [qubit_pulse_sequencer_zeroize_strengthened_model.v](qubit_pulse_sequencer_zeroize_strengthened_model.v)
- [README.md](README.md)
- [run_followthrough.py](run_followthrough.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_envelope_strengthened_formal.v](sol_lattice_envelope_strengthened_formal.v)
- [stub_chacha20_core.v](stub_chacha20_core.v)
- [stub_lms_verify.v](stub_lms_verify.v)
- [stub_poly1305_core.v](stub_poly1305_core.v)
- [stub_sha256_core.v](stub_sha256_core.v)
- [stub_sha256_stream.v](stub_sha256_stream.v)
- [test_formal_proof_followthrough.py](test_formal_proof_followthrough.py)
- [zeroize_probe.sby](zeroize_probe.sby)
- [zeroize_probe_boolector.sby](zeroize_probe_boolector.sby)
- [zeroize_probe_deepbmc.sby](zeroize_probe_deepbmc.sby)
- [zeroize_probe_smt2.ys](zeroize_probe_smt2.ys)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
