#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
BIT=${1:-build/sol_lattice_255_ulx3s_25mhz.bit}
if [ "${MB1364_VERIFIED:-0}" != "1" ]; then
  echo "FLASH_REFUSED MB1364 gate: set MB1364_VERIFIED=1 only after MB1364 bench sign-off" >&2
  exit 42
fi
if [ "${BRIAN_FLASH_ORDER:-0}" != "1" ]; then
  echo "FLASH_REFUSED Brian order gate: set BRIAN_FLASH_ORDER=1 only on Brian explicit flash order" >&2
  exit 43
fi
if [ ! -f "$BIT" ]; then
  echo "FLASH_REFUSED bitstream missing: $BIT" >&2
  exit 44
fi
python3 verify_flash_package.py
if [ "${FLASH_DRY_RUN:-1}" != "0" ]; then
  echo "FLASH_DRY_RUN_PASS gate open, hashes verified, no hardware touched"
  echo "To flash for real: FLASH_DRY_RUN=0 MB1364_VERIFIED=1 BRIAN_FLASH_ORDER=1 sh scripts/flash_ulx3s.sh"
  exit 0
fi
if command -v fujprog >/dev/null 2>&1; then
  exec fujprog "$BIT"
fi
if command -v openFPGALoader >/dev/null 2>&1; then
  exec openFPGALoader -b ulx3s "$BIT"
fi
echo "FLASH_REFUSED no fujprog or openFPGALoader found, nothing flashed" >&2
exit 45
