"""WS1 envelope / ML-DSA-87 integration tests (2026-12-31).

Runs, in order:
  1. The envelope's existing testbench suites, unchanged, against their own
     filed envelope copies (regression: the integration changes no existing
     file, so these must produce their filed pass counts):
       - galactus255-selfcontained-ci-2026-12-30 tb_sol_lattice_envelope (37)
       - galactus255-hardened-v2-p1-bitstream-2026-12-31 tb_sol_lattice_envelope (39)
  2. The C1 verify package's own pytest suite, unchanged (9 tests:
     5 shake cases, 1 NTT bench, 6 full verifications, vector lengths).
  3. The integrated bench tb_envelope_mldsa.v: the C1 core wired into the
     envelope of record (galactus255-eth-udp-gateway-2026-12-30/rtl_support)
     through sol_lattice_envelope_mldsa. All six C1 verify cases are run
     through the integrated path: the genuine Wycheproof ML-DSA-87 case is
     accepted by the envelope, and every rejection case (tampered signature,
     wrong message, bad hint offset, z-norm violation, wrong context) is
     refused by the envelope with V_AUTH. Each run also checks that an
     unverified envelope is refused, that a core verdict authorises exactly
     one envelope, and that the test override works in both directions
     (5 checks per run, 30 checks total).

Requires iverilog and vvp on PATH. Simulation products go under build/.
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = HERE / "build"
C1 = REPO / "sol-lattice" / "galactus255-mldsa87-verify-2026-12-31"
ENVELOPE = (REPO / "sol-lattice" / "galactus255-eth-udp-gateway-2026-12-30"
            / "rtl_support" / "sol_lattice_envelope.v")
CORE_SOURCES = [
    C1 / "poly_ram.v",
    C1 / "ntt_zeta_rom.v",
    C1 / "ntt_engine.v",
    C1 / "keccak_f1600.v",
    C1 / "shake_sponge.v",
    C1 / "mldsa87_verify_top.v",
]


def run(cmd, cwd):
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    return proc.stdout + proc.stderr


def write_bytes_memh(path, data):
    path.write_text("".join(format(b, "02x") + "\n" for b in data),
                    encoding="utf-8")


def load_vector_pair():
    pk = bytes.fromhex((C1 / "vectors" / "wycheproof_tc1_pk.hex")
                       .read_text(encoding="utf-8").strip())
    sig = bytes.fromhex((C1 / "vectors" / "wycheproof_tc1_sig.hex")
                        .read_text(encoding="utf-8").strip())
    return pk, sig


# --------------------------------------------------------------------------
# 1. Existing envelope suites, unchanged
# --------------------------------------------------------------------------

def run_envelope_suite(pkg_rel, want_pass):
    pkg = REPO / "sol-lattice" / pkg_rel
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
# 2. C1 verify suite, unchanged
# --------------------------------------------------------------------------

def test_c1_verify_suite_unchanged():
    proc = subprocess.run(
        ["python3", "-m", "pytest", "-q", str(C1 / "test_mldsa87_verify.py")],
        capture_output=True, text=True)
    out = proc.stdout + proc.stderr
    assert proc.returncode == 0, out[-3000:]
    assert "9 passed" in out, out[-3000:]


# --------------------------------------------------------------------------
# 3. Integrated path: all six C1 cases through the wrapper
# --------------------------------------------------------------------------

def compile_integrated():
    BUILD.mkdir(exist_ok=True)
    out = BUILD / "tb_envelope_mldsa.vvp"
    cmd = ["iverilog", "-g2005", "-o", str(out)]
    cmd += [str(s) for s in CORE_SOURCES]
    cmd += [str(ENVELOPE), str(HERE / "sol_lattice_envelope_mldsa.v"),
            str(HERE / "tb_envelope_mldsa.v")]
    result = run(cmd, BUILD)
    assert "error" not in result.lower(), result
    return out


def integrated_case(sig, msg, expect, case, ctx=b""):
    bench = compile_integrated()
    pk, _good_sig = load_vector_pair()
    write_bytes_memh(BUILD / "i_pk.memh", pk)
    write_bytes_memh(BUILD / "i_sig.memh", sig)
    write_bytes_memh(BUILD / "i_msg.memh", msg)
    write_bytes_memh(BUILD / "i_ctx.memh", ctx if ctx else b"\x00")
    out = run([
        "vvp", str(bench),
        "+PK=i_pk.memh", "+SIG=i_sig.memh", "+MSG=i_msg.memh",
        "+CTX=i_ctx.memh",
        "+MLEN=" + str(len(msg)), "+CLEN=" + str(len(ctx)),
        "+EXPECT=" + str(expect), "+CASE=" + case,
    ], BUILD)
    assert "TB_ENV_MLDSA PASS" in out, out[-3000:]
    assert "FAIL " not in out, out[-3000:]


def test_integrated_wycheproof_tc1_valid_accepted():
    _pk, sig = load_vector_pair()
    integrated_case(sig, b"Hello world", 1, "integrated_wycheproof_tc1_valid")


def test_integrated_tampered_signature_rejected():
    _pk, sig = load_vector_pair()
    bad = bytearray(sig)
    bad[100] ^= 1
    integrated_case(bytes(bad), b"Hello world", 0, "integrated_tampered_sig")


def test_integrated_wrong_message_rejected():
    _pk, sig = load_vector_pair()
    integrated_case(sig, b"Hellp world", 0, "integrated_wrong_message")


def test_integrated_bad_hint_offset_rejected():
    _pk, sig = load_vector_pair()
    bad = bytearray(sig)
    bad[4619] = 200
    integrated_case(bytes(bad), b"Hello world", 0, "integrated_hint_offset_200")


def test_integrated_z_norm_violation_rejected():
    _pk, sig = load_vector_pair()
    bad = bytearray(sig)
    bad[64] = 0
    bad[65] = 0
    bad[66] = 0
    integrated_case(bytes(bad), b"Hello world", 0, "integrated_z_norm_violation")


def test_integrated_wrong_context_rejected():
    _pk, sig = load_vector_pair()
    integrated_case(sig, b"Hello world", 0, "integrated_nonempty_context",
                    ctx=b"\x01\x02\x03")
