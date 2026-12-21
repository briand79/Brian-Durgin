# LPF Pin Fix + Nitrokey Count — 2026-12-19

Brian Durgin design, Muse code under his orders. Paper/simulation only. Nothing ordered, flashed, or deployed.

## The 9 bad pins — fixed
The bundle LPF used row-15 sites that do not exist on CABGA381. Replaced with the corrected 38-signal pinout of record (CHIP_PINS_BOARD_FIXED_2026-12-15), all unshared J1/J2 GPIO, LVCMOS33, clock G2 25 MHz:

| Signal | Bad | Fixed |
|---|---|---|
| dac_valid | F15 | C11 |
| adc_valid | G15 | A11 |
| tdm_oe | H15 | B10 |
| bus_contention_o | J15 | C10 |
| pwr_ok | K15 | A7 |
| native_bypass | L15 | C7 |
| trig_strobe | M15 | A6 |
| adc_fault_o | N15 | B6 |
| dac_overrun_o | P15 | A5 |

Also aligned tdm_bus/tdm_ch to the fixed pinout (shared SDRAM/ADC/USB sites moved off). Corrected LPF copied into OMEGA_BUNDLE_RUNNER constraints.

## Verified
- verify_lpf_pins.py: LPF_PINS_PASS — 39 sites, 9 bad replaced, 0 duplicates
- Yosys synth_ecp5: PASS
- nextpnr-ecp5 --85k --freq 25, corrected LPF: PASS, 0 errors, no unconstrained IO
- Timing: fmax 156.13 MHz, PASS at 25.00 MHz, violations 0
- Sim tb_u9_bridge: PASS
- Lint: 2 known waivers (UNUSEDPARAM CLK_HZ, UNUSEDSIGNAL shift_reg[23]) — named, not hidden
- Flash REFUSED — MB1364 gate, keys USER_SUPPLY

## Nitrokey count (paper)
- Bench: HSM 2 x2 + Nitrokey 3 x3 = 5 devices
- Full quorum: 11 seats, 7 required
- Remaining 6 seats type split: Brian ruling pending, not invented
- Nothing ordered/enrolled/provisioned

## Honest status
Paper/simulation. Fabrication, hardware-born keys, real nodes, deployment, independent audit next. SOC 2 not compliant.
