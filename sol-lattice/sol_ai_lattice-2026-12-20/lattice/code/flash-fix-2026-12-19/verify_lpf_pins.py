import pathlib
import re
import sys
BAD = {"M15", "H15", "K15", "L15", "F15", "P15", "J15", "G15", "N15"}
EXPECTED = {"dac_valid": "C11", "adc_valid": "A11", "tdm_oe": "B10", "bus_contention_o": "C10", "pwr_ok": "A7", "native_bypass": "C7", "trig_strobe": "A6", "adc_fault_o": "B6", "dac_overrun_o": "A5"}
def parse(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    pairs = re.findall(r'LOCATE COMP "([^"]+)"\s+SITE "([A-Z]+[0-9]+)";', text)
    return dict(pairs), [site for _, site in pairs]
def check(path):
    pins, sites = parse(path)
    errors = []
    if len(pins) != 39:
        errors.append("locate_count_" + str(len(pins)))
    if len(set(sites)) != len(sites):
        errors.append("duplicate_sites")
    if BAD.intersection(sites):
        errors.append("bad_pins_present")
    for name, site in EXPECTED.items():
        if pins.get(name) != site:
            errors.append(name + "_expected_" + site)
    if pins.get("clk_25mhz") != "G2":
        errors.append("clock_not_G2")
    return errors
def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "constraints/ulx3s_v20.lpf"
    errors = check(path)
    sys.stdout.write(("FAIL " + ",".join(errors) if errors else "LPF_PINS_PASS 39 sites, 9 bad pins replaced, 0 duplicates") + "\n")
    return 1 if errors else 0
if __name__ == "__main__":
    raise SystemExit(main())
