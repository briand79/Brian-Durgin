#!/bin/sh
set -e
cd "$(dirname "$0")"
python3 simulator/run_simulator.py
python3 -m unittest discover -s simulator -p "test_*.py"
python3 proofs/run_proofs.py
python3 -m unittest discover -s proofs -p "test_*.py"
make -C c_crypto clean test
make -C c_crypto clean
echo ALL_ADVANCED_CODING_PASS
