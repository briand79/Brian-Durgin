import hashlib
import random
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
VECTORS = HERE / "vectors"
Q = 8380417
N = 256
ZETA = 1753


def bitrev8(x):
    return int(format(x, "08b")[::-1], 2)


def ntt(a):
    a = list(a)
    k = 0
    ln = 128
    while ln >= 1:
        start = 0
        while start < N:
            k += 1
            z = pow(ZETA, bitrev8(k), Q)
            for j in range(start, start + ln):
                t = z * a[j + ln] % Q
                a[j + ln] = (a[j] - t) % Q
                a[j] = (a[j] + t) % Q
            start += 2 * ln
        ln //= 2
    return a


def invntt(a):
    a = list(a)
    k = 256
    ln = 1
    while ln < N:
        start = 0
        while start < N:
            k -= 1
            z = (-pow(ZETA, bitrev8(k), Q)) % Q
            for j in range(start, start + ln):
                t = a[j]
                a[j] = (t + a[j + ln]) % Q
                a[j + ln] = z * ((t - a[j + ln]) % Q) % Q
            start += 2 * ln
        ln *= 2
    return [x * 8347681 % Q for x in a]


def naive_mul(a, b):
    c = [0] * N
    for i in range(N):
        for j in range(N):
            if i + j < N:
                c[i + j] = (c[i + j] + a[i] * b[j]) % Q
            else:
                c[i + j - N] = (c[i + j - N] - a[i] * b[j]) % Q
    return c


def write_memh(path, data, width):
    lines = []
    for v in data:
        lines.append(format(v, "0" + str(width) + "x"))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_bytes_memh(path, data):
    write_memh(path, list(data), 2)


def run(cmd):
    proc = subprocess.run(cmd, cwd=str(BUILD), capture_output=True, text=True)
    return proc.stdout + proc.stderr


def compile_bench(out_name, sources):
    BUILD.mkdir(exist_ok=True)
    cmd = ["iverilog", "-g2005", "-o", str(BUILD / out_name)]
    cmd += [str(s) for s in sources]
    result = run(cmd)
    assert "error" not in result.lower(), result


def shake_case(mode, data, outlen):
    tag = "shake_" + str(mode) + "_" + str(len(data)) + "_" + str(outlen)
    write_bytes_memh(BUILD / (tag + "_in.memh"), data)
    if mode == 0:
        exp = hashlib.shake_128(data).digest(outlen)
    elif mode == 1:
        exp = hashlib.shake_256(data).digest(outlen)
    else:
        exp = hashlib.sha3_256(data).digest()
    write_bytes_memh(BUILD / (tag + "_exp.memh"), exp)
    out = run([
        "vvp", str(BUILD / "tb_shake.vvp"),
        "+MODE=" + str(mode),
        "+ILEN=" + str(len(data)),
        "+OLEN=" + str(outlen),
        "+IN=" + tag + "_in.memh",
        "+EXP=" + tag + "_exp.memh",
    ])
    assert "TB_SHAKE PASS" in out, out


def test_shake_sponge_vectors():
    compile_bench("tb_shake.vvp", [HERE / "keccak_f1600.v", HERE / "shake_sponge.v", HERE / "tb_shake.v"])
    shake_case(0, b"", 64)
    shake_case(0, bytes([170] * 167), 64)
    shake_case(0, bytes([85] * 168), 64)
    shake_case(1, bytes(range(200)), 100)
    shake_case(2, b"abc", 32)


def test_ntt_against_naive_product():
    compile_bench("tb_ntt.vvp", [HERE / "poly_ram.v", HERE / "ntt_zeta_rom.v", HERE / "ntt_engine.v", HERE / "tb_ntt.v"])
    rng = random.Random(99)
    a = [rng.randrange(Q) for _ in range(N)]
    b = [rng.randrange(Q) for _ in range(N)]
    write_memh(BUILD / "ntt_a.memh", a, 6)
    write_memh(BUILD / "ntt_b.memh", b, 6)
    write_memh(BUILD / "ntt_ntta.memh", ntt(a), 6)
    write_memh(BUILD / "ntt_prod.memh", naive_mul(a, b), 6)
    out = run([
        "vvp", str(BUILD / "tb_ntt.vvp"),
        "+A=ntt_a.memh",
        "+B=ntt_b.memh",
        "+NTTA=ntt_ntta.memh",
        "+PROD=ntt_prod.memh",
    ])
    assert "TB_NTT PASS" in out, out


def load_vector_pair():
    pk = bytes.fromhex((VECTORS / "wycheproof_tc1_pk.hex").read_text(encoding="utf-8").strip())
    sig = bytes.fromhex((VECTORS / "wycheproof_tc1_sig.hex").read_text(encoding="utf-8").strip())
    return pk, sig


def verify_case(sig, msg, expect, case, ctx=b""):
    pk, good_sig = load_vector_pair()
    write_bytes_memh(BUILD / "v_pk.memh", pk)
    write_bytes_memh(BUILD / "v_sig.memh", sig)
    write_bytes_memh(BUILD / "v_msg.memh", msg)
    write_bytes_memh(BUILD / "v_ctx.memh", ctx if ctx else b"\x00")
    out = run([
        "vvp", str(BUILD / "tb_verify.vvp"),
        "+PK=v_pk.memh",
        "+SIG=v_sig.memh",
        "+MSG=v_msg.memh",
        "+CTX=v_ctx.memh",
        "+MLEN=" + str(len(msg)),
        "+CLEN=" + str(len(ctx)),
        "+EXPECT=" + str(expect),
        "+CASE=" + case,
    ])
    assert "TB_VERIFY PASS" in out, out


def compile_verify():
    compile_bench("tb_verify.vvp", [
        HERE / "poly_ram.v",
        HERE / "ntt_zeta_rom.v",
        HERE / "ntt_engine.v",
        HERE / "keccak_f1600.v",
        HERE / "shake_sponge.v",
        HERE / "mldsa87_verify_top.v",
        HERE / "tb_verify.v",
    ])


def test_verify_wycheproof_tc1_valid():
    compile_verify()
    pk, sig = load_vector_pair()
    verify_case(sig, b"Hello world", 1, "wycheproof_tc1_valid")


def test_verify_tampered_signature_rejected():
    pk, sig = load_vector_pair()
    bad = bytearray(sig)
    bad[100] ^= 1
    verify_case(bytes(bad), b"Hello world", 0, "tampered_sig_byte100")


def test_verify_wrong_message_rejected():
    pk, sig = load_vector_pair()
    verify_case(sig, b"Hellp world", 0, "wrong_message")


def test_verify_bad_hint_encoding_rejected():
    pk, sig = load_vector_pair()
    bad = bytearray(sig)
    bad[4619] = 200
    verify_case(bytes(bad), b"Hello world", 0, "hint_offset_200")


def test_verify_z_norm_violation_rejected():
    pk, sig = load_vector_pair()
    bad = bytearray(sig)
    bad[64] = 0
    bad[65] = 0
    bad[66] = 0
    verify_case(bytes(bad), b"Hello world", 0, "z_norm_violation")


def test_verify_nonempty_context_rejected():
    pk, sig = load_vector_pair()
    verify_case(sig, b"Hello world", 0, "nonempty_context", ctx=b"\x01\x02\x03")


def test_vector_file_lengths():
    pk, sig = load_vector_pair()
    assert len(pk) == 2592
    assert len(sig) == 4627
