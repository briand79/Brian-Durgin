#!/bin/sh
set -e
cd "$(dirname "$0")"
echo "== C system + Plane Base Omega + Verilog =="
make -C PLANE_BASE_OMEGA_C_REST_2026-12-15 test
echo "== A152 simulation =="
(cd ALL_PAPERWORK_A152_2026-12-16 && python3 -m pytest -q test_a152.py 2>/dev/null || python3 test_a152.py)
echo "== A151 readiness =="
(cd EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16 && python3 -m pytest -q test_readiness_check.py 2>/dev/null || python3 test_readiness_check.py)
echo "== A149 B network/crypto =="
(cd REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO && python3 -m pytest -q test_b_network_crypto.py 2>/dev/null || python3 test_b_network_crypto.py)
echo "== A149 C storage =="
(cd REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE && python3 -m pytest -q tests/test_storage.py 2>/dev/null || python3 tests/test_storage.py)
echo "== A149 D OS/AI/HIL =="
(cd REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL && python3 -m pytest -q tests/test_d_os_ai_hil.py 2>/dev/null || python3 tests/test_d_os_ai_hil.py)
echo "== A150 HIL/provider =="
(cd NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16 && python3 -m pytest -q tests/test_a150.py 2>/dev/null || python3 tests/test_a150.py)
echo "ALL RUNNABLE TESTS PASS"
