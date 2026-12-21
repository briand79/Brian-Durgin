import hashlib
import os
import pathlib

ROOT = pathlib.Path(
    os.environ.get(
        "SOL_AI_A151_EVIDENCE_ROOT",
        str(pathlib.Path(__file__).resolve().parent / "evidence"),
    )
)
EXPECTED = {
    "REMAINING_CODING_2026-12-15/REMAINING_CODING_ALL_2026-12-15.zip": ("md5", "60343ae49cc3ebff1c6e7bf096a36627"),
    "NEXT_SOFTWARE_2026-12-16/NEXT_SOFTWARE_A150_2026-12-16.zip": ("md5", "cacf3dcf61cdbff2c737a46cc4a26bfa"),
    "NEXT_SOFTWARE_2026-12-16/build/sol_lattice_255_ulx3s_top.bit": ("sha256", "40dccdad0af3d16610ceb01fa9046125a209955da059a69839e9d79d9e1dcfa7"),
    "ADAPTER_PCB_FAB_ORDER_2026-12-15/GERBERS_ONLY.zip": ("md5", "d299bb69112a2a693f8892e7323da589"),
    "ADAPTER_PCB_FAB_ORDER_2026-12-15/ASSEMBLY_PACKAGE.zip": ("md5", "7f477115bd82f78dd8d3cada83a73f63"),
}
REFUSED = ("quote", "purchase", "order", "flash", "deploy", "post", "keygen")

def digest(path, algo):
    h = hashlib.new(algo)
    h.update(path.read_bytes())
    return h.hexdigest()

def check():
    results = {}
    for rel, (algo, want) in EXPECTED.items():
        path = ROOT / rel
        results[rel] = path.exists() and digest(path, algo) == want
    return results

def act(action):
    if action in REFUSED:
        raise PermissionError("refused in paper prep: " + action + "; Brian order and USER_SUPPLY required")
    raise ValueError("unknown action: " + action)

if __name__ == "__main__":
    outcome = check()
    lines = [rel + " " + ("PASS" if ok else "FAIL") for rel, ok in outcome.items()]
    lines.append("ALL PASS" if all(outcome.values()) else "FAILURES PRESENT")
    pathlib.Path(__file__).with_name("readiness_report.txt").write_text("\n".join(lines) + "\n")
    raise SystemExit(0 if all(outcome.values()) else 1)
