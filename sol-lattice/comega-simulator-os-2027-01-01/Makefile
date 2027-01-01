CC ?= cc
CFLAGS ?= -std=c99 -Wall -Wextra -Werror -O2
PYTHON ?= python3

# The Plane Base Omega C implementation of record. Read-only input:
# this package compiles and links its sources but never writes there.
SOL_C_DIR ?= ../sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15

CORE_SRCS := $(SOL_C_DIR)/sol_bottom_layers.c \
             $(SOL_C_DIR)/sol_os_net_zero_barrier.c \
             $(SOL_C_DIR)/sol_hw_trust.c \
             $(SOL_C_DIR)/sol_plane_base_omega.c

BUILD_DIR ?= build
TARGET := $(BUILD_DIR)/comega

.PHONY: all run selftest test sync-simulators check-simulators clean

all: $(TARGET)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(TARGET): src/comega_console.c $(CORE_SRCS) | $(BUILD_DIR)
	$(CC) $(CFLAGS) -I$(SOL_C_DIR) src/comega_console.c $(CORE_SRCS) -o $@

run: $(TARGET)
	./$(TARGET)

selftest: $(TARGET)
	./$(TARGET) --selftest

test: $(TARGET)
	$(PYTHON) -m pytest tests/ -q

sync-simulators:
	$(PYTHON) sync_simulators.py

check-simulators:
	$(PYTHON) sync_simulators.py --check

clean:
	rm -rf $(BUILD_DIR)
