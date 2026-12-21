#!/usr/bin/env python3
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
checks = 0
errors = []

def check(cond, what):
    global checks
    checks += 1
    if not cond:
        errors.append(what)
        print(f"FAIL {what}")

lpf = (ROOT / "constraints/ulx3s_v20.lpf").read_text()
locates = re.findall(r'LOCATE COMP "([^"]+)" SITE "([^"]+)"', lpf)
check(len(locates) == 39, f"LPF LOCATE count 39 incl clock (got {len(locates)})")
sites = [s for _, s in locates]
check(len(set(sites)) == len(sites), "LPF sites unique")
check('FREQUENCY PORT "clk_25mhz" 25.000000 MHz' in lpf, "LPF 25 MHz")
lpf_signals = {name.split("[")[0] for name, _ in locates}
check(len(lpf_signals) == 21, f"LPF signal groups 21 (got {len(lpf_signals)})")

wrapper = (ROOT / "rtl/sol_lattice_255_ulx3s_top.v").read_text()
header = wrapper.split(");", 1)[0]
ports = set(re.findall(
    r"(?:input|output|inout)\s+wire\s+(?:\[\d+:\d+\]\s+)?(\w+)", header))
check(ports == lpf_signals,
      f"wrapper ports == LPF signals (diff {ports ^ lpf_signals})")

top = (ROOT / "rtl/sol_lattice_255_top.v").read_text()
for pin in ["adc_sd_db", "adc_busy_a", "adc_busy_b", "adc_ch",
            "adc_convst_a_n", "adc_convst_b_n", "adc_cs_a_n",
            "adc_cs_b_n", "adc_rd_n", "adc_reset", "dac_busy_n",
            "dac_sdi", "dac_sclk", "dac_sync_n", "dac_ldac_n",
            "dac_clr_n", "dac_reset_n", "tok_sclk", "tok_mosi",
            "tok_miso", "tok_cs_n", "all_stop"]:
    check(re.search(rf"\b{pin}\b", top) is not None, f"top exposes {pin}")
check("tok_miso = tok_cs_n ?" not in top, "token loopback stub removed")
check("16'd0" not in top.split("u9_bridge")[1].split(");")[0]
      .replace(".secret_in(32'd0)", ""), "bridge ADC data not tied off")

dec = (ROOT / "rtl/act_band_decode.v").read_text()
for lo, hi in [(1, 15), (16, 95), (96, 165), (166, 215), (216, 245),
               (246, 255)]:
    check(f"9'd{lo}" in dec and f"9'd{hi}" in dec,
          f"band {lo}-{hi} in decoder")
check("9'd256" in dec and "9'd0" in dec, "Sol 0 / loopback 256 in decoder")

gate = (ROOT / "rtl/eight_laws_gate.v").read_text()
for token in ["DENY_ALL_STOP", "DENY_SOL", "DENY_LAW7", "DENY_LAW8",
              "DENY_QUORUM", "congress_auth"]:
    check(token in gate, f"gate has {token}")

sec = (ROOT / "rtl/security_state.v").read_text()
sec_reset = sec.split("if (!rst_n) begin", 1)[1].split("end else begin", 1)[0]
check("zeroize_pending" in sec and "zeroize_pending" not in sec_reset
      and "wipe_idx" not in sec_reset,
      "zeroize-survives-reset in RTL code")

for path in sorted((ROOT / "rtl").glob("*.v")):
    text = path.read_text()
    for m in re.finditer(r"\b[0-9a-fA-F]{32,}\b", text):
        check(False, f"long hex literal in {path.name}: {m.group(0)[:16]}...")
    check("PRIVATE KEY" not in text and "BEGIN" not in text,
          f"no key block in {path.name}")

if errors:
    print(f"FAIL static_check checks={checks} errors={len(errors)}")
    sys.exit(1)
print(f"PASS static_check checks={checks} errors=0")
