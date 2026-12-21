#!/bin/sh
set -u
cd "$(dirname "$0")/.."
mkdir -p build logs
fail=0

python3 scripts/static_check.py 2>&1 | tee logs/static_check.log
grep -q "^PASS static_check" logs/static_check.log || fail=1

python3 scripts/golden_model_check.py 2>&1 | tee logs/golden_model_check.log
grep -q "^PASS golden_model_check" logs/golden_model_check.log || fail=1

if ! command -v iverilog >/dev/null 2>&1; then
    if command -v verilator >/dev/null 2>&1; then
        echo "iverilog not found; running testbenches under Verilator --timing."
        echo "Note: tb_u9_bridge tristate (Z) checks need a 4-state simulator;"
        echo "under 2-state Verilator those 3 checks report as errors."
        run_vtb() {
            name="$1"; shift
            echo "== $name (verilator) =="
            rm -rf "build/vobj_$name"
            if verilator --binary --timing -Wno-fatal -Wno-EOFNEWLINE \
                    -Wno-DECLFILENAME -CFLAGS -std=c++20 \
                    --top-module "$name" -Mdir "build/vobj_$name" \
                    -o "$name" "$@" "tb/$name.v" \
                    > "logs/$name.verilator_build.log" 2>&1; then
                timeout 60 "build/vobj_$name/$name" 2>&1 | tee "logs/$name.log"
                grep -q "^PASS $name" "logs/$name.log" || fail=1
            else
                echo "FAIL $name (verilator build)"; fail=1
            fi
        }
        run_vtb tb_act_band_laws rtl/act_band_decode.v rtl/eight_laws_gate.v
        run_vtb tb_security_quorum rtl/quorum_7of11.v rtl/security_state.v
        run_vtb tb_cdc rtl/cdc_sync.v
        run_vtb tb_top rtl/cdc_sync.v rtl/act_band_decode.v \
            rtl/eight_laws_gate.v rtl/quorum_7of11.v rtl/security_state.v \
            rtl/token_spi_slave.v rtl/u9_bridge.v rtl/sol_lattice_255_top.v
        [ "$fail" -eq 0 ] && echo "ALL TESTS PASS (verilator)" || echo "TESTS FAILED"
        exit "$fail"
    fi
    echo "iverilog/verilator NOT FOUND: RTL simulation not run on this machine."
    [ "$fail" -eq 0 ] && echo "STATIC CHECKS ONLY: PASS" || echo "STATIC CHECKS: FAIL"
    exit "$fail"
fi

run_tb() {
    name="$1"; shift
    echo "== $name =="
    if ! iverilog -g2012 -o "build/$name.vvp" "$@" "tb/$name.v" \
            > "logs/$name.compile.log" 2>&1; then
        cat "logs/$name.compile.log"
        echo "FAIL $name (compile)"
        fail=1
        return
    fi
    timeout 60 vvp "build/$name.vvp" 2>&1 | tee "logs/$name.log"
    grep -q "^PASS $name" "logs/$name.log" || fail=1
}

run_tb tb_u9_bridge       rtl/u9_bridge.v
run_tb tb_act_band_laws   rtl/act_band_decode.v rtl/eight_laws_gate.v
run_tb tb_security_quorum rtl/quorum_7of11.v rtl/security_state.v
run_tb tb_cdc             rtl/cdc_sync.v
run_tb tb_top             rtl/cdc_sync.v rtl/act_band_decode.v \
                          rtl/eight_laws_gate.v rtl/quorum_7of11.v \
                          rtl/security_state.v rtl/token_spi_slave.v \
                          rtl/u9_bridge.v rtl/sol_lattice_255_top.v

if command -v yosys >/dev/null 2>&1; then
    echo "== yosys synth check (full top + ULX3S wrapper) =="
    rtl_sources=$(printf '%s ' rtl/*.v)
    yosys -q -p "read_verilog $rtl_sources; hierarchy -top sol_lattice_255_ulx3s_top; synth_ecp5 -top sol_lattice_255_ulx3s_top -json build/ulx3s_synth.json" \
        > logs/yosys_synth.log 2>&1 \
        && echo "PASS yosys_synth" || { echo "FAIL yosys_synth"; fail=1; }
else
    echo "yosys NOT FOUND: synthesis check not run."
fi

[ "$fail" -eq 0 ] && echo "ALL TESTS PASS" || echo "TESTS FAILED"
exit "$fail"
