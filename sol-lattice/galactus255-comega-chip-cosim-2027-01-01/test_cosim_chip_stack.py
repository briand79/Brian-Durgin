"""Full-stack co-simulation runner (C Omega core + Galactus-255 chip model).

Reproduces the whole run:
  1. baselines that must still pass unchanged
       - C runner:              PASS test_sol_runner checks=315
       - Plane Base C tests:    PASS test_plane_base_omega checks=38
       - board-top bench:       PASS tb_galactus255_top (61 checks)
  2. the six-step scripted co-simulation (scenario.txt) executed by the
     Verilated chip model driven from the C core through the bridge
  3. writes the run log and results JSON into this package

The design packages are read-only inputs; every build product lands in
this package's build/ directory. Test keys and filed test vectors only.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOL = os.path.dirname(HERE)
C_PKG = os.path.join(SOL, "sol_ai_lattice-2026-12-20", "lattice", "code",
                     "PLANE_BASE_OMEGA_C_REST_2026-12-15")
CI = os.path.join(SOL, "galactus255-selfcontained-ci-2026-12-30")
C1 = os.path.join(SOL, "galactus255-mldsa87-verify-2026-12-31")
TOP_PKG = os.path.join(SOL, "galactus255-top-aead-mldsa-2026-12-31")
BUILD = os.path.join(HERE, "build")
LOG_PATH = os.path.join(HERE, "cosim_chip_stack_log_2027-01-01.txt")
JSON_PATH = os.path.join(HERE, "cosim_chip_stack_results_2027-01-01.json")


def run(cmd, cwd, env=None, timeout=3600):
    e = dict(os.environ)
    if env:
        e.update(env)
    p = subprocess.run(cmd, cwd=cwd, env=e, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, timeout=timeout)
    return p.returncode, p.stdout


def test_cosim_chip_stack():
    results = {"baselines": {}, "steps": {}, "checks_pass": 0, "checks_fail": 0}

    # ---- baseline 1+2: the C package's own tests, unchanged ----------------
    rc, out = run(["make", "-B", "test-c", "test-plane"], cwd=C_PKG, timeout=900)
    assert rc == 0, out[-4000:]
    assert "PASS test_sol_runner checks=315" in out, out[-4000:]
    assert "PASS test_plane_base_omega checks=38" in out, out[-4000:]
    results["baselines"]["c_runner"] = "315/315 PASS"
    results["baselines"]["plane_base_c"] = "38/38 PASS"
    # the C package's test targets drop binaries into its own directory;
    # remove exactly those build products so the design tree is untouched
    subprocess.run(["make", "clean"], cwd=C_PKG,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # ---- baseline 3: the PR #147 board-top bench, unchanged ----------------
    rc, out = run([sys.executable, "-m", "pytest", "-q", "-k", "top_bench",
                   os.path.join(TOP_PKG, "test_top_aead_mldsa.py")],
                  cwd=TOP_PKG, timeout=3600)
    assert rc == 0, out[-4000:]
    results["baselines"]["board_top_bench"] = "61/61 PASS (test_top_aead_mldsa.py -k top_bench)"

    # ---- build the co-simulation -------------------------------------------
    rc, out = run(["make", "-B"], cwd=HERE, timeout=3600)
    assert rc == 0, out[-6000:]

    # ---- execute the scenario ----------------------------------------------
    rc, out = run([os.path.join(BUILD, "cosim_main"),
                   "--scenario", os.path.join(HERE, "scenario.txt"),
                   "--vec-op", os.path.join(CI, "tb", "vec", "op"),
                   "--c1-vec", os.path.join(C1, "vectors"),
                   "--out-bcast", os.path.join(HERE, "pkt_cosim_bcast.hex")],
                  cwd=HERE, timeout=3600)
    with open(LOG_PATH, "w") as fh:
        fh.write(out)
    for m in re.finditer(r"@@STEP (\d+) (PASS|FAIL)", out):
        results["steps"][m.group(1)] = m.group(2)
    m = re.search(r"@@RESULT pass=(\d+) fail=(\d+)", out)
    assert m, out[-4000:]
    results["checks_pass"] = int(m.group(1))
    results["checks_fail"] = int(m.group(2))
    # Documented finding F1 (see README.md): the host-commanded crypto
    # zeroize (CR_CMD 8) completes and verifies in the crypto engine
    # (CR_STATUS zeroize-done/verified set, AEAD key-valid clear, sealed_o
    # drops), but the top-level STATUS ZEROIZED bit - the red-team monitor's
    # own latch, set only by its tamper-driven zeroize - does not reflect
    # it. The scenario keeps the register-map expectation, so exactly one
    # check in step 6 records FAIL. That is the finding, reported as-is;
    # nothing is tuned to hide it.
    results["findings"] = [{
        "id": "F1",
        "step": 6,
        "check": "RD STATUS BIT 4 == 1 (ZEROIZED)",
        "expected": "1 after the host-commanded zeroize (REGISTER_MAP.md bit 4)",
        "actual": "0 (STATUS raw 0x0000100c); CR_STATUS shows zeroize done "
                  "(bit 18) and verified (bit 17), AEAD key-valid (bit 19) "
                  "clear, sealed_o = 0",
        "note": "STATUS bit 4 is rt_zeroized, the red-team monitor latch "
                "(galactus255_top.v status concat; redteam_monitor.v sets "
                "it only on its own severe-tamper zeroize). The designs are "
                "unchanged; the discrepancy is reported, not repaired here.",
    }]
    with open(JSON_PATH, "w") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
    assert results["steps"].get("1") == "PASS" and results["steps"].get("2") == "PASS"
    assert results["steps"].get("3") == "PASS" and results["steps"].get("4") == "PASS"
    assert results["steps"].get("5") == "PASS", out[-6000:]
    assert results["steps"].get("6") == "FAIL", out[-6000:]
    assert results["checks_fail"] == 1, out[-6000:]
    assert "CHECK RD STATUS BIT 4 == 1" in out and out.count("FAIL") >= 1, out[-6000:]
    assert rc == 1, out[-6000:]  # the driver exits 1 on the documented finding


if __name__ == "__main__":
    test_cosim_chip_stack()
    print("cosim chip stack: baselines PASS; steps 1-5 PASS; step 6 carries "
          "documented finding F1 (see README.md)")
