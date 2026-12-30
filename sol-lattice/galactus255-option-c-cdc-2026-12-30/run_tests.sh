#!/usr/bin/env bash
# Runs every self-checking testbench with Icarus Verilog (in parallel) and writes results/test_summary.txt.
# Phase 1 benches + phase 2 crypto / operator-chip / AEAD / board benches.
set -u
cd "$(dirname "$0")/.."
mkdir -p results build_sim
TBS="sha256_core ledger_hash_chain eight_laws_gate redteam_monitor sol_lattice_envelope qubit_pulse_sequencer \
     sha256_stream chacha20_poly1305 lms_verify sol_lattice_aead_rx galactus_crypto galactus255_board \
     galactus255_top redteam_campaign cdc_option_c"
JOBS=${JOBS:-6}
: > results/test_summary.txt
rc_all=0
for t in $TBS; do
  iverilog -g2005 -I tb -I rtl -o build_sim/$t tb/tb_$t.v rtl/*.v 2> build_sim/$t.err || { echo "COMPILE FAIL $t"; cat build_sim/$t.err; rc_all=1; }
done
run_one() { timeout 7200 vvp -n build_sim/$1 > results/tb_$1.log 2>&1 || echo "TIMEOUT/ERR $1" >> results/tb_$1.log; }
for t in $TBS; do
  [ -f build_sim/$t ] || continue
  while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do sleep 2; done
  run_one $t &
done
wait
tp=0; tf=0
for t in $TBS; do
  line=$(grep -E "^RESULT" results/tb_$t.log 2>/dev/null | tail -1)
  [ -z "$line" ] && line="RESULT tb_$t pass=0 fail=1 (no result line)"
  echo "$line" | tee -a results/test_summary.txt
  p=$(echo "$line" | sed -n 's/.*pass=\([0-9]*\).*/\1/p'); f=$(echo "$line" | sed -n 's/.*fail=\([0-9]*\).*/\1/p')
  tp=$((tp+${p:-0})); tf=$((tf+${f:-1}))
done
grep -h "REDTEAM_CAMPAIGN" results/tb_redteam_campaign.log | tee -a results/test_summary.txt
echo "TOTAL pass=$tp fail=$tf" | tee -a results/test_summary.txt
[ "$tf" -eq 0 ] && [ "$rc_all" -eq 0 ]
