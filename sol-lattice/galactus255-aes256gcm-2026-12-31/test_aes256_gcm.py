import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CI = REPO / "sol-lattice" / "galactus255-selfcontained-ci-2026-12-30"
RTL = HERE / "rtl"
TB = HERE / "tb"


def run_bench(tmp_path, name, sources, includes=None):
    iverilog = shutil.which("iverilog")
    vvp = shutil.which("vvp")
    if iverilog is None or vvp is None:
        pytest.fail("iverilog and vvp are required for the RTL benches")
    out = tmp_path / (name + ".vvp")
    cmd = [iverilog, "-g2005", "-o", str(out)]
    if includes is not None:
        cmd += ["-I", str(includes)]
    cmd += [str(s) for s in sources]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    assert proc.returncode == 0, proc.stderr
    proc = subprocess.run([vvp, str(out)], capture_output=True, text=True, timeout=900)
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def test_aes256_core_bench(tmp_path):
    text = run_bench(tmp_path, "tb_aes256_core", [TB / "tb_aes256_core.v", RTL / "aes256_core.v", RTL / "ghash_core.v"])
    assert "RESULT tb_aes256_core pass=3 fail=0" in text
    assert "TB_AES256_CORE PASS" in text


def test_aes256_gcm_bench(tmp_path):
    text = run_bench(tmp_path, "tb_aes256_gcm", [TB / "tb_aes256_gcm.v", RTL / "aes256_core.v", RTL / "ghash_core.v", RTL / "aead_aes256_gcm.v"])
    assert "RESULT tb_aes256_gcm pass=13 fail=0" in text
    assert "TB_AES256_GCM PASS" in text


def test_chacha20_poly1305_regression(tmp_path):
    for name in ("aead_chacha20_poly1305.v", "chacha20_core.v", "poly1305_core.v"):
        assert (CI / "rtl" / name).is_file()
    sources = [CI / "tb" / "tb_chacha20_poly1305.v", CI / "rtl" / "aead_chacha20_poly1305.v", CI / "rtl" / "chacha20_core.v", CI / "rtl" / "poly1305_core.v"]
    text = run_bench(tmp_path, "tb_chacha20_poly1305", sources, includes=CI / "tb")
    assert "RESULT tb_chacha20_poly1305 pass=23 fail=0" in text


def test_package_layout():
    for name in ("aes256_core.v", "ghash_core.v", "aead_aes256_gcm.v"):
        assert (RTL / name).is_file()
    for name in ("tb_aes256_core.v", "tb_aes256_gcm.v"):
        assert (TB / name).is_file()
    assert (HERE / "README.md").is_file()
