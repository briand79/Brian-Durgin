# Galactus-255 full-stack co-simulation — C Omega core + chip model (2027-01-01)

The full stack running together: the **Plane Base Omega C core** (the C Omega
side, driven through the same library interface the C Omega command console
uses) acting **with the simulated chip** — the wired board top RTL from
PR #147 (`galactus255-top-aead-mldsa-2026-12-31/`, AEAD + ML-DSA-87
both-required admission at the envelope input) plus the Q9 advisory
fail-closed wrapper, all Verilated and driven through the bridge in this
package.

**Honest label:** this is a co-simulation of the designs on one host. The
chip is its RTL model, not silicon. Nothing is flashed. Test keys and filed
test vectors only — no real keys exist here (hardware key material is
USER_SUPPLY by design, and the C core's log line says exactly that).

## The stack as wired

```
C Omega side (C, linked from the package of record, unmodified)
  sol_bottom_layers.c / sol_os_net_zero_barrier.c / sol_hw_trust.c /
  sol_plane_base_omega.c
        |  library calls (the interface the C Omega console drives)
        v
src/cosim_main.cpp   scenario interpreter: executes scenario.txt, logs
                     every action and check with its actual value
        |
src/chip_bridge.cpp  the bridge: register bus protocol, CRAM provisioning,
                     operator-token sessions, packet streaming, ML-DSA-87
                     host window, Q9 wrapper clocking — direct ports of the
                     filed testbench harness tasks (top_harness.vh), so the
                     chip model is driven exactly as its own benches drive it
src/token_model.h    port of the filed SPI operator-token model
src/aead.h           RFC 8439 ChaCha20-Poly1305 host-side seal/open, proven
                     against the filed vectors before it seals anything
        |
        v
Vgalactus255_top     Verilated PR #147 wired board top (CI RTL + C1
                     ML-DSA-87 core + the two PR #147 files)
Vq9_advisory_failclosed   Verilated Q9 advisory wrapper (advisory only)
```

Inputs are read-only: the C package, the self-contained CI package (RTL,
register map, harness vectors), the C1 ML-DSA-87 package (vectors), the
PR #147 top package, the Q9 advisory package. All build products land in
this package's `build/`. The C Omega console package (PR #148,
`comega-simulator-os-2027-01-01`) drives the same C library interface from
its console; this bridge is the chip-side counterpart it plugs into.

Two wiring facts the run itself establishes:

- The chip's AEAD key is consumed in key-store byte order: `keystore.hex`
  holds the test key byte-reversed, and the bridge seals with the key in
  that order. The bridge proves its sealer first (step 1): the filed
  `pkt_t_ok`, `pkt_c_seq` and `pkt_c_final` tags verify and re-seal
  byte-for-byte identical.
- The filed `pkt_c_bcast.hex` is the red-team campaign's attacker-key
  forgery — it does not verify under the test key of record (step 1 logs
  this). For step 6 the bridge therefore seals its own genuine broadcast
  datagram with the test key (AEAD nonce 15, fresh), saved as
  `pkt_cosim_bcast.hex` so the run is reproducible byte-for-byte.

## The run

`scenario.txt` is the script; `test_cosim_chip_stack.py` reproduces
everything (baselines, build, run) and writes
`cosim_chip_stack_log_2027-01-01.txt` and
`cosim_chip_stack_results_2027-01-01.json`. Or by hand: `make run`.

Results of the filed run (2,642,719 chip cycles, 12 crypto commands,
DAC monitor: 4 samples on ch0, 0 bad):

| Step | Expected | Actual |
|---|---|---|
| 1 Boot | C core up (act 1, UDP 50255); chip ID 0x47323535, version 0x00020000, node 250; bridge AEAD reproduces the filed vectors | as expected — PASS |
| 2 Valid datagram | chip seals (CR result 0); C-composed envelope admitted with BOTH AEAD and a genuine ML-DSA-87 verdict held in the RTL (ENV code 0x00); C ledger records it at index 0 and verifies intact | as expected — PASS |
| 3 Refusals | AEAD-authenticated datagram with no ML-DSA-87 verdict refused by the RTL with V_AUTH 0x17; after a genuine verify, a tag-flipped datagram refused by the AEAD front end (refusal count 1) without consuming the held verdict — the next genuine datagram is admitted (accepted total 2) | as expected — PASS |
| 4 Quorum | 6 of 11 votes: chip quorum-met bit 0, C core quorum check refuses (SOL_ERR_STATE), critical task denied 0x0A, sequencer never runs (0 DAC samples). 7th vote: quorum-met 1, C core SOL_OK, task passes, sequencer runs (4 DAC samples) | as expected — PASS |
| 5 Q9 advisory | C core computes the Q9 diffusion word (simulation); the advisory wrapper passes the well-formed word through unchanged and drops the corrupted-checksum word as malformed (reason 3); a physical-hardware claim is refused SOL_ERR_HARDWARE. Advisory only — C Omega decides | as expected — PASS |
| 6 All-stop + zeroize | C-side all-stop; a genuine authenticated broadcast (both-required gate) raises the chip's all-stop (ENV 0x01, all_stop_o = 1, STATUS bit 3); further traffic refused 0x1F; C firmware zeroizes; chip zeroize (CR_CMD 8) completes | all-stop and traffic refusal as expected; zeroize completes in the crypto engine — **one check differs, finding F1 below** |

### Finding F1 — top-level STATUS ZEROIZED bit does not reflect a host-commanded zeroize

Expected (REGISTER_MAP.md, STATUS bit 4 = ZEROIZED): 1 after the
host-commanded zeroize. Actual: 0 (STATUS raw 0x0000100c). Everything else
about the zeroize is as designed: CR result 0, CR_STATUS zeroize-done
(bit 18) and zeroize-verified (bit 17) set, AEAD key-valid (bit 19) clear,
`sealed_o` drops to 0, and the chip ledger still verifies intact
afterwards. The reason is visible in the RTL: STATUS bit 4 is
`rt_zeroized`, the red-team monitor's own latch (`galactus255_top.v`
status concat), which `redteam_monitor.v` sets only on its own
severe-tamper zeroize and clears when all-stop clears. A CR_CMD zeroize
never sets it. The scenario keeps the register-map expectation, so step 6
records this one check as FAIL and the run carries it as a finding. The
designs are unchanged; the discrepancy is reported, not repaired here.

## Baselines (unchanged, re-run by the runner)

- C runner: `PASS test_sol_runner checks=315`
- Plane Base C tests: `PASS test_plane_base_omega checks=38`
- Board-top bench (PR #147 suite, top bench): 61/61

## Not in this run

- **Phase-fault RTL:** the RTL counterpart for `q9_phase_fault.py` had not
  merged to main when this run was built, so the phase-fault block is not
  part of the chip side here. (The Python model of record is
  `sol_ai_lattice-2026-12-20/q9/code/q9_phase_fault_correction_2026-12-19/`.)
- The C library's envelope is a simulation model without live AEAD sealing
  (real sealing is SOL_ERR_USER_SUPPLY by design). The bridge therefore
  carries the corresponding filed AEAD bench-of-record wire packet to the
  chip while the C side composes and ledgers the datagram in its model;
  step 6's broadcast is sealed by the bridge itself, as logged.
- No fabrication, no flashing, no real keys, no deployment — paper and
  simulation only, as with the rest of the system.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 8 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [src/](src/README.md)

## Manifest

- [cosim_chip_stack_log_2027-01-01.txt](cosim_chip_stack_log_2027-01-01.txt)
- [cosim_chip_stack_results_2027-01-01.json](cosim_chip_stack_results_2027-01-01.json)
- [Makefile](Makefile)
- [pkt_cosim_bcast.hex](pkt_cosim_bcast.hex)
- [README.md](README.md)
- [scenario.txt](scenario.txt)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_cosim_chip_stack.py](test_cosim_chip_stack.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
