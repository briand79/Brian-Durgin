# A_RTL — Full RTL Top, Acts/Bands/Eight Laws Gate, Hardened Security State

Plane Omega Prime / SOL Lattice. Brian Durgin's design, architecture and
rulings; RTL implementation written under his orders. Local package only:
nothing here is uploaded, fabricated, purchased, deployed, flashed or
posted. No keys or secrets are in this package; private keys remain born
only on Brian's own hardware (USER_SUPPLY).

## What changed vs the stub

The previous `sol_lattice_255_top` kept every ADC/DAC pin internal
(ADC data tied to `16'd0`, busy tied off) and looped the token SPI back
on itself (`tok_miso = tok_mosi`). This package replaces it:

- `rtl/sol_lattice_255_top.v` — full top. First port group is exactly
  the preserved 38-signal u9_bridge interface; the rest exposes the ADC
  pins (`adc_sd_db`, `adc_busy_a/b`, `adc_ch`, CONVST/CS/RD/RESET), DAC
  pins (`dac_busy_n`, SDI/SCLK/SYNC/LDAC/CLR/RESET), token status,
  act/law/quorum inputs and security status outputs.
- `rtl/sol_lattice_255_ulx3s_top.v` — wrapper exposing exactly the
  38-signal interface so `constraints/ulx3s_v20.lpf` (copied unchanged,
  25.000 MHz, clk on G2) applies as-is. Extra top ports are tied to
  fail-safe defaults there (Act 0 = Sol, no signature, no votes), so the
  gate denies and the bridge stays off — fail closed by design. On the
  custom board, instantiate the full top and add board LOCATE entries
  for the extra ports; the ULX3S LPF alone does not constrain them.
- `rtl/u9_bridge.v` — copied unchanged from CHIP_PINS_BOARD_FIXED
  (md5 `0f1830cbc1c193a98577787714ab70be`), as is the LPF
  (md5 `5f7ac5c834e9580f9346e18f40ce22f2`).
- `rtl/token_spi_slave.v` — real SPI slave (mode 0, 32-bit frames)
  replacing the loopback. MOSI: cmd / act[8:0] / action_law / critical /
  read_only / loopback_req. MISO returns a status word (magic `A5`,
  allow, loopback_allow, deny_reason, top violated law, band, quorum,
  tamper, zeroized, security state) during the next frame. Short frames
  are discarded with `frame_error`; no partial command is presented.

## Acts, bands, Eight Laws (in RTL)

- `rtl/act_band_decode.v`: Act 0 = Sol, never routable. Acts 1–15
  Command, 16–95 Monitoring, 96–165 Intervention, 166–215 Restoration,
  216–245 Protection, 246–255 Science (255 is Science). Act 256 = ZERO /
  loopback only, never a Command node. Acts 257–511 invalid, fail
  closed. ALL_STOP is a separate input everywhere, never an act address.
- `rtl/eight_laws_gate.v`: Laws 0–8, lower number wins. Any
  `law_viol[i]` denies and the lowest violated law is reported; an
  action's claimed law never excuses a violation. Law 2 signature
  required for routable actions except read-only Monitoring/Science.
  Law 7 (succession) requires `congress_auth` — no authorisation has
  been obtained, input defaults low. Law 8 (final command) accepted
  only at Act 8. Critical actions require the 7-of-11 quorum.
  Deny reasons are enumerated in the source (1 ALL_STOP, 2 Sol,
  3 invalid, 4 loopback-not-requested, 5 law violation, 6 signature,
  7 Law 7, 8 Law 8, 9 quorum, 10 malformed law).

## Security-state hardening

- `rtl/quorum_7of11.v`: exact-integer 7-of-11. Votes are carried true,
  complemented, and with even parity; any mismatch fails closed, so one
  stuck/flipped vote line cannot manufacture a quorum.
- `rtl/security_state.v`: security state stored true + complemented +
  parity. A mismatch reads back as LOCKED, raises tamper, and starts
  zeroize. The secret store is an 8×32-bit placeholder register file —
  no real keys are loaded by this RTL.
- Zeroize overwrites every word with zero, then verifies readback
  all-zero before asserting `zeroized_o`. `zeroize_pending` and the
  wipe index are deliberately **not cleared by `rst_n`**: asserting
  reset mid-wipe pauses the wipe, and on release it resumes from the
  retained index and runs to completion and verification. Reset cannot
  cancel or shorten a zeroize. Limit, stated plainly: a full power
  cycle re-initialises the FPGA; surviving that is a board/power-domain
  matter, not something this RTL claims.
- Tamper sources at top: glitch (volt/clk/temp), mesh/power loss after
  first healthy sighting, vote-encoding corruption, state corruption.
  The bridge runs only while hardware checks pass, the gate allows the
  current act, ALL_STOP is clear, no zeroize is pending, and the
  security state is consistent.

## CDC

- `rtl/cdc_sync.v`: two-flop `sync2` for levels, toggle `sync_pulse`,
  async-assert/sync-deassert `reset_sync`.
- Every asynchronous top input (glitch, mesh, power, bypass, ALL_STOP,
  zeroize request, signature, Congress auth, ADC/DAC busy, token SPI)
  enters through `sync2` with fail-safe INIT values. Token SCLK is
  sampled in the 25 MHz domain (no SCLK-clocked logic), so keep
  `tok_sclk` ≤ 2.5 MHz unless replaced by a source-synchronous design.
- `dac_valid`/`trig_strobe` are synchronised and `tdm_bus`/`tdm_ch`/
  `trig_ch` are delayed the same two cycles to stay aligned; the host
  must hold data across the strobe (original bridge contract) and
  strobes must be at least one 25 MHz period wide to be sampled.
- Synthesis note: keep each `sync2` register pair adjacent and exempt
  from retiming; the LPF already carries `BLOCK ASYNCPATHS`.

## Build / test

```
make test        # static checks + all testbenches (iverilog) + yosys if present
make static      # Python static checks only
make synth       # yosys synth_ecp5, ULX3S wrapper
make bitstream   # yosys -> nextpnr-ecp5 -> ecppack (scripts/build_bitstream.sh)
```

`scripts/build_bitstream.sh` checks for `yosys`, `nextpnr-ecp5` and
`ecppack` first and exits with a plain "MISSING TOOL" message if any is
absent — it never fabricates a bitstream. It produces a local `.bit`
file only; it does not flash anything.

Testbenches: `tb_u9_bridge` (carried over unchanged),
`tb_act_band_laws` (exhaustive decode 0–511 + gate priority cases),
`tb_security_quorum` (exhaustive 2048 vote vectors, encoding faults,
state corruption, zeroize incl. reset mid-wipe), `tb_cdc`,
`tb_top` (gate, token frames incl. loopback/Sol/short-frame, ADC and
DAC pin activity, ALL_STOP, glitch tamper zeroize).

## Honest limits

- Simulation/synthesis source only. No board was built, no bitstream
  flashed, no timing closure claimed unless a PnR log in `logs/` says
  so for this exact source.
- Signature verification itself (ML-DSA-87) is outside this RTL;
  `sig_ok` is an input from the external verifier, fail-closed low.
- The Eight Laws gate enforces the priority/encoding rules above; it
  does not sense the real world — `law_viol` comes from the system
  above this chip. A143's caution stands: sound as a priority gate,
  not yet a proven real-world decision system.
- Law 7 remains unauthorised; `congress_auth` must stay low until
  Congress authorises the USB steward handoff.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 5 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [A_RTL/](A_RTL/README.md)
- [constraints/](constraints/README.md)
- [rtl/](rtl/README.md)
- [scripts/](scripts/README.md)
- [tb/](tb/README.md)

## Manifest

- [A_RTL_ADDENDUM_2026-12-15.md](A_RTL_ADDENDUM_2026-12-15.md)
- [Makefile](Makefile)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
