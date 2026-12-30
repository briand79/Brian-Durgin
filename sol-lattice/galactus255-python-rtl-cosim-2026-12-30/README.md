# Galactus-255 Python-to-RTL Co-Simulation Soak

Date: December 30, 2026 (America/Chicago)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Simulation only. No physical FPGA board was used or flashed.

## What this is

A live lockstep co-simulation in which the Omega-clean Python host driver talks directly to the compiled Option C `galactus255_board` RTL running in Icarus Verilog (`vvp`). Every register access travels over real 8N1 UART framing (`'W' addr d3 d2 d1 d0` -> `'K'`, `'R' addr` -> 4 big-endian bytes), and every count, latency and verdict in the results comes from that live run.

## Inter-process bridge

`tb_galactus255_cosim_bridge.v` wraps the unmodified Option C board RTL. It reads one ASCII command per line from standard input (`$fgets` on fd 0x80000000) and answers on standard output with lines starting `R `, flushing after each reply. Python starts `vvp` as a subprocess and waits for each reply before sending the next command, so the exchange is deterministic.

Commands: `STATUS`, `COLD`, `RSTN 0|1`, `PLL 0|1`, `STEP n`, `RUN n`, `WR addr data`, `RD addr`, `PIN token|gv|gc|gt|mesh 0|1`, `ENTROPY hex128`, `TOKLOAD file len`, `SOL hexbytes`, `WAITCRYPTO`, `QUIT`.

The bridge also contains a mode-0 SPI operator-token model that answers the real `tok_sclk`/`tok_mosi`/`tok_cs_n` pins with the PIN and a pre-signed HSS/LMS response, and measures the SPI clock period.

## Simulation fixtures (stated honestly)

- The ECP5 PLL is not modelled in simulation (the RTL ties `pll_lock` to 1 outside synthesis), so the bridge forces `dut.pll_lock` low for cold boot and releases it to show PLL-lock verification and the four-cycle reset release.
- The board boot entropy is a placeholder LFSR. Before provisioning, the bridge forces it to the test entropy `0123456789abcdef0011223344556677` that the public test-only operator signatures were generated with, so the real RTL verifier can check a genuine signature. The boot nonce read back from the RTL is checked.
- The UART runs at 4 Mbaud (12 core clocks per bit), the same setting as the existing board testbenches, to keep simulation time practical. The framing and protocol are unchanged.
- The key store and provisioning signature are loaded over the UART CRAM registers, exactly as a host would.
- `rtl_src/` is a byte-for-byte copy of `/workspace/galactus_fpga_option_c_2026-12-30/rtl/`; `vectors/op/` holds copies of the public test-only vectors.

## Soak phases

- a. Cold boot with reset held while the PLL is unlocked, PLL lock, four-cycle reset release (1110, 1100, 1000, 0000), ID and VERSION reads.
- b. 160 randomized UART writes and 160 read-backs over safe RW registers (seed 20261230).
- c. Signed provisioning and seal, refusal with no token, token insertion, operator authentication (op_cmd 0x05) over 4 MHz SPI.
- d. Eight authenticated Sol Lattice datagrams (accepted, Sol 0 source, Sol 0 destination, Law 0, Law 1, undeclared, plaintext, other node), NODE writes of Sol 0 and Act 256, and Eight Laws gate task submissions.
- e. Voltage, clock and temperature glitches, mesh break, blocked commands while tamper is latched, then full reset and recovery.

## Run

```
python3 -m pytest -q test_galactus255_cosim_soak.py
```

This recompiles the RTL, reruns the live co-simulation and rewrites `cosim_soak_results_2026-12-30.json` and `cosim_soak_log_2026-12-30.txt`.

## Results

pytest: 8 passed, 0 failed. Soak checks: 49/49 passed, 0 failed.

- RTL core cycles simulated: 3163735
- UART register transactions: 2549 (14530 bytes sent to the board, 3122 bytes returned)
- Sol Lattice datagram bytes captured by the board: 485
- UART transaction latency: min 729, median 729, max 842 core cycles (322 samples)
- SPI clock period measured: 250008 ps to 250008 ps (4 MHz nominal 250000 ps; the 8 ps offset is timescale rounding)
- Operator authentication result 0, cfg-unlock 1, AUTH_CNT 0x00010000
- Datagram verdicts: accepted 0x00, law0 0x1D, law1 0x1D, other_node 0x02, plaintext 0x14, sol0_destination 0x16, sol0_source 0x15, undeclared 0x20
- ENV_ACCEPTED 1, ENV_REFUSED 6 (the not-for-this-node verdict 0x02 is not counted as refused by the RTL)
- Omega hygiene: galactus255_cosim_soak.py: 0 hash chars, 0 comments, 0 docstrings, 0 dollar signs; test_galactus255_cosim_soak.py: 0 hash chars, 0 comments, 0 docstrings, 0 dollar signs

## Files and SHA-256

- `cosim.vvp` — `a62bb7934eda6f68294bc2041292bf53f4258c2c3f5022deb35b153207a12350`
- `cosim_soak_log_2026-12-30.txt` — `b3c8f836217098ac42ef5f82411426de6245fdd7a5aa4dd6982c36c1edca296a`
- `cosim_soak_results_2026-12-30.json` — `8e4c0517b563c0ccb4fa4b73ef8d1745e437accad408eb481d212d40159432dc`
- `galactus255_cosim_soak.py` — `58ac452172a1ce9c195ab48a8305ad476f51052a77fcac9f64721dfe12227850`
- `tb_galactus255_cosim_bridge.v` — `065719ac4d99d9bb641c5443269d323c3fee6f1a70a7232ab6ad6ec7261daaf8`
- `test_galactus255_cosim_soak.py` — `ed3bda36b36117a250c8998055eff63061df5cc9a93b6a8460a7db80d9be185b`
- `rtl_src/` (19 files) — combined digest `8c2280f346975de84d4c9d55c5190826499837418a085859e84c1b982c6622c0` over the per-file SHA-256 list
- `vectors/` (1055 files) — combined digest `a86d74843d94fa4d0eff9df9991668e18eea4e35c1329440f9b5fbf5b613d7a6` over the per-file SHA-256 list

`SHA256SUMS.txt` lists every file, including each RTL and vector file.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [cosim_soak_log_2026-12-30.txt](cosim_soak_log_2026-12-30.txt)
- [cosim_soak_results_2026-12-30.json](cosim_soak_results_2026-12-30.json)
- [galactus255_cosim_soak.py](galactus255_cosim_soak.py)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_galactus255_cosim_bridge.v](tb_galactus255_cosim_bridge.v)
- [test_galactus255_cosim_soak.py](test_galactus255_cosim_soak.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
