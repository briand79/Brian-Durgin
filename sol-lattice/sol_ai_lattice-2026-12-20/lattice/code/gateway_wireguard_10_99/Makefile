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

IVERILOG ?= iverilog
VVP ?= vvp
VERILATOR ?= verilator
YOSYS ?= yosys
NEXTPNR_ECP5 ?= nextpnr-ecp5
ECPPACK ?= ecppack
RTL_DIR ?= rtl
TB_DIR ?= tb
RTL_SOURCES := $(wildcard $(RTL_DIR)/*.v)
LPF_FILE ?= constraints/ulx3s_v20.lpf
TOP_MODULE ?= sol_lattice_255_top
FREQ_MHZ ?= 25
SEED ?= 1
SIM_DIR ?= build/sim
PNR_DIR ?= build/pnr_25mhz
SIM_TARGET := $(SIM_DIR)/tb_u9_bridge_25mhz.vvp
PNR_JSON := $(PNR_DIR)/q9p_ulx3s_25mhz.json
PNR_CFG := $(PNR_DIR)/q9p_ulx3s_25mhz.config
PNR_RPT := $(PNR_DIR)/ulx3s_25mhz_timing_report.json
PNR_BIT := $(PNR_DIR)/q9p_ulx3s_25mhz.bit

.PHONY: verify-omega lint-rtl sim-u9 pnr-25mhz check-timing bit-25mhz flash

verify-omega: check-rulings lint-rtl sim-u9

lint-rtl:
	@if command -v $(VERILATOR) >/dev/null 2>&1; then mkdir -p $(PNR_DIR); $(VERILATOR) --lint-only -Wall -Wno-DECLFILENAME -Wno-UNUSEDPARAM -I$(RTL_DIR) $(RTL_DIR)/*.v; else echo "SKIP lint-rtl: verilator not installed"; fi

sim-u9:
	@if command -v $(IVERILOG) >/dev/null 2>&1 && command -v $(VVP) >/dev/null 2>&1; then mkdir -p $(SIM_DIR); $(IVERILOG) -g2012 -P tb_u9_bridge.dut.CLK_HZ=25000000 -I$(RTL_DIR) -o $(SIM_TARGET) $(RTL_DIR)/u9_bridge.v $(TB_DIR)/tb_u9_bridge.v && $(VVP) $(SIM_TARGET); else echo "SKIP sim-u9: iverilog/vvp not installed"; fi

pnr-25mhz: lint-rtl
	@if command -v $(YOSYS) >/dev/null 2>&1 && command -v $(NEXTPNR_ECP5) >/dev/null 2>&1; then mkdir -p $(PNR_DIR); $(YOSYS) -p "read_verilog -I$(RTL_DIR) $(RTL_SOURCES); synth_ecp5 -top $(TOP_MODULE) -json $(PNR_JSON)" && $(NEXTPNR_ECP5) --85k --package CABGA381 --speed 6 --json $(PNR_JSON) --lpf $(LPF_FILE) --textcfg $(PNR_CFG) --report $(PNR_RPT) --freq $(FREQ_MHZ) --seed $(SEED); else echo "SKIP pnr-25mhz: yosys/nextpnr-ecp5 not installed"; exit 1; fi

check-timing: pnr-25mhz
	$(PYTHON) check_timing.py $(PNR_RPT) $(FREQ_MHZ)

bit-25mhz: check-timing
	@if command -v $(ECPPACK) >/dev/null 2>&1; then $(ECPPACK) --compress --input $(PNR_CFG) --bit $(PNR_BIT); else echo "SKIP bit-25mhz: ecppack not installed"; exit 1; fi

flash:
	@echo "REFUSED: flash gated MB1364. Brian order plus MB1364 gate required. Nothing flashed."
	@exit 1
