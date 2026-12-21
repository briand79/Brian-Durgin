# Board place-and-route rerun — galactus255_board — 2026-12-19

Brian order 2026-12-19 19:51 CST: attempt the long-open board P&R rerun.
Paper/simulation only. Nothing flashed, ordered, fabricated, or posted.
Designs and rulings are Brian's; code by Muse under his orders.
No master-file edit. Film untouched.

## Why this was still open

The galactus255_board place-and-route rerun has been the one unconfirmed
gap since 2026-12-15: earlier attempts were cancelled or unverified, and
the A140 wrapper sources (galactus255_ulx3s_top.v + ulx3s_a140.lpf) do not
survive locally — only the A140 report does. The A101 unconstrained run
(nextpnr 0.6, Yosys 0.52, 50 MHz target, routed fmax 52.14 MHz) stood as
reference, labelled by its own record "unconstrained-pin timing evidence
only; not a board-ready bitstream."

## What was run today (fresh, logs saved in this package)

Source of record used: the galactus255_fixed package
(Q9_U9_BRIDGE_FIX_2026-12-15), RTL byte-identical (md5 checked):
sha256_core, sync_fifo, eight_laws_gate, redteam_monitor,
ledger_hash_chain, qubit_pulse_sequencer, sol_lattice_envelope,
galactus255_top, galactus255_board. Its Makefile of record runs P&R with
no LPF (--lpf-allow-unconstrained); that stance is kept and stated.

### Run A — system tools
- Yosys 0.33 (git 2584903a060), synth_ecp5 -top galactus255_board, exit 0, 105 s
- nextpnr-ecp5 0.6-3build5, --85k --package CABGA381 --speed 6,
  --freq 25, --lpf-allow-unconstrained, exit 0, 323 s
- Routed fmax 48.29 MHz — PASS at 25.00 MHz, 0 errors
- LUT4 25,063 (logic 22,123 / carry 2,196 / RAM 496 / RAMW 248),
  DFF 7,546, DP16KD 32, TRELLIS_IO 166/365
- Critical path: sequencer imem BRAM output path (u_top.u_seq.imem)

### Run A2 — OSS CAD Suite 2026-12-12 (the A140/GAP2 stack)
- Yosys 0.71+243, same synth script, exit 0
- nextpnr-ecp5 0.11.1-163-g37888f6a, --router router2, same device/freq
  stance, exit 0, 132 s
- Routed fmax 45.95 MHz — PASS at 25.00 MHz, 0 errors
- LUT4 13,721, TRELLIS_COMB 14,253, DFF 7,546, DP16KD 32, TRELLIS_IO 166
- Critical path: ledger hash_mem BRAM output path (u_top.u_ledger.hash_mem)

### Run B — corrected-LPF design, rerun as the pin-side confirmation
The corrected CABGA381 LPF of record (ulx3s_v20.lpf, 2026-12-19 pin fix)
belongs to sol_lattice_255_top + u9_bridge, not to galactus255_board —
no LPF with galactus255_board port names exists in the record.
- Yosys 0.33 synth, exit 0; nextpnr-ecp5 0.6-3build5, --85k CABGA381
  speed 6, --freq 25, --lpf ulx3s_v20.lpf (corrected), exit 0
- Routed fmax 156.13 MHz — PASS at 25.00 MHz, matching the 2026-12-19
  record exactly (156.128 MHz in the report JSON)
- Unconstrained IO: none (no unconstrained warnings; all 39 sites located)
- TRELLIS_IO 39/365; ecppack 1.4-2build4 --compress exit 0:
  sol_lattice_255_top.bit 283,901 B,
  SHA-256 6465a556b2eade02fd339a6050c361939ec07ff6c90a6ca551634ae9838d95e5
  (paper artifact only — NOT flashed; MB1364 gate stands)

## Reading the numbers honestly

- Both galactus255_board runs PASS 25 MHz with wide margin on two
  independent tool stacks. DFF (7,546), BRAM (32) and IO (166) counts
  match the A101 record exactly on both stacks.
- LUT count differs by synth tool, not by design: Yosys 0.33 maps to
  25,063 LUT4; Yosys 0.71 maps to 13,721, close to A101's 14,053
  (Yosys 0.52). Same RTL, md5-verified.
- Runs A/A2 remain UNCONSTRAINED for pins, exactly like A101: no LOCATE
  constraints exist for galactus255_board in the record, so the router
  auto-placed all 166 IO. These are timing-evidence runs, NOT a
  board-ready bitstream, and no .bit was packed for them on purpose.
  A pin-constrained galactus255_board run still needs a board wrapper +
  LPF for its port names (the A140 wrapper is lost; rebuilding it is new
  design work, not a rerun).
- The 50 MHz question is unchanged: A101 passed 50 unconstrained
  (52.14); the A140 constrained wrapper failed 50 (30.00 post-route) and
  passed 25 (42.22). Nothing today changes that record.

## Gap status

CLOSED as far as a rerun can close it: galactus255_board P&R at 25 MHz
is now run fresh, twice, with full logs saved and filed. What remains
open is not the rerun — it is the missing pin-constrained wrapper for
galactus255_board, plus everything physical (fabrication, flashing,
hardware-born keys, real nodes), which stays closed by Brian's ruling.

## Files

- runA_board/ — RTL copies, synth.ys, synth log, netlist JSON,
  pnr log, pnr report JSON, textcfg
- runA2_oss/ — same, OSS stack
- runB_lpf/ — RTL copies, corrected ulx3s_v20.lpf, synth log, netlist
  JSON, pnr log, pnr report JSON, textcfg, packed .bit (paper only)
- logs/ — console logs for every step
- CHEAT_SHEET_BOARD_PNR_RERUN_2026-12-19.png — eye-checked summary
