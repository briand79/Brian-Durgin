#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
mkdir -p build
python3 verify_lpf_pins.py constraints/ulx3s_v20.lpf
yosys -q -p "read_verilog rtl/u9_bridge.v rtl/sol_lattice_255_top.v; synth_ecp5 -top sol_lattice_255_top -json build/top.json" -l build/yosys.log
nextpnr-ecp5 --85k --package CABGA381 --json build/top.json --lpf constraints/ulx3s_v20.lpf --freq 25 --textcfg build/top.config --report build/timing.json >build/pnr.log 2>&1
ECPPACK=${ECPPACK:-ecppack}
if ! command -v "$ECPPACK" >/dev/null 2>&1; then
  if [ -x "$HOME/workspace/tools/bin/ecppack" ]; then
    ECPPACK="$HOME/workspace/tools/bin/ecppack"
  else
    echo "ECPPACK_MISSING install prjtrellis or set ECPPACK" >&2
    exit 3
  fi
fi
"$ECPPACK" --compress --freq 62.0 build/top.config build/sol_lattice_255_ulx3s_25mhz.bit
python3 verify_flash_package.py --write-sums
echo "BITSTREAM_PASS build/sol_lattice_255_ulx3s_25mhz.bit"
