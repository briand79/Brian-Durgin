#!/bin/sh
# build_engine.sh - build the Plane Base Omega C engine three ways and prove
# they agree: (1) the C package's own native test suites (unchanged),
# (2) the native bridge CLI, (3) the WebAssembly module shipped as base64
# inside sol_c_engine.js. Also verifies the C package files are untouched
# (sha256 before/after).
set -eu
cd "$(dirname "$0")"
CPKG="../sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15"
mkdir -p build

echo "== C package hashes (before) =="
sha256sum "$CPKG"/*.c "$CPKG"/*.h "$CPKG"/Makefile > build/cpkg_hashes_before.txt
cat build/cpkg_hashes_before.txt

echo "== Native baselines (C package's own suites, unchanged) =="
( cd "$CPKG" && make test-c && make test-plane )

echo "== Native bridge CLI =="
gcc -std=c99 -O2 -Wall -Wextra -I "$CPKG" \
  "$CPKG/sol_bottom_layers.c" "$CPKG/sol_os_net_zero_barrier.c" \
  "$CPKG/sol_hw_trust.c" "$CPKG/sol_plane_base_omega.c" \
  sol_engine_bridge.c sol_engine_cli.c -o build/sol_engine_cli

echo "== WebAssembly module (clang wasm32, freestanding) =="
EXPORTS=$(grep -o 'soleng_[a-z0-9_]*' sol_engine_bridge.c | sort -u | sed 's/^/-Wl,--export=/' | tr '\n' ' ')
clang --target=wasm32 -std=c99 -O2 -Wall -Wextra -nostdlib -I shim -I "$CPKG" \
  "$CPKG/sol_bottom_layers.c" "$CPKG/sol_os_net_zero_barrier.c" \
  "$CPKG/sol_hw_trust.c" "$CPKG/sol_plane_base_omega.c" \
  sol_engine_bridge.c shim/string.c \
  -Wl,--no-entry -Wl,--export-memory $EXPORTS -o build/sol_engine.wasm
ls -l build/sol_engine.wasm

echo "== Ship file: sol_c_engine.js (base64-embedded module) =="
node make_facade.js build/sol_engine.wasm sol_c_engine.js

echo "== Equivalence: native C vs WebAssembly C =="
node equivalence_test.js build/sol_engine_cli

echo "== C package hashes (after) =="
sha256sum "$CPKG"/*.c "$CPKG"/*.h "$CPKG"/Makefile > build/cpkg_hashes_after.txt
diff build/cpkg_hashes_before.txt build/cpkg_hashes_after.txt && echo "C package byte-identical"
