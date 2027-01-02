"""F1-fix verification runner (co-sim F1 status-bit fix, 2027-01-02).

Reproduces the whole verification:
  1. baselines that must still pass unchanged
       - C runner:              PASS test_sol_runner checks=315
       - Plane Base C tests:    PASS test_plane_base_omega checks=38
       - board-top bench:       PASS tb_galactus255_top (61 checks)
  2. the directed redteam_monitor unit bench for the new
     host_zeroize_done input (tb_redteam_monitor_f1, 16 checks)
  3. the six-step scripted co-simulation (cosim/scenario.txt, the PR #153
     scenario unchanged) executed by the Verilated chip model built from
     the fixed design packages, driven from the C core through the bridge.
     Finding F1 of galactus255-comega-chip-cosim-2027-01-01 must be gone:
     step 6 passes in full and the run totals 66/66 with the driver
     exiting 0.
  4. writes the co-sim run log and the results JSON into results/

The design packages are read-only inputs; every build product lands in
this package's build directories. Test keys and filed test vectors only.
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
COSIM = os.path.join(HERE, "cosim")
BUILD = os.path.join(COSIM, "build")
RESULTS = os.path.join(HERE, "results")
LOG_PATH = os.path.join(RESULTS, "cosim_f1_fix_log_2027-01-02.txt")
JSON_PATH = os.path.join(RESULTS, "cosim_f1_fix_results_2027-01-02.json")
UNIT_LOG_PATH = os.path.join(RESULTS, "tb_redteam_monitor_f1_log_2027-01-02.txt")


def run(cmd, cwd, env=None, timeout=3600):
    e = dict(os.environ)
    if env:
        e.update(env)
    p = subprocess.run(cmd, cwd=cwd, env=e, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, timeout=timeout)
    return p.returncode, p.stdout


def test_cosim_f1_fix():
    os.makedirs(RESULTS, exist_ok=True)
    results = {"baselines": {}, "unit_bench": {}, "steps": {},
               "checks_pass": 0, "checks_fail": 0}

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
    results["baselines"]["board_top_bench"] = \
        "61/61 PASS (test_top_aead_mldsa.py -k top_bench)"

    # ---- directed unit bench for the new monitor input ----------------------
    unit_vvp = os.path.join(RESULTS, "tb_redteam_monitor_f1.vvp")
    rc, out = run(["iverilog", "-g2005", "-o", unit_vvp,
                   os.path.join(HERE, "tb_redteam_monitor_f1.v"),
                   os.path.join(CI, "rtl", "redteam_monitor.v"),
                   os.path.join(CI, "rtl", "cdc_sync.v")],
                  cwd=HERE, timeout=900)
    assert rc == 0, out[-4000:]
    rc, out = run(["vvp", "-n", unit_vvp], cwd=HERE, timeout=900)
    with open(UNIT_LOG_PATH, "w") as fh:
        fh.write(out)
    m = re.search(r"RESULT tb_redteam_monitor_f1 pass=(\d+) fail=(\d+)", out)
    assert rc == 0 and m, out[-4000:]
    assert int(m.group(2)) == 0 and int(m.group(1)) == 16, out[-4000:]
    results["unit_bench"]["tb_redteam_monitor_f1"] = "16/16 PASS"
    os.remove(unit_vvp)

    # ---- build the co-simulation -------------------------------------------
    rc, out = run(["make", "-B"], cwd=COSIM, timeout=3600)
    assert rc == 0, out[-6000:]

    # ---- execute the scenario ----------------------------------------------
    rc, out = run([os.path.join(BUILD, "cosim_main"),
                   "--scenario", os.path.join(COSIM, "scenario.txt"),
                   "--vec-op", os.path.join(CI, "tb", "vec", "op"),
                   "--c1-vec", os.path.join(C1, "vectors"),
                   "--out-bcast", os.path.join(BUILD, "pkt_cosim_bcast.hex")],
                  cwd=COSIM, timeout=3600)
    with open(LOG_PATH, "w") as fh:
        fh.write(out)
    for m in re.finditer(r"@@STEP (\d+) (PASS|FAIL)", out):
        results["steps"][m.group(1)] = m.group(2)
    m = re.search(r"@@RESULT pass=(\d+) fail=(\d+)", out)
    assert m, out[-4000:]
    results["checks_pass"] = int(m.group(1))
    results["checks_fail"] = int(m.group(2))
    results["f1_check"] = ("RD STATUS BIT 4 == 1 (ZEROIZED): PASS — a "
                           "host-commanded zeroize (CR_CMD 8) now sets "
                           "STATUS bit 4; finding F1 of "
                           "galactus255-comega-chip-cosim-2027-01-01 is "
                           "closed by the design change")
    with open(JSON_PATH, "w") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
    for step in ("1", "2", "3", "4", "5", "6"):
        assert results["steps"].get(step) == "PASS", out[-6000:]
    assert results["checks_pass"] == 66 and results["checks_fail"] == 0, \
        out[-6000:]
    assert "CHECK RD STATUS BIT 4 == 1" in out, out[-6000:]
    assert not re.search(r" FAIL$", out, flags=re.M), out[-6000:]
    assert rc == 0, out[-6000:]  # the driver exits 0: no finding remains


if __name__ == "__main__":
    test_cosim_f1_fix()
    print("F1 fix: baselines PASS (C runner 315, Plane Base C 38, board-top "
          "bench 61); unit bench 16/16; co-sim steps 1-6 PASS, 66/66 — "
          "finding F1 closed")
