import hashlib
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ORIG = REPO / "sol-lattice" / "galactus255-eth-udp-gateway-2026-12-30" / "rtl_support"
SEED = int("9E3779B97F4A7C15F39CC0605CEDC834", 16)
MASK128 = (1 << 128) - 1
SOURCES = [
    HERE / "tb_entropy_conditioner.v",
    HERE / "entropy_conditioner.v",
    HERE / "entropy_health_tests.v",
    HERE / "entropy_source_model.v",
    HERE / "sha256_stream.v",
    HERE / "sha256_core.v",
]


def run_bench(tmp_path):
    iverilog = shutil.which("iverilog")
    vvp = shutil.which("vvp")
    assert iverilog is not None and vvp is not None
    out = tmp_path / "tb_entropy.vvp"
    cmd = [iverilog, "-g2005", "-o", str(out)] + [str(s) for s in SOURCES]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, proc.stderr
    proc = subprocess.run([vvp, str(out)], capture_output=True, text=True, timeout=600)
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def model_bits(count):
    state = SEED
    bits = []
    for _ in range(count):
        bits.append((state >> 127) & 1)
        fb = ((state >> 127) ^ (state >> 125) ^ (state >> 100) ^ (state >> 98)) & 1
        state = ((state << 1) & MASK128) | fb
    return bits


def pack_bits(bits):
    data = bytearray()
    for i in range(0, len(bits), 8):
        value = 0
        for bit in bits[i:i + 8]:
            value = (value << 1) | bit
        data.append(value)
    return bytes(data)


def reference_digest(block_counter):
    raw = pack_bits(model_bits(1024))
    msg = b"G255/ENTROPY/v1" + bytes([0]) + raw + block_counter.to_bytes(4, "big")
    return hashlib.sha256(msg).hexdigest()


def test_bench_all_scenarios(tmp_path):
    text = run_bench(tmp_path)
    assert "TB_ENTROPY_CONDITIONER RESULT checks=23 passed=23 failed=0" in text
    assert "TB_ENTROPY_CONDITIONER PASS" in text
    assert "ENTROPY_BITS_HEALTHY 2048" in text


def test_conditioner_matches_python_reference(tmp_path):
    text = run_bench(tmp_path)
    found1 = re.search(r"ENTROPY_DIGEST1 ([0-9a-f]{64})", text)
    found2 = re.search(r"ENTROPY_DIGEST2 ([0-9a-f]{64})", text)
    assert found1 is not None and found2 is not None
    assert found1.group(1) == reference_digest(0)
    assert found2.group(1) != found1.group(1)
    raw_second = pack_bits(model_bits(2048)[1024:])
    msg = b"G255/ENTROPY/v1" + bytes([0]) + raw_second + (1).to_bytes(4, "big")
    assert found2.group(1) == hashlib.sha256(msg).hexdigest()


def test_model_statistics_support_health_cutoffs():
    bits = model_bits(2048)
    first = bits[:1024]
    assert sum(first) == 501
    run = 1
    longest = 1
    for a, b in zip(bits, bits[1:]):
        run = run + 1 if a == b else 1
        longest = max(longest, run)
    assert longest < 32
    assert sum(first) < 600


def test_sha256_files_match_repo_originals():
    for name in ("sha256_stream.v", "sha256_core.v"):
        assert (HERE / name).read_bytes() == (ORIG / name).read_bytes()


def test_entropy_boundary_is_stated_plainly():
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    model = (HERE / "entropy_source_model.v").read_text(encoding="utf-8")
    conditioner = (HERE / "entropy_conditioner.v").read_text(encoding="utf-8")
    assert "simulation model only" in readme
    assert "nothing in this package creates real entropy" in readme
    assert "SIMULATION MODEL ONLY" in model
    assert "creates no real entropy" in model
    assert "entropy_in" in conditioner
    assert "SP 800-90B" in (HERE / "entropy_health_tests.v").read_text(encoding="utf-8")
