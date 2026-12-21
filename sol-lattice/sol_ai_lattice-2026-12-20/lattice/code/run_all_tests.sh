#!/bin/sh
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

run_pytest_suite() {
    name="$1"
    directory="$2"
    test_file="$3"
    echo "== ${name} =="
    if [ ! -d "$directory" ]; then
        echo "missing suite directory: $directory" >&2
        exit 1
    fi
    if [ ! -f "${directory}/${test_file}" ]; then
        echo "missing suite test file: ${directory}/${test_file}" >&2
        exit 1
    fi
    cd "$directory"
    python3 -m pytest -q "$test_file"
    cd "$ROOT"
}

echo "== C system + Plane Base Omega + Verilog =="
make -C PLANE_BASE_OMEGA_C_REST_2026-12-15 test
run_pytest_suite "A152 simulation" "ALL_PAPERWORK_A152_2026-12-16" "test_a152.py"
run_pytest_suite "A151 readiness" "EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16" "test_readiness_check.py"
run_pytest_suite "A149 B network/crypto" "REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO" "test_b_network_crypto.py"
run_pytest_suite "A149 C storage" "REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE" "tests/test_storage.py"
run_pytest_suite "A149 D OS/AI/HIL" "REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL" "tests/test_d_os_ai_hil.py"
run_pytest_suite "A150 HIL/provider" "NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16" "tests/test_a150.py"
echo "ALL RUNNABLE TESTS PASS"
