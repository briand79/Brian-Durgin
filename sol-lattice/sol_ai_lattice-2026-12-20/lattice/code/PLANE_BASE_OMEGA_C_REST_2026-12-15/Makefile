CC ?= cc
CFLAGS ?= -std=c99 -Wall -Wextra -Werror -O2 -I.
PYTHON ?= python3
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

BUILD_DIR ?= build/c_tests
SIM_DIR ?= build/sim
PNR_DIR ?= build/pnr_25mhz

C_SRCS := sol_bottom_layers.c sol_os_net_zero_barrier.c sol_hw_trust.c sol_plane_base_omega.c test_sol_runner.c
PLANE_SRCS := sol_bottom_layers.c sol_os_net_zero_barrier.c sol_hw_trust.c sol_plane_base_omega.c test_plane_base_omega.c
C_OBJS := $(patsubst %.c,$(BUILD_DIR)/%.o,$(C_SRCS))
C_TARGET := $(BUILD_DIR)/test_sol_runner

U9_BRIDGE_SRC ?= $(RTL_DIR)/u9_bridge.v
U9_TB_SRC ?= $(TB_DIR)/tb_u9_bridge.v
SIM_TARGET := $(SIM_DIR)/tb_u9_bridge_25mhz.vvp
PNR_JSON := $(PNR_DIR)/q9p_ulx3s_25mhz.json
PNR_CFG := $(PNR_DIR)/q9p_ulx3s_25mhz.config
PNR_RPT := $(PNR_DIR)/ulx3s_25mhz_timing_report.json
PNR_BIT := $(PNR_DIR)/q9p_ulx3s_25mhz.bit

.PHONY: all test test-c test-plane verilog lint pnr-25mhz check-timing test-all clean

all: $(C_TARGET)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(SIM_DIR):
	mkdir -p $(SIM_DIR)

$(PNR_DIR):
	mkdir -p $(PNR_DIR)

$(BUILD_DIR)/%.o: %.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -c $< -o $@

$(C_TARGET): $(C_OBJS)
	$(CC) $(CFLAGS) $^ -o $@

test-c: $(C_TARGET)
	./$(C_TARGET)

test-plane: | $(BUILD_DIR)
	$(CC) $(CFLAGS) $(PLANE_SRCS) -o $(BUILD_DIR)/test_plane_base_omega -lm
	./$(BUILD_DIR)/test_plane_base_omega

$(SIM_TARGET): $(U9_BRIDGE_SRC) $(U9_TB_SRC) | $(SIM_DIR)
	$(IVERILOG) -g2012 -P tb_u9_bridge.dut.CLK_HZ=25000000 -I$(RTL_DIR) -o $@ $(U9_BRIDGE_SRC) $(U9_TB_SRC)

verilog: $(SIM_TARGET)
	$(VVP) $(SIM_TARGET)

lint: | $(PNR_DIR)
	$(VERILATOR) --lint-only -Wall -Wno-DECLFILENAME -Wno-UNUSEDPARAM -I$(RTL_DIR) $(RTL_DIR)/*.v 2>&1 | tee $(PNR_DIR)/verilator_lint.log

pnr-25mhz: lint | $(PNR_DIR)
	$(YOSYS) -p "read_verilog -I$(RTL_DIR) $(RTL_SOURCES); synth_ecp5 -top $(TOP_MODULE) -json $(PNR_JSON)" | tee $(PNR_DIR)/yosys_synth.log
	$(NEXTPNR_ECP5) --85k --package CABGA381 --speed 6 \
		--json $(PNR_JSON) \
		--lpf $(LPF_FILE) \
		--textcfg $(PNR_CFG) \
		--report $(PNR_RPT) \
		--freq $(FREQ_MHZ) \
		--seed $(SEED) | tee $(PNR_DIR)/nextpnr_25mhz.log
	$(ECPPACK) --compress --input $(PNR_CFG) --bit $(PNR_BIT)

check-timing: pnr-25mhz
	$(PYTHON) -c 'import json, sys; target = float("$(FREQ_MHZ)"); data = json.load(open("$(PNR_RPT)")); fmax_vals = [float(v["achieved"] if "achieved" in v else v["max_freq"]) for v in data.get("fmax", {}).values() if isinstance(v, dict) and ("achieved" in v or "max_freq" in v)]; min_fmax = min(fmax_vals) if fmax_vals else 0.0; violations = int(data.get("timing_violations", 0) or 0); print(f"Target: {target:.2f} MHz | Min Fmax: {min_fmax:.2f} MHz | Violations: {violations}"); sys.exit(1 if (min_fmax < target or violations > 0) else 0)'

test: test-c test-plane verilog

test-all: test-c verilog check-timing

clean:
	rm -rf $(BUILD_DIR) $(SIM_DIR) $(PNR_DIR)
