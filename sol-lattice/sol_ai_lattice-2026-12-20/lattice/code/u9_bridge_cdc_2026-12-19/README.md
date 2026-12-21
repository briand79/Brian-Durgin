# U9 Bridge CDC Simulation

This package adds RTL simulation coverage for the U9 bridge's two-flop
synchronizers. It is not a hardware test and cannot measure metastability
MTBF.

## Run

From this directory:

```sh
bash scripts/run_tests.sh
```

The script runs the base U9 bridge testbench and the CDC testbench. Both passed
on 2026-12-21:

- `PASS tb_u9_bridge`
- `PASS tb_u9_bridge_cdc`

No FPGA bitstream was produced or flashed by this test.
