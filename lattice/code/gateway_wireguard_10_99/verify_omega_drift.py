import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parent
BASE = ROOT.parent
DIRS = ["GATEWAY_WIREGUARD_10_99_2026-12-19", "DEEP_PAPER_LAYER_2026-12-19", "GATEWAY_BOARD_AUDIT_2026-12-19", "GATEWAY_BOARD_FIXES_2026-12-19", "SOL_LATTICE_NETWORKING_COMPLETE_2026-12-19", "SOL_LATTICE_CRYPTO_COMPLETE_2026-12-19"]
ALLOWED = ("retired", "RETIRED", "WG_RETIRED", "superseded", "SUPERSEDED", "reject", "reverses", "assert", "assertRaises", "subnet=")
def drift():
    bad = []
    for name in DIRS:
        folder = BASE / name
        if not folder.exists():
            continue
        for path in folder.rglob("*"):
            if not path.is_file() or path.suffix not in (".py", ".md", ".txt", ".json", ".c", ".h", ".example"):
                continue
            if path.name == "verify_omega_drift.py":
                continue
            for number, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
                if "10.255" in line and not any(word in line for word in ALLOWED):
                    bad.append(str(path) + ":" + str(number) + ":" + line.strip())
                if "10.99.0.0/16 superseded" in line:
                    bad.append(str(path) + ":" + str(number) + ":stale superseded")
    return bad
if __name__ == "__main__":
    found = drift()
    sys.stdout.write("\n".join(found) + ("\n" if found else ""))
    raise SystemExit(1 if found else 0)
