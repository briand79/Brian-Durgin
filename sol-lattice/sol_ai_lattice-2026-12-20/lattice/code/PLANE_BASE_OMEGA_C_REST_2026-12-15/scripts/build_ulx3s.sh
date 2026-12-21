#!/usr/bin/env bash
set -euo pipefail

TOP_MODULE="${TOP_MODULE:-sol_lattice_255_top}"
FREQ_MHZ="${FREQ_MHZ:-25}"
SEED="${SEED:-1}"
LPF_FILE="${LPF_FILE:-constraints/ulx3s_v20.lpf}"
BUILD_DIR="build/ulx3s"

mkdir -p "$BUILD_DIR"

bash scripts/run_tests.sh | tee "$BUILD_DIR/sim_regression.log"
verilator --lint-only -Wall -Wno-DECLFILENAME -Irtl rtl/*.v 2>&1 | tee "$BUILD_DIR/verilator_lint.log" || true
yosys -p "read_verilog -Irtl rtl/*.v; synth_ecp5 -top $TOP_MODULE -json $BUILD_DIR/q9p_ulx3s.json" | tee "$BUILD_DIR/yosys_synth.log"
nextpnr-ecp5 --85k --package CABGA381 --speed 6 \
  --json "$BUILD_DIR/q9p_ulx3s.json" \
  --lpf "$LPF_FILE" \
  --textcfg "$BUILD_DIR/q9p_ulx3s.config" \
  --report "$BUILD_DIR/ulx3s_timing_report.json" \
  --freq "$FREQ_MHZ" \
  --seed "$SEED" | tee "$BUILD_DIR/nextpnr_pnr.log"
ecppack --compress --input "$BUILD_DIR/q9p_ulx3s.config" --bit "$BUILD_DIR/q9p_ulx3s.bit"
sha256sum "$BUILD_DIR/q9p_ulx3s.bit" "$BUILD_DIR/q9p_ulx3s.config" "$LPF_FILE" > "$BUILD_DIR/BUILD_MANIFEST.sha256"

if [[ "${1:-}" == "--flash" ]]; then
    openFPGALoader -b ulx3s "$BUILD_DIR/q9p_ulx3s.bit"
elif [[ "${1:-}" == "--flash-persist" ]]; then
    openFPGALoader -b ulx3s -f "$BUILD_DIR/q9p_ulx3s.bit"
fi