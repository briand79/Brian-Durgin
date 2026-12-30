#!/usr/bin/env bash
set -u
cd "$(dirname "$0")"
if [ "$#" -gt 1 ]; then
  echo "Usage: bash $0 [--chip|--board|--all|--core]" >&2
  exit 2
fi
MODE=${1:---all}
case "$MODE" in
  --chip|--board|--all|--core) ;;
  --help|-h)
    echo "Usage: bash $0 [--chip|--board|--all|--core]"
    exit 0 ;;
  *)
    echo "Unknown option: $MODE" >&2
    echo "Usage: bash $0 [--chip|--board|--all|--core]" >&2
    exit 2 ;;
esac
OUT=build_sim
mkdir -p "$OUT"

rc=0

check_result() {
  name=$1; log=$2; want_pass=$3; compile_rc=$4; run_rc=$5
  line=$(grep -E "^RESULT ${name} " "$log" 2>/dev/null | tail -1)
  p=$(printf '%s' "$line" | sed -n 's/.*pass=\([0-9]*\).*/\1/p')
  f=$(printf '%s' "$line" | sed -n 's/.*fail=\([0-9]*\).*/\1/p')
  if [ "$compile_rc" -ne 0 ]; then
    echo "FAIL ${name}: compile exit ${compile_rc}"; rc=1; return
  fi
  if [ "$run_rc" -ne 0 ]; then
    echo "FAIL ${name}: simulation exit ${run_rc}"; rc=1; return
  fi
  if [ -z "$line" ]; then
    echo "FAIL ${name}: no RESULT line"; rc=1; return
  fi
  if [ "$(grep -cE "^RESULT ${name} " "$log")" -ne 1 ] || ! printf '%s\n' "$line" | grep -Eq "^RESULT ${name} pass=${want_pass} fail=0( cycles=[0-9]+)?$"; then
    echo "FAIL ${name}: ${line} (expected pass=${want_pass} fail=0)"; rc=1; return
  fi
  if grep -qE '(^|[^A-Za-z])FAIL' "$log"; then
    echo "FAIL ${name}: FAIL marker in log"; rc=1; return
  fi
  echo "PASS ${name}: ${line}"
}

run_tb() {
  name=$1; src=$2; want=$3
  crc=0; rrc=0
  iverilog -g2005 -I tb -I rtl -o "$OUT/${name}.vvp" "$src" rtl/*.v > "$OUT/${name}.compile.log" 2>&1 || crc=$?
  if [ "$crc" -eq 0 ]; then
    vvp -n "$OUT/${name}.vvp" > "$OUT/${name}.log" 2>&1 || rrc=$?
  else
    cat "$OUT/${name}.compile.log"
    : > "$OUT/${name}.log"
    rrc=1
  fi
  if [ "$crc" -eq 0 ]; then
    cat "$OUT/${name}.compile.log"
    grep -E "^RESULT ${name} " "$OUT/${name}.log" || true
  fi
  check_result "$name" "$OUT/${name}.log" "$want" "$crc" "$rrc"
}

run_chip() {
  echo "== Galactus-255 Hardened v2 chip simulation =="
  run_tb tb_hardening_v2 tb/tb_hardening_v2.v 147
}

run_core() {
echo "== Galactus-255 Hardened v2 core regression testbenches =="
REG="sha256_core:5 ledger_hash_chain:17 eight_laws_gate:28 redteam_monitor:31 sol_lattice_envelope:37 qubit_pulse_sequencer:28 sha256_stream:19 chacha20_poly1305:23 lms_verify:22 sol_lattice_aead_rx:12 galactus_crypto:41 galactus255_board:8 galactus255_top:53 redteam_campaign:12 cdc_option_c:593"
for item in $REG; do
  t=${item%%:*}; want=${item##*:}
  run_tb "tb_$t" "tb/tb_$t.v" "$want"
done
if [ -f "$OUT/tb_redteam_campaign.log" ]; then
  grep -h "REDTEAM_CAMPAIGN" "$OUT/tb_redteam_campaign.log" || true
  grep -q "REDTEAM_CAMPAIGN defended=56/56" "$OUT/tb_redteam_campaign.log" || { echo "FAIL tb_redteam_campaign: defended count"; rc=1; }
fi

}

run_board() {
echo "== Galactus-255 virtual board simulation =="
crc=0; rrc=0
iverilog -g2012 -I rtl -o "$OUT/tb_virtual_board_trace.vvp" tb/tb_virtual_board_trace.v rtl/*.v > "$OUT/tb_virtual_board_trace.compile.log" 2>&1 || crc=$?
if [ "$crc" -eq 0 ]; then
  vvp -n "$OUT/tb_virtual_board_trace.vvp" +ROOT=. > "$OUT/tb_virtual_board_trace.log" 2>&1 || rrc=$?
else
  cat "$OUT/tb_virtual_board_trace.compile.log"
  : > "$OUT/tb_virtual_board_trace.log"
  rrc=1
fi
if [ "$crc" -eq 0 ]; then
  cat "$OUT/tb_virtual_board_trace.compile.log"
  grep -E "^RESULT tb_virtual_board_trace " "$OUT/tb_virtual_board_trace.log" || true
fi
check_result tb_virtual_board_trace "$OUT/tb_virtual_board_trace.log" 113 "$crc" "$rrc"

}

case "$MODE" in
  --chip) run_chip ;;
  --board) run_board ;;
  --all) run_chip; run_board ;;
  --core) run_core ;;
esac

if [ "$rc" -eq 0 ]; then
  echo "CI SIMULATIONS: ALL PASS"
else
  echo "CI SIMULATIONS: FAILURE"
fi
exit "$rc"
