# Galactus-255 Option C adversarial fuzz and fault-injection suite (2026-12-30)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Simulation only. No physical board was used. The Option C RTL under `/workspace/galactus_fpga_option_c_2026-12-30/rtl/` and the baseline `/workspace/galactus_fpga/` were not modified; this suite compiles a local snapshot (`rtl_snapshot/`) plus the public test vectors copied into `vec/`.

## Result

| Campaign | Checks pass | Checks fail | Faults injected | Cycles in that run |
|---|---:|---:|---:|---:|
| A randomized corrupted UART frames | 39 | 0 | 588 | 902,878 |
| B operator token hot-pull during 4 MHz SPI | 97 | 0 | 61 | 8,092,627 |
| C PLL dropout and async reset mid-operation | 196 | 0 | 76 | 2,944,834 |
| D adversarial Sol Lattice datagram storm | 227 | 0 | 220 | 1,210,551 |
| E multi-pin glitch, mesh tamper and ADC fault storms | 147 | 0 | 129 | 725,578 |
| Campaign checks total | 706 | 0 | 1,074 | |

Each run also executed 7 setup/final checks (power-on reset held, 4-cycle release, signed provisioning seal, baseline UART read/write, and 3 end-of-run monitors), all passing. Counting that shared setup once, the total is 713 pass / 0 fail. Summing the five run RESULT lines, which each include their own setup, gives 741 pass / 0 fail.

Total simulated cycles across the five runs: 13,876,468.

Seeds: A 5eed0a01, B 5eed0b02, C 5eed0c03, D 5eed0d04, E 5eed0e05.

No hang was detected (hang_events 0), every UART response byte had a valid stop bit, and every checked reset release followed the 4-cycle chain 1111, 1110, 1100, 1000, 0000 (release_errors 0).

## Findings and edge cases

1. Campaign A: a truncated UART command desynchronizes the bridge. In 12 of 12 trials, after a truncated write or a lone 'R', the next clean ID read did not return 0x47323535. The UART command FSM has no inter-byte timeout, so the following command bytes are consumed as the missing address/data bytes. A full reset restored clean reads and writes every time. Random junk bursts that included 'W'/'R' bytes did not leave the bridge desynchronized in 12 of 12 trials (0 of 12 failed), because those bursts happened to complete the commands they started. This is a robustness limitation of the host protocol, not a safety bypass: no protected state was unlocked.
2. Campaign B: tok_present is checked only when OP_AUTH starts. Two of ten hot-pull trials (trial 5 and trial 8) still ended with result 0 and cfg-unlock granted. Trial 8 dropped and restored the token during the 37-byte request, before the token response, so the signed response was intact. Trial 5 dropped the token during response bytes around index 47-50, but the forced MISO level was 0 and every sampled expected bit in that window was also 0, so the response was not corrupted. Trials in which the absent window changed MISO bits ended with result 5 and no unlock. The RTL does not abort a session merely because the present pin drops; it rejects a corrupted response.
3. Campaign A diagnostic: uart_tx became X for 672 cycles when the host read WAVE_DATA (0x1B). The waveform RAM is uninitialized in simulation, so the read data is X. This is a simulation initialization artifact, not an X on the safety outputs. The end-of-run X check covers frozen, all-stop, zeroize, SPI and LED status bits 6:1 and reported 0.
4. Campaign E: a 1-clock voltage-glitch pulse was latched (frozen=1). Across 12 simultaneous fault storms there were 0 false clears, and a full reset cleared freeze, all-stop, zeroize and alert status.

## Method notes

- UART uses BAUD 4,000,000, i.e. 12 clocks per bit at 48 MHz, the same divisor as the existing board testbenches.
- The first provisioning uses the real signed SEAL command. After that, later `seal` calls in the testbench restore a snapshot of the crypto RAM, AEAD key, PIN salt/hash and boot nonce captured from that real seal, instead of repeating the long LMS verification. The snapshot is testbench state injection only; the RTL is unchanged.
- PLL lock is tied high in simulation, so PLL dropouts are injected with `force dut.pll_lock = 0`.
- Campaigns ran as five parallel `vvp` processes with `+CAMP=1` through `+CAMP=5`. The merged log concatenates those runs with PROGRESS lines removed.

## Reproduce

```
cd /workspace/galactus_test_fuzz_2026-12-30
iverilog -g2012 -o fuzz_final.vvp -I rtl_snapshot -s tb_galactus255_fuzz_fault rtl_snapshot/*.v tb_galactus255_fuzz_fault.v
for c in 1 2 3 4 5; do mkdir -p fin$c; ln -sfn ../vec fin$c/vec; (cd fin$c && vvp ../fuzz_final.vvp +CAMP=$c > camp$c.log 2>&1 &); done
```

A single run of all campaigns is `vvp fuzz_final.vvp` with no plusarg, but it repeats the same campaigns serially.

## SHA-256

```
e0900b904809a3f82a72d19b0aa19725cf024895724d88bc8056c7640d6b2e3c  tb_galactus255_fuzz_fault.v
e53aa8bed3a83d6bb2f046860e5efbb7018a12f3025e7e5907b0efb8f107526b  fuzz_fault_results_2026-12-30.log
d691e50116ac31e9c9ccf6a9af06435062b68dc9e8551c97fc8c3a42b61524dc  fuzz_fault_summary_2026-12-30.json
```

Option C RTL snapshot hashes:

```
9ba9ef04c9838c6fea9d645c35e57494e0014bfc42d6628182f4b5cb646182ff  rtl/galactus255_board.v
baee7eac347a853aadb0b01a6d6c97e8676ff5d55b7815fb0eb26eeabd04ff7e  rtl/galactus255_top.v
d3c777f565ea04a5f93453ba04561041254a41f9da7030bab7e72149e7f3a86d  rtl/redteam_monitor.v
60ac88b05798355a5301675c7828057ec7267fb545579dd9db6d4ed6350fb786  rtl/uart_bus_bridge.v
d28d6f78b5ef0c80deef93b51a55cf8f71c11bc3c97e9326357904211409b908  rtl/cdc_sync.v
```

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

- [fuzz_fault_results_2026-12-30.log](fuzz_fault_results_2026-12-30.log)
- [fuzz_fault_summary_2026-12-30.json](fuzz_fault_summary_2026-12-30.json)
- [README.md](README.md)
- [tb_galactus255_fuzz_fault.v](tb_galactus255_fuzz_fault.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
