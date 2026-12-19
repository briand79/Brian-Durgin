#!/bin/sh
set -eu
cd "$(dirname "$0")"
make check-rulings
mkdir -p build
cc -std=c99 -Wall -Wextra -Werror -O2 -I. -fsanitize=address,undefined sol_barrier_ledger.c test_sol_barrier_ledger.c -o build/test_sol_barrier_ledger
./build/test_sol_barrier_ledger
cc -std=c99 -Wall -Wextra -Werror -O2 -I. -fsanitize=address,undefined omega_hw_contracts.c test_omega_contracts.c -o build/test_omega_contracts
./build/test_omega_contracts
ls -1 omega_hw_contracts.h omega_hw_contracts.c test_omega_contracts.c sol_barrier_ledger.h sol_barrier_ledger.c test_sol_barrier_ledger.c omega_rulings.py test_omega_rulings.py verify_omega_drift.py verify_omega.sh Makefile > build/FILE_LIST.txt
if command -v shasum >/dev/null 2>&1; then
  shasum -a 256 $(cat build/FILE_LIST.txt) > SHA256SUMS
  shasum -a 256 -c SHA256SUMS
else
  sha256sum $(cat build/FILE_LIST.txt) > SHA256SUMS
  sha256sum -c SHA256SUMS
fi
