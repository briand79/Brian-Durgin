IVERILOG ?= iverilog
VVP      ?= vvp
YOSYS    ?= yosys
PYTHON   ?= python3

RTL := rtl/cdc_sync.v rtl/act_band_decode.v rtl/eight_laws_gate.v \
       rtl/quorum_7of11.v rtl/security_state.v rtl/token_spi_slave.v \
       rtl/u9_bridge.v rtl/sol_lattice_255_top.v \
       rtl/sol_lattice_255_ulx3s_top.v

.PHONY: all test static sim synth bitstream clean
all: test

test:
	./scripts/run_tests.sh

static:
	$(PYTHON) scripts/static_check.py

sim: build
	$(IVERILOG) -g2012 -o build/tb_u9_bridge.vvp rtl/u9_bridge.v tb/tb_u9_bridge.v && $(VVP) build/tb_u9_bridge.vvp
	$(IVERILOG) -g2012 -o build/tb_act_band_laws.vvp rtl/act_band_decode.v rtl/eight_laws_gate.v tb/tb_act_band_laws.v && $(VVP) build/tb_act_band_laws.vvp
	$(IVERILOG) -g2012 -o build/tb_security_quorum.vvp rtl/quorum_7of11.v rtl/security_state.v tb/tb_security_quorum.v && $(VVP) build/tb_security_quorum.vvp
	$(IVERILOG) -g2012 -o build/tb_cdc.vvp rtl/cdc_sync.v tb/tb_cdc.v && $(VVP) build/tb_cdc.vvp
	$(IVERILOG) -g2012 -o build/tb_top.vvp $(RTL) tb/tb_top.v && $(VVP) build/tb_top.vvp

synth: build
	$(YOSYS) -p "read_verilog $(RTL); synth_ecp5 -top sol_lattice_255_ulx3s_top -json build/ulx3s_synth.json"

bitstream:
	./scripts/build_bitstream.sh

build:
	mkdir -p build logs

clean:
	rm -rf build
