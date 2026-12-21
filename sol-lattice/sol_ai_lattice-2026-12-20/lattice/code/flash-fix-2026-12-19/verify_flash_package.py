import hashlib
import pathlib
import re
import sys
ROOT = pathlib.Path(__file__).resolve().parent
FILES = ["rtl/sol_lattice_255_top.v", "rtl/u9_bridge.v", "constraints/ulx3s_v20.lpf", "build/top.json", "build/top.config", "build/sol_lattice_255_ulx3s_25mhz.bit", "scripts/build_bitstream.sh", "scripts/flash_ulx3s.sh"]
TEXT_SUFFIXES = {".v", ".lpf", ".json", ".config", ".sh"}
def digest(path):
    content = path.read_bytes()
    if path.suffix.lower() in TEXT_SUFFIXES:
        content = content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(content).hexdigest()
def main():
    errors = []
    bit = ROOT / "build/sol_lattice_255_ulx3s_25mhz.bit"
    config = ROOT / "build/top.config"
    lpf = (ROOT / "constraints/ulx3s_v20.lpf").read_text(encoding="utf-8")
    for bad in ["M15", "H15", "K15", "L15", "F15", "P15", "J15", "G15", "N15"]:
        if 'SITE "' + bad + '"' in lpf:
            errors.append("bad_pin_" + bad)
    if not bit.exists() or bit.stat().st_size < 10000:
        errors.append("bitstream_missing_or_small")
    if not config.exists() or config.stat().st_size < 10000:
        errors.append("config_missing_or_small")
    if bit.exists():
        head = bit.read_bytes()[:64]
        if not head.startswith(b"\xff\x00Part: LFE5U-85F"):
            errors.append("bitstream_header_unrecognized")
    pnr = ROOT / "build/pnr.log"
    fmax = None
    if pnr.exists():
        found = re.findall(r"Max frequency for clock.*?: ([0-9.]+) MHz", pnr.read_text(encoding="utf-8", errors="ignore"))
        if found:
            fmax = float(found[-1])
            if fmax < 25.0:
                errors.append("timing_below_25mhz")
        if "unconstrained" in pnr.read_text(encoding="utf-8", errors="ignore").lower():
            errors.append("unconstrained_io")
    else:
        errors.append("pnr_log_missing")
    sums_path = ROOT / "SHA256SUMS"
    if "--write-sums" in sys.argv:
        lines = []
        for name in FILES:
            path = ROOT / name
            if path.exists():
                lines.append(digest(path) + "  " + name)
        sums_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    elif sums_path.exists():
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            expected, name = line.split(None, 1)
            name = name.strip().lstrip("*")
            path = ROOT / name
            if not path.exists() or digest(path) != expected:
                errors.append("hash_mismatch_" + name)
    else:
        errors.append("sha256sums_missing")
    if errors:
        sys.stdout.write("FLASH_PACKAGE_FAIL " + ",".join(errors) + "\n")
        return 1
    sys.stdout.write("FLASH_PACKAGE_PASS bit_bytes=" + str(bit.stat().st_size) + " fmax_mhz=" + str(fmax) + " sha256=" + digest(bit) + "\n")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
