#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SCI="${GALACTUS_ROOT:-$HERE/../galactus255-selfcontained-ci-2026-12-30}"
if [ -n "${GALACTUS_EDA_BIN:-}" ]; then
  IVERILOG="$GALACTUS_EDA_BIN/iverilog"
  VVP="$GALACTUS_EDA_BIN/vvp"
else
  IVERILOG="iverilog"
  VVP="vvp"
fi

WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/galactus_p0_alignment_XXXX")"
cleanup() { rm -rf "$WORKDIR"; }
trap cleanup EXIT

mkdir -p "$WORKDIR/tb/vec/p0"
cp "$HERE/p0_vectors/"*.hex "$WORKDIR/tb/vec/p0/"
cp "$HERE/p0_vectors/manifest.txt" "$WORKDIR/tb/vec/p0/"
cp "$SCI/tb/check.vh" "$SCI/tb/g255_test_params.vh" "$WORKDIR/"
cp "$HERE/tb_p0_alignment.v" "$WORKDIR/"

cd "$WORKDIR"
"$IVERILOG" -g2005 -I . -I "$SCI/tb" -o tb_p0_alignment.vvp tb_p0_alignment.v \
  "$HERE/sol_lattice_envelope.v" \
  "$SCI/rtl/sol_lattice_aead_rx.v" \
  "$SCI/rtl/aead_chacha20_poly1305.v" \
  "$SCI/rtl/chacha20_core.v" \
  "$SCI/rtl/poly1305_core.v"
"$VVP" -n tb_p0_alignment.vvp | tee tb_p0_alignment.log
grep -F "RESULT tb_p0_alignment pass=17 fail=0" tb_p0_alignment.log
