# Galactus-255 ECP5-5G Virtual Board Simulator

Date: December 30, 2026 (America/Chicago)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

**Cycle-accurate digital twin & RTL simulation — no physical FPGA board flashed.**

## Files

- galactus255_virtual_board.html — self-contained offline interactive simulator. Open it in a web browser; no network connection is required.
- board_sim_trace_2026-12-30.json — recorded signals, checks, and transactions from Icarus Verilog.
- tb_virtual_board_trace.v — board-level testbench for the verified Option C RTL.
- README.md — this document.

The recorded run passed **113/113 checks, with 0 failures**, over **744,741 core clock cycles**. It covers power-on reset, reset and PLL-loss assertion without a clock, four-cycle synchronous reset release, operator-token insertion and 4 MHz SPI mode-0 reading, UART register reads and writes, authenticated and refused Sol Lattice datagrams, Sol 0 and Act 256 restrictions, Eight Laws checks, ADC capture, and glitch and mesh-tamper responses.

## Using the simulator

Interactive controls include reset and PLL switches, eight active-low board LEDs, the operator token, glitch and mesh inputs, Sol Lattice datagrams, ADC samples, and the UART console. Controls queue transactions; use single-step, continuous running, or **Complete queued transaction** to advance them.

The interactive model follows the CDC and control logic, while simplifying authentication and cryptographic processing. **Replay Real iverilog Trace** plays the embedded recorded RTL snapshots. Both modes drive the same board diagram and register display.

Act 0–255 are represented by the envelope when routed. Act 256 is local loopback only. The zero-barrier check is observation-only and refuses control and SCADA requests.

## Reproducing the RTL trace

From this package directory, set BOARD to the directory containing the Option C FPGA project:

    BOARD=/path/to/galactus_fpga_option_c_2026-12-30
    mkdir -p build_sim
    iverilog -g2012 -I "$BOARD/rtl" -o build_sim/trace.vvp tb_virtual_board_trace.v "$BOARD"/rtl/*.v
    vvp -n build_sim/trace.vvp +ROOT="$BOARD"

The testbench needs the project's existing test-only provisioning files under tb/vec/op/. The default ROOT is ../galactus_fpga_option_c_2026-12-30. Raw output is written to build_sim/raw_trace.txt. The final summary should be:

    RESULT tb_virtual_board_trace pass=113 fail=0 cycles=744741

The board's default UART rate is 115,200 baud. The recorded test accelerates UART to 4,000,000 baud to reduce simulation time; the interactive simulator supports both rates. SPI remains at 4 MHz.

In RTL simulation, the core runs directly from the testbench clock at 48 MHz instead of passing through the synthesis-only PLL, which takes the physical board's 12 MHz input to 48 MHz. The testbench controls pll_lock.

The testbench preloads public test-only provisioning data into crypto RAM and then starts sealing through UART. Its virtual operator-token session returns a short response header with a deliberate signature-length mismatch, verifying the SPI transfer without granting authentication. It also advances the heartbeat counter once to observe LED 0. None of these fixtures changes the source RTL.

The JSON replay preserves selected cycle windows and checkpoints, with original cycle numbers and timestamps. Each frame contains cycle, time in nanoseconds, scenario number, an array of values ordered by columns, and an array of events. Full checks and transactions are stored separately in the same file.

## Prior Option C verification

| Item | Recorded result |
|---|---|
| Verilog checks | 929/929 |
| Python HIL tests | 27/27 |
| ECP5-5G post-route Fmax | 60.96 MHz |
| Flip-flops | 25,701 / 83,640 |
| LUT4 | 32,643 |

## Record alignment

- Bands: Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration 166–215, Protection 216–245, Science 246–255. Act 0 is Sol and is never routable; Act 256 is local loopback only.
- Admission (board-top ruling, 2026-12-31): a datagram is admitted only when BOTH the AEAD verdict AND the ML-DSA-87 verdict pass. In this simulator both verdicts are modeled — no real ML-DSA cryptography runs here.
- Naming: SOL Lattice, Plane, Quantum Nine Prime, Plane Base Omega, Plane Omega Prime are the current names for these systems.

## SHA-256

| File | SHA-256 |
|---|---|
| galactus255_virtual_board.html | cf465ba91034b2786929d670ea8603cf9fa4ba9a7f9758d14e3532bf6ba06996 |
| board_sim_trace_2026-12-30.json | 1840adae96e2e8e96fce3e2390cd6226ec49fcca2166fd6016f9410b84763684 |
| tb_virtual_board_trace.v | e533cc9b01cc1ea99ccc5fc3c42ef364afe893958694409462410b2702d4ca4d |

README.md cannot contain its own final hash; its SHA-256 is recorded separately during transfer verification.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [board_sim_trace_2026-12-30.json](board_sim_trace_2026-12-30.json)
- [galactus255_virtual_board.html](galactus255_virtual_board.html)
- [README.md](README.md)
- [tb_virtual_board_trace.v](tb_virtual_board_trace.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
