"""Board-top AEAD ^ ML-DSA-87 tests (2026-12-31).

Implements the ruling of Brian Durgin (2026-12-31): at the board top's
envelope input a datagram must pass BOTH the AEAD front end AND an
ML-DSA-87 verification; neither alone admits it.

Runs, in order:
  1. The updated top bench of record (this package's tb_galactus255_top.v):
     the CI package's galactus255_top.v replaced by this package's wired
     copy (envelope instantiated through sol_lattice_envelope_aead_mldsa,
     test override tied off), every other CI RTL file in place, the CI
     envelope copy in place, and the C1 ML-DSA-87 verify core in place.
     The bench seals the AEAD key, then, with the genuine Wycheproof
     ML-DSA-87 test-case-1 vectors driven through the top's register
     window (R_ML_*):
       - AEAD-authenticated envelope, NO verification      -> V_AUTH
       - envelope to reserved address 0, no verification    -> V_DSTANCHOR
         (the address check precedes the auth gate)
       - AEAD-authenticated envelope, INVALID verification -> V_AUTH
       - valid verification held, AEAD tag bad              -> refused at
         the front end; the envelope never sees the datagram and the
         held verdict is not consumed
       - fresh valid verification, AEAD-authenticated       -> accepted
       - replay of the accepted datagram                    -> AEAD nonce
         refusal
     and pins the ruled counters: envelope accept/refuse 1/3, AEAD
     authenticated/tag-failure 4/1, ledger census 4 envelope events and
     2 AEAD refusal events. 61 checks total.
  2. The envelope's existing suites, unchanged (regression): CI bench 37,
     P1 bench 39.
  3. The WS1 integration suite, unchanged (9 tests): the original
     sol_lattice_envelope_mldsa wrapper is not modified by this package.
  4. The C1 verify suite, unchanged (9 tests).

Requires iverilog and vvp on PATH. Simulation products go under build/.
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = HERE / "build"
SOL = REPO / "sol-lattice"
CI = SOL / "galactus255-selfcontained-ci-2026-12-30"
WS1 = SOL / "galactus255-envelope-mldsa-integration-2026-12-31"
C1 = SOL / "galactus255-mldsa87-verify-2026-12-31"
CORE_SOURCES = [
    C1 / "poly_ram.v",
    C1 / "ntt_zeta_rom.v",
    C1 / "ntt_engine.v",
    C1 / "keccak_f1600.v",
    C1 / "shake_sponge.v",
    C1 / "mldsa87_verify_top.v",
]
TOP_BENCH_PASS = 61


def run(cmd, cwd):
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    return proc.stdout + proc.stderr


def write_bytes_memh(path, data):
    path.write_text("".join(format(b, "02x") + "\n" for b in data),
                    encoding="utf-8")


# --------------------------------------------------------------------------
# 1. Updated top bench of record: AEAD ^ ML-DSA at the board top
# --------------------------------------------------------------------------

def test_top_bench_both_required():
    BUILD.mkdir(exist_ok=True)
    pk = bytes.fromhex((C1 / "vectors" / "wycheproof_tc1_pk.hex")
                       .read_text(encoding="utf-8").strip())
    sig = bytes.fromhex((C1 / "vectors" / "wycheproof_tc1_sig.hex")
                        .read_text(encoding="utf-8").strip())
    assert len(pk) == 2592 and len(sig) == 4627
    pk_memh = BUILD / "top_pk.memh"
    sig_memh = BUILD / "top_sig.memh"
    write_bytes_memh(pk_memh, pk)
    write_bytes_memh(sig_memh, sig)
    out = BUILD / "tb_galactus255_top.vvp"
    sources = [str(p) for p in sorted((CI / "rtl").glob("*.v"))
               if p.name != "galactus255_top.v"]
    sources += [str(s) for s in CORE_SOURCES]
    sources += [str(HERE / "sol_lattice_envelope_aead_mldsa.v"),
                str(HERE / "galactus255_top.v"),
                str(HERE / "tb_galactus255_top.v")]
    result = run(["iverilog", "-g2005", "-I", str(HERE), "-I", str(CI / "tb"),
                  "-I", str(CI / "rtl"), "-o", str(out)] + sources, BUILD)
    assert "error" not in result.lower(), result
    out_text = run(["vvp", "-n", str(out),
                    "+MLPK=" + str(pk_memh), "+MLSIG=" + str(sig_memh)], CI)
    expected = ("RESULT tb_galactus255_top pass=%d fail=0" % TOP_BENCH_PASS)
    assert expected in out_text, out_text[-4000:]
    assert "FAIL " not in out_text, out_text[-4000:]


# --------------------------------------------------------------------------
# 2. Existing envelope suites, unchanged
# --------------------------------------------------------------------------

def run_envelope_suite(pkg_rel, want_pass):
    pkg = SOL / pkg_rel
    out = BUILD / ("env_suite_" + pkg_rel + ".vvp")
    BUILD.mkdir(exist_ok=True)
    sources = [str(pkg / "tb" / "tb_sol_lattice_envelope.v")]
    sources += [str(p) for p in sorted((pkg / "rtl").glob("*.v"))]
    result = run(["iverilog", "-g2005", "-I", str(pkg / "tb"), "-I", str(pkg / "rtl"),
                  "-o", str(out)] + sources, BUILD)
    assert "error" not in result.lower(), result
    out_text = run(["vvp", "-n", str(out)], BUILD)
    expected = "RESULT tb_sol_lattice_envelope pass=%d fail=0" % want_pass
    assert expected in out_text, out_text[-3000:]
    assert "FAIL " not in out_text, out_text[-3000:]


def test_existing_envelope_suite_selfcontained_ci():
    run_envelope_suite("galactus255-selfcontained-ci-2026-12-30", 37)


def test_existing_envelope_suite_p1_bitstream():
    run_envelope_suite("galactus255-hardened-v2-p1-bitstream-2026-12-31", 39)


# --------------------------------------------------------------------------
# 3. WS1 integration suite, unchanged (original wrapper untouched)
# --------------------------------------------------------------------------

def test_ws1_integration_suite_unchanged():
    proc = subprocess.run(
        ["python3", "-m", "pytest", "-q",
         str(WS1 / "test_envelope_mldsa_integration.py")],
        capture_output=True, text=True)
    out = proc.stdout + proc.stderr
    assert proc.returncode == 0, out[-3000:]
    assert "9 passed" in out, out[-3000:]


# --------------------------------------------------------------------------
# 4. C1 verify suite, unchanged
# --------------------------------------------------------------------------

def test_c1_verify_suite_unchanged():
    proc = subprocess.run(
        ["python3", "-m", "pytest", "-q", str(C1 / "test_mldsa87_verify.py")],
        capture_output=True, text=True)
    out = proc.stdout + proc.stderr
    assert proc.returncode == 0, out[-3000:]
    assert "9 passed" in out, out[-3000:]
