CC ?= cc
CFLAGS ?= -std=c99 -O2 -Wall -Wextra -Werror
.PHONY: check-rulings distclean realclean clean-all
check-rulings: test_sol_hw_trust test_sol_barrier_ledger test_omega_contracts
	./test_sol_hw_trust
	./test_sol_barrier_ledger
	./test_omega_contracts
	python3 verify_omega_drift.py
test_sol_hw_trust: test_sol_hw_trust.c sol_hw_trust.c
	$(CC) $(CFLAGS) -o $@ $^
test_sol_barrier_ledger: test_sol_barrier_ledger.c sol_barrier_ledger.c
	$(CC) $(CFLAGS) -o $@ $^
test_omega_contracts: test_omega_contracts.c omega_hw_contracts.c
	$(CC) $(CFLAGS) -o $@ $^
distclean:
	rm -f test_sol_hw_trust test_sol_barrier_ledger test_omega_contracts
	rm -rf omega_stage omega_reports
realclean: distclean
	rm -f SHA256SUMS
clean-all: realclean
	rm -rf build _omega_audit
