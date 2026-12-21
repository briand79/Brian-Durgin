#!/bin/sh
set -e
cd "$(dirname "$0")/.."
iverilog -g2012 -o /tmp/tb_u9_bridge tb/tb_u9_bridge.v rtl/u9_bridge.v
vvp /tmp/tb_u9_bridge
iverilog -g2012 -o /tmp/tb_u9_bridge_cdc tb/tb_u9_bridge_cdc.v rtl/u9_bridge.v
vvp /tmp/tb_u9_bridge_cdc
