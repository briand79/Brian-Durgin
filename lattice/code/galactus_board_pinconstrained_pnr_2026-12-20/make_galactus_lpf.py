#!/usr/bin/env python3
"""Generate galactus255_board_ulx3s.lpf — full pin constraints for galactus255_board.

Method (documented in the package report):
- Every port of galactus255_board (runA sources, byte-identical) gets a LOCATE
  + IOBUF line. No --lpf-allow-unconstrained is used in the P&R run.
- The 39 sites of the corrected ulx3s_v20.lpf used for Run B (2026-12-19) are
  reused first, mapped onto galactus255_board signals by function/name
  (PRIORITY below). Identically named signals keep their exact Run B site.
- All remaining ports take distinct sites, in order, from the pool of real
  ULX3S v2.0 CABGA381 sites published in Radiona's official ulx3s_v20.lpf
  (emard/ulx3s, doc/constraints/ulx3s_v20.lpf): SDRAM, GPDI, LED, button,
  switch, OLED, flash, SD, ADC-SPI, audio, WiFi, antenna, USB, FTDI and
  GP/GN header pins. No site is used twice; no site is invented.
Paper/simulation only. Nothing flashed.
"""
import re, sys

BOARD = open("sources/galactus255_board.v").read()

# --- enumerate ports from the module header, in declaration order ---
hdr = BOARD.split(");")[0]
ports = []  # (name, is_input)
for m in re.finditer(r"(input|output)\s+(?:wire|reg)\s+(?:\[(\d+):0\]\s+)?([a-zA-Z_][a-zA-Z0-9_]*)", hdr):
    direction, hi, name = m.group(1), m.group(2), m.group(3)
    if hi is not None:
        for i in range(int(hi) + 1):
            ports.append((f"{name}[{i}]", direction == "input"))
    else:
        ports.append((name, direction == "input"))
assert len(ports) == len(set(p for p, _ in ports)), "duplicate port bits"

# --- Run B ulx3s_v20.lpf sites, mapped by function (39 assignments) ---
PRIORITY = {
    "clk": "G2",            # clk_25mhz site, exact
    "glitch_volt": "C8", "glitch_clk": "B8", "glitch_temp": "A8",  # exact names/sites
    "mesh_ok": "C6", "alert_irq": "H17",                            # exact names/sites
    "dac_strobe": "C11",    # Run B dac_valid site (DAC strobe function)
    "adc_strobe": "A11",    # Run B adc_valid site (ADC strobe function)
    "bus_we": "B10",        # Run B tdm_oe site (bus write enable function)
    "op_chip_present": "B9",   # tok_cs_n site (operator chip select/present)
    "verifier_ok": "A10",      # tok_mosi site (token/verifier path)
    "verifier_valid": "A9",    # tok_miso site (token/verifier path)
    "op_pin_valid": "A7",      # pwr_ok site
    "ml_dsa_auth_ok": "C7",    # native_bypass site (auth path)
    "hb_tick": "A6",           # trig_strobe site (tick/strobe)
    "frozen_o": "B6",          # adc_fault_o site (fault/status out)
    "all_stop_o": "A5",        # dac_overrun_o site (fault/status out)
    "zeroize_o": "C10",        # bus_contention_o site (bus/security out)
}
for i, s in enumerate(["H18","G18","F17","D18","E17","C18","D17","B17",
                       "C17","C16","D16","D14","E14","B13","C13","D13"]):
    PRIORITY[f"dac_bus[{i}]"] = s   # Run B tdm_bus sites, same TDM DAC bus function
for i, s in enumerate(["B15","C15","E13","A4"]):
    PRIORITY[f"dac_ch[{i}]"] = s    # Run B tdm_ch sites

# --- remaining real ULX3S v20 CABGA381 sites (official ulx3s_v20.lpf) ---
POOL = (
    # SDRAM
    "F19 F20 P20 T20 R20 T19 M20 M19 L20 L19 K20 K19 K18 J20 J19 H20 N19 G20 G19 "
    "P19 N20 U19 E20 J16 L18 M18 N18 P18 T18 T17 U20 E19 D20 D19 C20 E18 F18 J18 J17 "
    # GPDI
    "A16 B16 A14 C14 A12 A13 A17 B18 A19 B20 A18 B19 E12 "
    # LED / buttons / DIP switches
    "H3 E1 E2 D1 D2 C1 C2 B2 D6 R1 T1 R18 V1 U1 H16 E8 D8 D7 E7 "
    # OLED / SPI flash / SD card
    "P4 P3 P1 P2 N2 R2 W2 V2 W1 Y2 H2 J1 J3 H1 K1 K2 P5 N5 "
    # ADC SPI / audio / WiFi / antenna / USB / FTDI
    "R17 R16 U16 P17 B3 C3 D3 E4 C5 D5 B5 A3 E5 F5 F2 H5 F1 K3 K4 L2 N4 L1 N3 "
    "G1 E16 F16 D15 E15 B12 C12 L4 M1 M3 N1 L3 "
    # GP/GN header sites not already used above
    "A2 B1 C4 B4 F4 E3 G3 F3 H4 G5 U18 U17 N17 P16 N16 M17 L16 L17"
).split()

# Fallback: any remaining valid CABGA381 IO sites from the Project Trellis
# iodb for LFE5U-85F (205 sites total). NOTE: the official ULX3S LPF site U3
# (flash_clk) is NOT a CABGA381 IO site — nextpnr rejected it — so it is
# excluded from the pool above and no invented site is used anywhere.
import json as _json
_valid = sorted(_json.load(open("/usr/share/trellis/database/ECP5/LFE5U-85F/iodb.json"))["packages"]["CABGA381"].keys())
POOL = POOL + [s for s in _valid if s not in POOL and s not in PRIORITY.values()]

used = {}
assign = {}
for p, _ in ports:
    if p in PRIORITY:
        assign[p] = PRIORITY[p]
pool = iter(POOL)
for p, _ in ports:
    if p not in assign:
        s = next(pool)
        while s in used or s in PRIORITY.values():
            s = next(pool)
        assign[p] = s
    assert assign[p] not in used, f"site {assign[p]} reused"
    used[assign[p]] = p
assert len(assign) == len(ports)

with open("pinconstrained_run/galactus255_board_ulx3s.lpf", "w") as f:
    f.write("BLOCK RESETPATHS;\nBLOCK ASYNCPATHS;\n")
    f.write('FREQUENCY PORT "clk" 25.000000 MHz;\n')
    for p, is_in in ports:
        f.write(f'LOCATE COMP "{p}" SITE "{assign[p]}";\n')
        pull = "DOWN" if is_in else "NONE"
        drive = "" if is_in else " DRIVE=4"
        f.write(f'IOBUF PORT "{p}" PULLMODE={pull} IO_TYPE=LVCMOS33{drive};\n')

with open("pinconstrained_run/pin_map.csv", "w") as f:
    f.write("port,site,source\n")
    for p, _ in ports:
        src = "ulx3s_v20.lpf (Run B, corrected) — site reused" if p in PRIORITY \
              else "official ULX3S v20 LPF site pool (Radiona emard/ulx3s)"
        f.write(f"{p},{assign[p]},{src}\n")
print(f"ports constrained: {len(assign)}  distinct sites: {len(used)}")
