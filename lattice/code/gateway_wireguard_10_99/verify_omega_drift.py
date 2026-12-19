import pathlib
import re
import sys
ROOT = pathlib.Path(__file__).resolve().parent
BASE = ROOT.parent
DIRS = ["GATEWAY_WIREGUARD_10_99_2026-12-19", "DEEP_PAPER_LAYER_2026-12-19", "GATEWAY_BOARD_AUDIT_2026-12-19", "GATEWAY_BOARD_FIXES_2026-12-19", "SOL_LATTICE_NETWORKING_COMPLETE_2026-12-19", "SOL_LATTICE_CRYPTO_COMPLETE_2026-12-19"]
ALLOWED_255 = ("retired", "RETIRED", "WG_RETIRED", "superseded", "SUPERSEDED", "reject", "reverses", "assert", "subnet=")
FORBIDDEN = [
    (re.compile(r"ML-DSA.{0,20}FIPS\s*203|FIPS\s*203.{0,20}ML-DSA"), "ML-DSA must be FIPS 204, not FIPS 203"),
    (re.compile(r"rsplit\(\s*[\"']\.[\"']\s*,\s*1\s*\)"), "legacy rsplit prefix derivation"),
    (re.compile(r"50\s*MHz.{0,30}(pass|timing|fmax)|(pass|timing|fmax).{0,30}50\s*MHz", re.I), "50MHz timing pass claim, target is 25MHz"),
    (re.compile(r"0\.127\s*mm"), "0.127 adapter track, record is 0.09mm"),
]
REQUIRED = [
    ("rtl/u9_bridge.v", re.compile(r"tdm_bus|tdm_oe"), "u9 16-bit bus / direction"),
    ("constraints/ulx3s_v20.lpf", re.compile(r"25|FREQUENCY"), "LPF 25MHz"),
    ("gateway_wireguard_10_99.py", re.compile(r"10\.99\.0\.0/16"), "audit 10.99"),
    ("gateway_wireguard_10_99.py", re.compile(r"FIPS 204"), "audit FIPS204"),
]
def drift():
    bad = []
    for name in DIRS:
        folder = BASE / name
        if not folder.exists():
            continue
        for path in folder.rglob("*"):
            if not path.is_file() or path.suffix not in (".py", ".md", ".txt", ".json", ".c", ".h", ".v", ".lpf", ".example"):
                continue
            if path.name == "verify_omega_drift.py":
                continue
            for number, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
                if "10.255" in line and not any(word in line for word in ALLOWED_255):
                    bad.append(str(path) + ":" + str(number) + ":forbidden 10.255 " + line.strip())
                for pattern, label in FORBIDDEN:
                    if pattern.search(line) and "not " not in line.lower() and "is **FIPS 204**" not in line:
                        bad.append(str(path) + ":" + str(number) + ":" + label + " " + line.strip())
    for relative, pattern, label in REQUIRED:
        path = ROOT / relative
        if not path.exists() or not pattern.search(path.read_text(errors="ignore")):
            bad.append("missing required " + label + " in " + relative)
    return bad
if __name__ == "__main__":
    found = drift()
    sys.stdout.write("\n".join(found) + ("\n" if found else ""))
    raise SystemExit(1 if found else 0)
