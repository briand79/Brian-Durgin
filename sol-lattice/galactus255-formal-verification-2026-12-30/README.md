# Galactus-255 Option C formal verification, 2026-12-30

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Real solver runs only: SymbiYosys SBY v0.72, Yosys 0.72+157, yosys-smtbmc with Z3 4.15.5. Sources were copied into /workspace/galactus_test_formal_2026-12-30. The Option C tree and the baseline tree were not modified; all 19 Option C RTL files still match the hashes recorded before the work.

## Proven, unbounded (BMC depth 30 plus k-induction, and cover)

- eight_laws_gate: a grant requires a pass, a verdict, and a submit; law 0 and law 1 denials are never granted; a prior final denial, any violation, no declaration, all-stop, frozen, no operator, and missing quorum each block a grant; reset clears outputs, counters, and the final-denial latch; the final-denial latch stays set until reset. Cover reached a grant, a law-0 denial, a prior denial, and reset after a latch.
- redteam_monitor, both SENSORS_SYNCED=0 and SENSORS_SYNCED=1: reset clears the latches; frozen and all-stop never self-clear; all-stop implies frozen; alert status is sticky until reset; zeroized is sticky until reset or an authorized resume; alert_count steps by 0 or 1 modulo 2^32; glitch_count does not decrease without resume; a freeze clear without the operator is refused; an all-stop clear without quorum is refused; a clear while a sensor is active is refused; zeroize occurs only on a severe event. With the internal synchronizer, a sensor held 4 cycles latches frozen, and a mesh break held 4 cycles latches all-stop. With pre-synced sensors, the same holds after 2 cycles. Cover reached authorized clears, mesh all-stop, and a refused clear.
- cdc_sync_2ff, INIT 0 and INIT 1: reset loads INIT; dout equals din sampled one edge earlier, which is the second rising edge after an input change.
- cdc_sync_3ff, INIT 0 and INIT 1: reset loads INIT; dout equals din sampled two edges earlier, which is the third rising edge after an input change.
- cdc_reset_sync: reset is asserted whenever release is low, and it is released only after 4 clean clock edges, and it stays released while release stays high.
- cdc_strobe_capture, STAGES 2 and 3, under the clean handshake (each phase held at least 2 core cycles, data stable from the strobe rise through capture): reset clears the capture; capture occurs exactly at the pipeline latency; captured data is the word present at the strobe rise; a pulse is not captured twice.

Zero combinational feedthrough on the 2FF and 3FF synchronizers is a Yosys netlist inspection, not an SMT proof: dout is connected to the last chain flop, and din feeds only the chain register input.

## Bounded result

- sol_lattice_envelope: BMC depth 34 passed for a_sol0_source_never_delivered, a_sol0_destination_never_delivered, a_deliver_only_for_routable_addresses, and a_reset_clears_delivery. Cover reached delivery and both Sol 0 refusals at step 33. The depth-40 prove run had a successful induction step and a passing cover, but its base case was stopped at step 34, so this is a bounded result, not an unbounded proof.

## Not discharged

- galactus255_top NODE register: the full-chip depth-12 run did not finish. A blackbox attempt did not remove the crypto logic and was stopped. A reduced model that cuts cfg_unlock into a free input reached cover for a Sol 0 write, an Act 256 write, and a legal node change, and its induction step succeeded, but BMC and the prove base case were stopped by the 900 second timeout while checking step 4, after steps 0 through 3 completed with no assertion failure. The top-level claims that node_addr is never Sol 0 or broadcast, and that Sol 0 and Act 256 writes never change node_addr, are therefore not proven.

## Scope notes

- eight_laws_gate does not check Sol 0 or Act 256. Its task_id is 8 bits, and cover c_grant_task_id_zero was reached, so task id 0 can be granted by that gate. Sol 0 refusal is the envelope property above.
- Act 256 is 0x100. node_addr is 8 bits, so it cannot store 256.
- No RTL safety counterexample was confirmed. Earlier harness failures came from observation ports and from input sampling at the clock edge, and were restated against history registers.

## Files

- formal_proof_results_2026-12-30.log  SHA-256 732611ef64eae6a3508b650789ff80d1bfd15d777821cf4d2534a7d588634f1f
- formal_proof_summary_2026-12-30.json  SHA-256 b246cc0bddf77f95080301bedc13f7666125a7c97e9aed169ceafaa169dee5fb

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [formal_proof_results_2026-12-30.log](formal_proof_results_2026-12-30.log)
- [formal_proof_summary_2026-12-30.json](formal_proof_summary_2026-12-30.json)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
