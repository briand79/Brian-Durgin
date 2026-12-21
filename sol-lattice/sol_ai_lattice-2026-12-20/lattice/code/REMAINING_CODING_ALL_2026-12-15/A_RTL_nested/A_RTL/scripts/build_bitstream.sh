#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
TOP="${TOP:-sol_lattice_255_ulx3s_top}"
LPF="${LPF:-constraints/ulx3s_v20.lpf}"
FREQ="${FREQ:-25}"
SEED="${SEED:-1}"
OUT="${OUT:-build}"
mkdir -p "$OUT" logs

missing=0
for tool in yosys nextpnr-ecp5 ecppack; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "MISSING TOOL: $tool not found on PATH" >&2
        missing=1
    fi
done
if [ "$missing" -ne 0 ]; then
    echo "Bitstream NOT built: install the open-source ECP5 toolchain" >&2
    echo "(yosys, nextpnr-ecp5, prjtrellis/ecppack) and re-run." >&2
    exit 2
fi

rtl_sources=$(printf '%s ' rtl/*.v)
yosys -p "read_verilog $rtl_sources; synth_ecp5 -top $TOP -json $OUT/$TOP.json" \
    2>&1 | tee logs/yosys.log
nextpnr-ecp5 --85k --package CABGA381 --speed 6 \
    --json "$OUT/$TOP.json" --lpf "$LPF" \
    --textcfg "$OUT/$TOP.config" --report "$OUT/$TOP.timing.json" \
    --freq "$FREQ" --seed "$SEED" 2>&1 | tee logs/nextpnr.log
ecppack --compress --input "$OUT/$TOP.config" --bit "$OUT/$TOP.bit"
echo "Bitstream: $OUT/$TOP.bit (local file only, not flashed)"
