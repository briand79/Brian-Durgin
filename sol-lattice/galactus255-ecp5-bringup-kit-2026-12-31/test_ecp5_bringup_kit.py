import ast
import hashlib
import io
import subprocess
import sys
import tokenize
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
SOURCE_DIR = REPO / "sol-lattice" / "galactus255-hardened-v2-2026-12-30"
KIT_BIT = HERE / "bitstream" / "galactus255_hardened_v2_ecp5_85f.bit"
KIT_SVF = HERE / "bitstream" / "galactus255_hardened_v2_ecp5_85f.svf"
KIT_CONFIG = HERE / "bitstream" / "galactus255_ecp5.config"
EXPECTED_CONFIG = "61d78ba3422574c94247909dac4efd794fff2c35d497e975595efeab34fdadeb"
EXPECTED_CONFIG_BYTES = 15347937
SOURCE_BIT = SOURCE_DIR / "galactus255_hardened_v2_ecp5_85f.bit"
SOURCE_SVF = SOURCE_DIR / "galactus255_hardened_v2_ecp5_85f.svf"
EXPECTED_BIT = "2b8cb2b1f1105ad80770d590807400f9917db6f920273f776bd16396ea228f35"
EXPECTED_SVF = "8a7bc0b29661867e063e170059980abc89f28918bafc8ed022b469ae9ebc91a8"
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def omega_counts(path):
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    docs = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node, clean=False) is not None:
                docs += 1
    comments = sum(1 for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type == tokenize.COMMENT)
    hash_chars = src.count(chr(35))
    dollar_chars = src.count(chr(36))
    return hash_chars, comments, docs, dollar_chars


def run_cmd(args):
    return subprocess.run(args, cwd=str(HERE), capture_output=True, text=True, timeout=60)


def test_bitstream_files_present_and_match_hardened_v2_source():
    assert KIT_BIT.is_file()
    assert KIT_SVF.is_file()
    assert SOURCE_BIT.is_file()
    assert SOURCE_SVF.is_file()
    kit_bit = sha256_file(KIT_BIT)
    kit_svf = sha256_file(KIT_SVF)
    src_bit = sha256_file(SOURCE_BIT)
    src_svf = sha256_file(SOURCE_SVF)
    assert kit_bit == src_bit == EXPECTED_BIT
    assert kit_svf == src_svf == EXPECTED_SVF
    assert KIT_BIT.stat().st_size == SOURCE_BIT.stat().st_size == 1039508
    assert KIT_SVF.stat().st_size == SOURCE_SVF.stat().st_size == 2198528


def test_regenerated_config_present_and_matches_verified_bit():
    if not KIT_CONFIG.is_file():
        pytest.skip("galactus255_ecp5.config is regenerated on demand by the bitstream README recipe; it exceeds the filing connector snapshot limit")
    assert KIT_CONFIG.is_file()
    assert KIT_CONFIG.stat().st_size == EXPECTED_CONFIG_BYTES
    assert sha256_file(KIT_CONFIG) == EXPECTED_CONFIG


def test_flash_sram_dry_run():
    proc = run_cmd(["bash", str(HERE / "flash_ecp5_sram.sh"), "--dry-run", "--board", "ecp5_evn", "--cable", "ft2232"])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "dry-run: SRAM flash not executed" in proc.stdout
    assert EXPECTED_BIT in proc.stdout
    assert "openFPGALoader" in proc.stdout or "ecpprog" in proc.stdout


def test_flash_spi_dry_run():
    proc = run_cmd(["bash", str(HERE / "flash_ecp5_spi.sh"), "--dry-run", "--board", "ecp5_evn"])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "dry-run: SPI flash not executed" in proc.stdout
    assert "openFPGALoader" in proc.stdout
    assert " -f " in proc.stdout
    assert EXPECTED_BIT in proc.stdout


def test_verify_live_board_dry_run():
    proc = run_cmd([sys.executable, str(HERE / "verify_live_ecp5_board.py"), "--mode", "dry-run"])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "PASS chip_id" in proc.stdout
    assert "PASS version" in proc.stdout
    assert "PASS node" in proc.stdout
    assert "PASS key_store_sealed" in proc.stdout
    assert "PASS sol0_refusal" in proc.stdout
    assert "PASS all_stop_flag_bit2" in proc.stdout
    assert "PASS bring-up verification" in proc.stdout


def test_omega_cleanliness_on_all_python_files():
    py_files = sorted(HERE.glob("*.py"))
    assert py_files
    for path in py_files:
        hash_chars, comments, docs, dollar_chars = omega_counts(path)
        assert hash_chars == 0, path.name
        assert comments == 0, path.name
        assert docs == 0, path.name
        assert dollar_chars == 0, path.name


def test_credit_line_in_readme():
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    bitstream_readme = (HERE / "bitstream" / "README.md").read_text(encoding="utf-8")
    assert CREDIT in readme
    assert CREDIT in bitstream_readme


def test_sha256sums_cover_kit_files():
    sums_path = HERE / "SHA256SUMS.txt"
    assert sums_path.is_file()
    listed = {}
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        listed[name] = digest
    files = []
    generated = {"bitstream/galactus255_ecp5.config"}
    for path in sorted(HERE.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS.txt" and "__pycache__" not in path.parts and path.suffix != ".pyc":
            rel = path.relative_to(HERE).as_posix()
            if rel in generated:
                continue
            files.append(rel)
    assert set(listed) == set(files)
    for name, digest in listed.items():
        assert sha256_file(HERE / name) == digest
