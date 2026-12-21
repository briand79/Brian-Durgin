# Omega Bundle Runner — package dated 2026-12-19; validation updated 2026-12-21

## Latest validation

Run from this directory:

```sh
python3 -m unittest -v test_omega_bundle_runner
python3 omega_bundle_runner.py --out-dir ./omega_stage
```

On 2026-12-21, all 15 Python tests passed. The full dry run staged 8 files and
passed manifest verification, Gateway drift check, nftables validation, RTL
simulation, Yosys synthesis, nextpnr placement-and-routing and the 25 MHz
timing gate. The runner also records the required flash refusal; no flash was
attempted. Its timing parser accepts both nextpnr's `achieved` field and the
legacy `max_freq` field.

The dry-run LPF intentionally removes nine known-invalid CABGA381 sites
(`M15 H15 K15 L15 F15 P15 J15 G15 N15`) and permits those ports to remain
unconstrained. This validates the staged dry-run flow, not a fully constrained
physical pinout. The package LPF is not a hardware-ready pin map.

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
- The nine pin holes remain unconstrained in this bundle dry run. Verify the
  physical board connector map before using any bitstream on hardware.
- The flash operation is refused by design. No board was flashed or physically
  tested.
- Keys remain USER_SUPPLY; real nodes, deployment, fabrication and independent
  audit remain out of scope. The recorded WireGuard subnet is 10.99.0.0/16;
  10.255.0.0/16 is retired. The bundle is paper/simulation only.
