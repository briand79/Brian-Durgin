CC ?= cc
CFLAGS ?= -std=c99 -Wall -Wextra -Werror -O2 -I.
PYTHON ?= python3
BUILD_DIR ?= build

.PHONY: check-rulings test-c test-py drift-check clean

check-rulings: test-c test-py drift-check

test-c: $(BUILD_DIR)/test_sol_hw_trust
	./$(BUILD_DIR)/test_sol_hw_trust

$(BUILD_DIR)/test_sol_hw_trust: sol_hw_trust.c test_sol_hw_trust.c sol_hw_trust.h
	mkdir -p $(BUILD_DIR)
	$(CC) $(CFLAGS) sol_hw_trust.c test_sol_hw_trust.c -o $@

test-py:
	$(PYTHON) -m unittest test_gateway_wireguard_10_99 test_omega_rulings

drift-check:
	$(PYTHON) verify_omega_drift.py

clean:
	rm -rf $(BUILD_DIR) __pycache__
