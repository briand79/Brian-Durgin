# Omega Bundle Runner — package dated 2026-12-19; validation updated 2026-12-21

## Latest validation

Run from this directory:

```sh
python3 -m unittest -v test_omega_bundle_runner
python3 omega_bundle_runner.py --out-dir ./omega_stage
```

On 2026-12-21, all 17 Python tests passed. The full dry run staged 8 files and
passed manifest verification, the Gateway drift check, nftables structural
validation, Verilator lint, RTL simulation, Yosys synthesis, nextpnr
placement-and-routing and the 25 MHz timing gate. All 39 I/O assignments passed the pin-map check;
the routed minimum Fmax was 193.05 MHz with zero timing violations. The
runner records the required flash refusal; no flash was attempted. Its timing
parser accepts both nextpnr's `achieved` field and the legacy `max_freq` field.

The nine previously invalid sites are now assigned to the corrected CABGA381
sites recorded in Flash-Fix: `dac_valid=C11`, `adc_valid=A11`, `tdm_oe=B10`,
`bus_contention_o=C10`, `pwr_ok=A7`, `native_bypass=C7`, `trig_strobe=A6`,
`adc_fault_o=B6`, and `dac_overrun_o=A5`. The rest of the Omega pin profile
remains unchanged. The validator rejects missing, unexpected, duplicate, or
changed assignments, and PNR runs without `--lpf-allow-unconstrained`.

## Reports and comparisons

`--verify-only --strict-manifest --json-report <path>` verifies the staged
manifest without running drift, nftables or FPGA checks. `compare-report`
compares reports; additions/removals require their corresponding
`--allow-new-artifacts` or `--allow-removed-artifacts` option. Use
`--require-unchanged` to reject changes to existing artifacts and
`--exit-code-on-drift` to select a drift exit code. The unit tests cover these
options, tampering, fail-closed manifest checks and timing thresholds.

## Limits

- The nftables step is check-only/structural; rules are never loaded.
- The LPF is complete for the CABGA381 device and passes constrained PNR.
  Physical board connector wiring is still unverified; do not use a bitstream
  on hardware until that wiring is checked.
- The flash operation is refused by design. No board was flashed or physically
  tested.
- Keys remain USER_SUPPLY; real nodes, deployment, fabrication and independent
  audit remain out of scope. The recorded WireGuard subnet is 10.99.0.0/16;
  10.255.0.0/16 is retired. The bundle is paper/simulation only.
