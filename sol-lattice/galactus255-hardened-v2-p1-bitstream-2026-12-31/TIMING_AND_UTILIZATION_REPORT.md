# Galactus-255 Hardened v2 + P1 timing and utilization

Date: December 31, 2026

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Target: Lattice ECP5-5G LFE5UM5G-85F-8BG381C, package CABGA381, speed grade 8.
Top module: `galactus255_board`.
Constraints: `constraints/ecp5_evn.lpf` (clk12 12 MHz, core clk 48 MHz).
Flow: Yosys `synth_ecp5`, nextpnr-ecp5 `--um5g-85k --package CABGA381 --speed 8 --freq 48 --seed 1`, `ecppack --compress`.

Simulation, synthesis, place-and-route, and bitstream packing only. No physical board was flashed.

## Achieved timing

| Metric | Value |
|---|---|
| Core Fmax | 67.29 MHz |
| Exact nextpnr achieved Fmax | 67.28569030761719 MHz |
| Constraint | 48.00 MHz |
| Timing result | PASS |

nextpnr-ecp5 reported: `Max frequency for clock '$glbnet$clk': 67.29 MHz (PASS at 48.00 MHz)`.

## Utilization

| Resource | Used | Available |
|---|---:|---:|
| Yosys LUT4 | 32,545 | 83,640 |
| TRELLIS_COMB | 41,119 | 83,640 |
| TRELLIS_FF | 25,733 | 83,640 |
| DP16KD block RAM | 37 | 208 |
| MULT18X18D DSP | 2 | 156 |
| EHXPLLL | 1 | 4 |
| TRELLIS_IO | 83 | 205 |

## Law 1 plant-life bit 6 synthesis verification

The bitstream was built from Hardened v2 RTL with the P1 overlays `rtl/eight_laws_gate.v` and `rtl/sol_lattice_envelope.v`.

- `eight_laws_gate.v` declares `E_PLANT_LIFE = 6` and maps `effects[E_PLANT_LIFE]` to Law 1 verdict `0x02`, final and latched.
- `sol_lattice_envelope.v` refuses datagrams with `eff[6]` as envelope code `0x1D`.
- Standalone Yosys `synth_ecp5` of `eight_laws_gate` retained `effects[6]` as a LUT4 input in the mapped netlist.
- Full-chip Yosys JSON `galactus255_hardened_v2_p1.json` retains source attribution into `rtl/eight_laws_gate.v` and `rtl/sol_lattice_envelope.v`.

RTL simulation against the exact P1 sources used for this bitstream:

| Testbench | Result |
|---|---|
| `tb_eight_laws_p1` | 40/40 PASS, 0 failures. Law 1 plant-life bit 6 denies with final latched `0x02`. |
| `tb_hardening_v2` | 147/147 PASS, 0 failures. |
| `tb_sol_lattice_envelope` | 39/39 PASS, 0 failures. |
| Envelope plant-life spot check | effects bit 6 refused as `0x1D`; a declared envelope without bit 6 accepted. |

## Bitstream

- Device header part string: `LFE5UM5G-85F-8CABGA381`
- Device ID: `0x81113043`
- `ecpunpack` then `ecppack --compress` round trip is byte-identical to the packed `.bit`.

## Tools

- Yosys 0.72+157 (git sha1 fab4e8ecc)
- nextpnr-ecp5 nextpnr-0.11.1-257-gad890a9a
- Project Trellis 1.4-94-g8e1feb3 (`ecppack`, `ecpunpack`)
- Icarus Verilog 14.0 (devel)
