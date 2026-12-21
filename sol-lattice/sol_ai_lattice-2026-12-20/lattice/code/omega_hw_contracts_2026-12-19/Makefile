CC ?= cc
CFLAGS ?= -std=c99 -Wall -Wextra -Werror -O2 -I.
SANFLAGS ?= -fsanitize=address,undefined -fno-omit-frame-pointer
PYTHON ?= python3
BUILD_DIR ?= build
.PHONY: check-rulings test-c test-ledger test-contracts test-py drift-check verify clean clean-tests
check-rulings: test-c test-py drift-check
test-c: $(BUILD_DIR)/test_omega_contracts $(BUILD_DIR)/test_sol_barrier_ledger
	./$(BUILD_DIR)/test_omega_contracts
	./$(BUILD_DIR)/test_sol_barrier_ledger
$(BUILD_DIR)/test_omega_contracts: omega_hw_contracts.c test_omega_contracts.c omega_hw_contracts.h
	mkdir -p $(BUILD_DIR)
	$(CC) $(CFLAGS) $(SANFLAGS) omega_hw_contracts.c test_omega_contracts.c -o $@
$(BUILD_DIR)/test_sol_barrier_ledger: sol_barrier_ledger.c test_sol_barrier_ledger.c sol_barrier_ledger.h
	mkdir -p $(BUILD_DIR)
	$(CC) $(CFLAGS) $(SANFLAGS) sol_barrier_ledger.c test_sol_barrier_ledger.c -o $@
test-ledger: $(BUILD_DIR)/test_sol_barrier_ledger
	./$(BUILD_DIR)/test_sol_barrier_ledger
test-contracts: $(BUILD_DIR)/test_omega_contracts
	./$(BUILD_DIR)/test_omega_contracts
test-py:
	$(PYTHON) -m unittest test_omega_rulings -v
drift-check:
	$(PYTHON) verify_omega_drift.py
verify:
	sh verify_omega.sh
clean:
	rm -rf $(BUILD_DIR) __pycache__
clean-tests:
	rm -rf $(BUILD_DIR) __pycache__
