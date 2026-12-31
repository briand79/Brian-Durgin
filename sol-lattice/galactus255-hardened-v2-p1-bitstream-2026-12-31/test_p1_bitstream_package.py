import ast
import hashlib
import io
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
BIT = HERE / "galactus255_hardened_v2_p1.bit"
SVF = HERE / "galactus255_hardened_v2_p1.svf"
JSON = HERE / "galactus255_hardened_v2_p1.json"
REPORT = HERE / "TIMING_AND_UTILIZATION_REPORT.md"
README = HERE / "README.md"
SUMS = HERE / "SHA256SUMS.txt"
BIT_SHA = "08d47937035131b612f0f9551a29ba05b3b33b67d82d39b702a56ea77109c30a"
SVF_SHA = "63788ae0f6b40a2f0b278bf846a104c7411df2d9297c5980198604a41c703509"
BIT_BYTES = 1052199
SVF_BYTES = 2225360


def sha256_file(path):
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def omega_counts(path):
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    docs = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node, clean=False) is not None:
                docs += 1
    comments = sum(1 for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type == tokenize.COMMENT)
    return {
        "hash_chars": src.count(chr(35)),
        "comment_tokens": comments,
        "docstrings": docs,
        "dollar_chars": src.count(chr(36)),
    }


def parse_sums():
    rows = {}
    for line in SUMS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        rows[name] = digest
    return rows


def test_bitstream_header_size_and_sha256():
    data = BIT.read_bytes()
    assert BIT.is_file()
    assert len(data) == BIT_BYTES
    assert data.startswith(b"\xff\x00Part: LFE5UM5G-85F-8CABGA381")
    assert b"\x81113043" not in data[:8]
    assert sha256_file(BIT) == BIT_SHA
    sums = parse_sums()
    assert sums["galactus255_hardened_v2_p1.bit"] == BIT_SHA


def test_svf_header_size_and_sha256():
    text = SVF.read_text(encoding="utf-8")
    assert SVF.is_file()
    assert SVF.stat().st_size == SVF_BYTES
    assert text.startswith("HDR\t0;")
    assert "TDO  (81113043)" in text
    assert sha256_file(SVF) == SVF_SHA
    sums = parse_sums()
    assert sums["galactus255_hardened_v2_p1.svf"] == SVF_SHA


def test_synthesis_json_present():
    assert JSON.is_file()
    assert JSON.stat().st_size > 1000000
    payload = JSON.read_text(encoding="utf-8", errors="ignore")
    assert "galactus255_board" in payload
    assert "eight_laws_gate.v" in payload
    assert "sol_lattice_envelope.v" in payload


def test_timing_report_records_fmax_utilization_and_law1():
    text = REPORT.read_text(encoding="utf-8")
    assert REPORT.is_file()
    assert "67.29 MHz" in text
    assert "LUT4" in text
    assert "TRELLIS_FF" in text
    assert "DP16KD" in text
    assert "MULT18X18D" in text
    assert "E_PLANT_LIFE" in text
    assert "bit 6" in text
    assert "0x02" in text
    assert "0x1D" in text
    assert "40/40" in text
    assert "147/147" in text
    assert "39/39" in text
    assert CREDIT in text


def test_p1_rtl_contains_plant_life_bit():
    gate = (HERE / "rtl" / "eight_laws_gate.v").read_text(encoding="utf-8")
    env = (HERE / "rtl" / "sol_lattice_envelope.v").read_text(encoding="utf-8")
    assert "E_PLANT_LIFE = 6" in gate
    assert "effects[E_PLANT_LIFE]" in gate
    assert "eff[6]" in env
    log = (HERE / "logs" / "tb_eight_laws_p1.log").read_text(encoding="utf-8")
    assert "RESULT tb_eight_laws_p1 pass=40 fail=0" in log
    hard = (HERE / "logs" / "tb_hardening_v2.log").read_text(encoding="utf-8")
    assert "RESULT tb_hardening_v2 pass=147 fail=0" in hard
    envlog = (HERE / "logs" / "tb_sol_lattice_envelope.log").read_text(encoding="utf-8")
    assert "RESULT tb_sol_lattice_envelope pass=39 fail=0" in envlog


def test_omega_clean_python_and_credit_line():
    counts = omega_counts(HERE / "test_p1_bitstream_package.py")
    assert counts["hash_chars"] == 0
    assert counts["comment_tokens"] == 0
    assert counts["docstrings"] == 0
    assert counts["dollar_chars"] == 0
    readme = README.read_text(encoding="utf-8")
    assert CREDIT in readme
    assert CREDIT in REPORT.read_text(encoding="utf-8")
    for path in HERE.rglob("*.py"):
        src = path.read_text(encoding="utf-8")
        assert src.count(chr(35)) == 0
        assert src.count(chr(36)) == 0
