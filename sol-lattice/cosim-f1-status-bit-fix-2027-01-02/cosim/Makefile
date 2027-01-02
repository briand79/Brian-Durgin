# Full-stack co-simulation build — F1-fix re-run harness. The harness code
# in this folder is copied unchanged from
# galactus255-comega-chip-cosim-2027-01-01 (PR #153); only the design
# packages it reads have changed (the F1 fix). See ../README.md.
#
#   make            build the C core library objects, the Verilated chip
#                   models and the cosim_main driver into build/
#   make run        build, then execute scenario.txt end to end
#   make clean      remove build/
#
# Inputs (read-only): the Plane Base Omega C package, the self-contained CI
# package (RTL + vectors + harness vectors), the C1 ML-DSA-87 package, the
# PR #147 wired top package, the Q9 advisory package. Nothing in those
# packages is written by this build; all products land in build/ here.
#
# Requires: verilator, gcc, g++ (same toolchain as the filed flows).

PKG     := $(abspath .)
# This harness sits one level deeper than in the PR #153 package
# (cosim/ under the fix package root), so sol-lattice is two levels up.
SOL     := $(abspath $(PKG)/../..)
C_PKG   := $(SOL)/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15
CI      := $(SOL)/galactus255-selfcontained-ci-2026-12-30
C1      := $(SOL)/galactus255-mldsa87-verify-2026-12-31
TOP     := $(SOL)/galactus255-top-aead-mldsa-2026-12-31
Q9      := $(SOL)/q9-advisory-failclosed-2026-12-31
BUILD   := $(PKG)/build

# /tmp is a small tmpfs on this host; keep compiler temporaries in build/.
export TMPDIR := $(BUILD)/tmp

C_LIB_SRCS := sol_bottom_layers.c sol_os_net_zero_barrier.c sol_hw_trust.c sol_plane_base_omega.c
C_LIB_OBJS := $(addprefix $(BUILD)/,$(C_LIB_SRCS:.c=.o))

# Wired-top Verilation source set: the CI package RTL minus its plain top,
# plus the C1 ML-DSA-87 core sources, plus the two PR #147 files.
CI_RTL := $(filter-out $(CI)/rtl/galactus255_top.v,$(wildcard $(CI)/rtl/*.v))
C1_SRCS := $(C1)/poly_ram.v $(C1)/ntt_zeta_rom.v $(C1)/ntt_engine.v \
           $(C1)/keccak_f1600.v $(C1)/shake_sponge.v $(C1)/mldsa87_verify_top.v
TOP_SRCS := $(TOP)/galactus255_top.v $(TOP)/sol_lattice_envelope_aead_mldsa.v

VL_FLAGS := --cc --build -O2 -Wno-fatal -Wno-UNUSEDSIGNAL -Wno-UNUSEDPARAM \
            -Wno-DECLFILENAME -Wno-PINCONNECTEMPTY -Wno-BLKANDNBLK \
            -GLEDGER_DEPTH_LOG2=9 -GRATE_WINDOW_LOG2=12 \
            -I$(CI)/rtl --top-module galactus255_top \
            -Mdir $(BUILD)/obj_top
VL_Q9_FLAGS := --cc --build -O2 -Wno-fatal \
               --top-module q9_advisory_failclosed \
               -Mdir $(BUILD)/obj_q9

DRIVER_SRCS := $(PKG)/src/cosim_main.cpp $(PKG)/src/chip_bridge.cpp
DRIVER_HDRS := $(PKG)/src/chip_bridge.h $(PKG)/src/token_model.h $(PKG)/src/aead.h

.PHONY: all run clean
all: $(BUILD)/cosim_main

$(BUILD):
	mkdir -p $(BUILD) $(BUILD)/tmp

$(BUILD)/%.o: $(C_PKG)/%.c | $(BUILD)
	gcc -std=c99 -Wall -Wextra -O2 -I$(C_PKG) -c $< -o $@

$(BUILD)/obj_top/libVgalactus255_top.a: | $(BUILD)
	verilator $(VL_FLAGS) $(CI_RTL) $(C1_SRCS) $(TOP_SRCS) -CFLAGS "-I$(PKG)/src -I$(C_PKG)"

$(BUILD)/obj_q9/libVq9_advisory_failclosed.a: | $(BUILD)
	verilator $(VL_Q9_FLAGS) $(Q9)/rtl/q9_advisory_failclosed.v

$(BUILD)/cosim_main: $(DRIVER_SRCS) $(DRIVER_HDRS) $(C_LIB_OBJS) \
                     $(BUILD)/obj_top/libVgalactus255_top.a \
                     $(BUILD)/obj_q9/libVq9_advisory_failclosed.a
	g++ -std=c++17 -O2 -I$(PKG)/src -I$(C_PKG) \
	    -I$(BUILD)/obj_top -I$(BUILD)/obj_q9 -I/usr/share/verilator/include \
	    $(DRIVER_SRCS) $(C_LIB_OBJS) \
	    $(BUILD)/obj_top/libVgalactus255_top.a \
	    $(BUILD)/obj_q9/libVq9_advisory_failclosed.a \
	    $(BUILD)/obj_top/libverilated.a $(BUILD)/obj_q9/libverilated.a \
	    -o $@

run: $(BUILD)/cosim_main
	$(BUILD)/cosim_main --scenario $(PKG)/scenario.txt \
	    --vec-op $(CI)/tb/vec/op --c1-vec $(C1)/vectors \
	    --out-bcast $(BUILD)/pkt_cosim_bcast.hex

clean:
	rm -rf $(BUILD)
