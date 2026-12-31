import ast
import hashlib
import io
import math
import os
import random
import re
import shutil
import subprocess
import tempfile
import tokenize
from pathlib import Path

import pytest

OMEGA = 4 * math.pi
PSI0 = 1000
GAMMA_SYNC = 0.05
TAU_SYNC = 20
ELL0 = 1
CORE_MHZ = 48
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
HERE = Path(__file__).resolve().parent
A149_SHA256 = "e0652c286239991ca1b7da65ffb896cbcfc6f39809653ce9d591dc1ee6a2494c"
RTL = (
    "cdc_sync.v",
    "galactus255_board.v",
    "galactus255_top.v",
    "redteam_monitor.v",
    "uart_bus_bridge.v",
)
PROTECTED = {
    'aead_chacha20_poly1305.v': 'e48f92d729dfefad9a90d266666d9e388c4e9f302ed434608ac295286614c7f9',
    'chacha20_core.v': '96057560777641076f053f4c3ddb5f206103b1a5c742f17d250e7cd1470b2db3',
    'eight_laws_gate.v': '87aae71ba80eff61271a8c1ea7086aebbb9473707a15cddae2c8ddebd9160d8e',
    'galactus_crypto.v': '058f99275cbedcf515abe0aa06fc7701132d7a2041a2409f17f61d2f35897ec6',
    'ledger_hash_chain.v': 'd3121558dd04e25e0b2ec94ee942e6ce991c8f78d9f532a14506a27c12e8d8c3',
    'lms_verify.v': '60ca7588dc354ecb04bfa5cb00d588b1e98b3894a8c2a60d6e1efeaff5692947',
    'poly1305_core.v': '7e1390fe2972619605c67fbfb324f9d98ddfa92d6ead6b15f6d7c481fa89f873',
    'qubit_pulse_sequencer.v': '0002a4977920daeca3da67128e9f118b8485dd8b5d49891783643e851fa28968',
    'sha256_core.v': 'c9018df7c4481e9930e361448736ca38c09f0ddf9f5a9fc6d2b9196e585442e2',
    'sha256_stream.v': '4116896db3381f6c7cacd5a0acde0595f6f2e118d74aba0cf84bad387688d6a2',
    'sol_lattice_aead_rx.v': 'f0c30f131a9dd93456cda1cc02b19783444edc7fad042e4b5b31e072c467908c',
    'sol_lattice_envelope.v': '71422244bfc8ed0f62dceb8d6195456c90fdfc0ab66d28e780f434588103e885',
    'sync_fifo.v': '5e8f4996c38e65f85d93a502ab24e7f76a2d9a68ef5dad54ed2a491e527722d0',
    'REGISTER_MAP.md': '7efb104bbb9ba73031198dfb291a7a54e2cfbb8c09d4831cb704a9de4103c618',
}


def locate(name, folder=None):
    candidates = []
    root = Path(os.environ["GALACTUS_ROOT"]).resolve() if "GALACTUS_ROOT" in os.environ else HERE
    if folder:
        candidates.append(root / folder / name)
    candidates.append(root / name)
    candidates.append(HERE / name)
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(name)


def text(name, folder=None):
    return locate(name, folder).read_text(encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Synchronizer:
    def __init__(self, stages, initial=0):
        self.stages = stages
        self.chain = [initial] * stages

    def step(self, value):
        self.chain = [1 if value else 0] + self.chain[:-1]
        return self.output

    @property
    def output(self):
        return self.chain[-1]

    def bounds(self, period_ns=1000 / CORE_MHZ):
        return ((self.stages - 1) * period_ns, self.stages * period_ns)


class Capture:
    def __init__(self, width, stages):
        self.mask = (1 << width) - 1
        self.sync = Synchronizer(stages)
        self.previous = 0
        self.data = 0
        self.valid = 0

    def step(self, strobe, data, reset=False):
        self.valid = 0
        level = self.sync.output
        rising = level and not self.previous
        self.previous = level
        self.sync.step(strobe)
        if reset:
            self.data = 0
        elif rising:
            self.data = data & self.mask
            self.valid = 1
        return self.valid


def gray(value):
    return value ^ (value >> 1)


def ungray(value):
    result = 0
    while value:
        result ^= value
        value >>= 1
    return result


def a149_checks(depth=16, source_period_ns=40, dest_period_ns=10):
    if depth < 2 or depth & (depth - 1):
        raise ValueError("CDC FIFO depth must be a power of two")
    checks = []
    for value in range(depth * 2):
        encoded = gray(value)
        checks.append(ungray(encoded) == value)
        if value:
            checks.append(bin(gray(value - 1) ^ encoded).count("1") == 1)
    sync = Synchronizer(2)
    outputs = [sync.step(value) for value in (1, 1, 0, 0, 1, 1)]
    checks.append(outputs == [0, 1, 1, 0, 0, 1])
    checks.append(sync.bounds(dest_period_ns)[1] == 2 * dest_period_ns)
    checks.append((gray(depth) ^ gray(0)) == gray(depth))
    return checks


def find_a149():
    explicit = os.environ.get("A149_HIL_RIG")
    if explicit:
        return Path(explicit)
    for base in (HERE, *HERE.parents):
        for relative in (
            "hil_rig.py",
            "D_OS_AI_HIL/hil_rig.py",
            "REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/hil_rig.py",
        ):
            path = base / relative
            if path.is_file():
                return path
    return None


def test_a149_original_66_checks():
    checks = a149_checks()
    assert len(checks) == 66
    assert all(checks)


def test_a149_reference_when_available():
    path = find_a149()
    if path is None:
        pytest.skip("Original A149 hil_rig.py is not present; standalone 66-check regression still runs")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {"gray_encode", "gray_decode", "hamming_distance", "TwoFlopSynchronizer", "cdc_regression"}
    nodes = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in nodes} == names
    scope = {"Refused": ValueError}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), scope)
    result = scope["cdc_regression"]()
    assert result["checks"] == 66
    assert result["passed"]
    assert result["synchronizer_outputs"] == [0, 1, 1, 0, 0, 1]


@pytest.mark.parametrize("depth", [0, 1, 3, 12, 15, 31])
def test_a149_refuses_invalid_fifo_depth(depth):
    with pytest.raises(ValueError):
        a149_checks(depth=depth)


@pytest.mark.parametrize("stages", [2, 3])
@pytest.mark.parametrize("initial", [0, 1])
def test_single_bit_latency(stages, initial):
    sync = Synchronizer(stages, initial)
    value = 1 - initial
    for _ in range(2):
        outputs = [sync.step(value) for _ in range(stages)]
        assert outputs == [1 - value] * (stages - 1) + [value]
        value = 1 - value
    low, high = sync.bounds()
    assert low == pytest.approx((stages - 1) * 1000 / 48)
    assert high == pytest.approx(stages * 1000 / 48)
    assert sync.bounds(10) == ((stages - 1) * 10, stages * 10)


@pytest.mark.parametrize("width,stages", [(9, 3), (20, 2)])
def test_strobe_capture(width, stages):
    rng = random.Random(width)
    capture = Capture(width, stages)
    for _ in range(64):
        previous = capture.data
        word = rng.randrange(1 << width)
        for cycle in range(1, stages + 1):
            assert not capture.step(1, word ^ (capture.mask if cycle <= stages else 0))
            assert capture.data == previous
        assert capture.step(1, word)
        assert capture.data == word
        for _ in range(stages + 2):
            assert not capture.step(1, word ^ capture.mask)
            assert capture.data == word
        for _ in range(stages + 2):
            assert not capture.step(0, word ^ capture.mask)
            assert capture.data == word


@pytest.mark.parametrize("width,stages", [(9, 3), (20, 2)])
def test_capture_reset(width, stages):
    capture = Capture(width, stages)
    for _ in range(stages + 1):
        capture.step(1, 0x55)
    assert capture.data == 0x55
    capture.step(1, 0x55, reset=True)
    assert capture.data == 0
    for _ in range(stages + 2):
        assert not capture.step(1, 0xAA)


def test_asynchronous_reset_model():
    chain = [1, 1, 1, 1]
    for rst_n, lock in ((0, 1), (1, 0), (0, 0)):
        chain = [0, 0, 0, 0]
        chain = [1, 1, 1, 1] if not (rst_n and lock) else chain
        assert chain[-1] == 1
        released = []
        for _ in range(4):
            chain = [0] + chain[:-1]
            released.append(chain[-1])
        assert released == [1, 1, 1, 0]


def test_rtl_hierarchy():
    lib = text("cdc_sync.v", "rtl")
    board = text("galactus255_board.v", "rtl")
    top = text("galactus255_top.v", "rtl")
    monitor = text("redteam_monitor.v", "rtl")
    uart = text("uart_bus_bridge.v", "rtl")
    for module in ("cdc_sync_2ff", "cdc_sync_3ff", "cdc_strobe_capture", "cdc_reset_sync"):
        assert re.search(r"\bmodule\s+" + module + r"\b", lib)
    assert lib.count('ASYNC_REG = "TRUE", syn_keep = 1') == 3
    for pin in ("glitch_volt", "glitch_clk", "glitch_temp", "mesh_ok", "tok_miso", "tok_present"):
        assert any("cdc_sync_3ff" in line and ".din(" + pin + ")" in line for line in board.splitlines()), pin
    assert len(re.findall(r"\bcdc_sync_3ff\b", board)) == 6
    assert ".SENSORS_SYNCED(1)" in board
    assert ".SENSORS_SYNCED(SENSORS_SYNCED)" in top
    assert "parameter integer SENSORS_SYNCED = 0" in top
    assert "parameter integer SENSORS_SYNCED = 0" in monitor
    assert "cdc_strobe_capture #(.WIDTH(9), .STAGES(3))" in board
    assert "cdc_strobe_capture #(.WIDTH(20), .STAGES(2))" in board
    assert ".data_in({rx_last, rx_data})" in board
    assert ".data_in({adc_ch, adc_bus})" in board
    assert "cdc_reset_sync u_reset (.clk(clk), .rst_n(rst_n), .pll_lock(pll_lock), .rst(rst));" in board
    assert "always @(posedge clk or negedge release_n)" in lib
    assert "cdc_sync_2ff" in uart
    assert ".uart_rx_sync(uart_rx_sync)" in board
    assert "lfsr[98] ^ uart_rx_sync" in board
    assert not re.search(r"\^\s*uart_rx\s*\}", board)
    assert ".SPI_DIV(6)" in board


def test_constraints():
    lpf = text("ecp5_evn.lpf", "constraints")
    for constraint in (
        'FREQUENCY PORT "clk12" 12.000000 MHz;',
        'FREQUENCY NET "clk" 48.000000 MHz;',
        "BLOCK ASYNCPATHS;",
        "BLOCK RESETPATHS;",
    ):
        assert lpf.count(constraint) == 1
    assert len(re.findall(r"^LOCATE COMP ", lpf, re.MULTILINE)) == 83


def strip_comments(source):
    return re.sub(r"/\*.*?\*/|//[^\n]*", "", source, flags=re.DOTALL)


@pytest.mark.parametrize("name", ["cdc_sync.v", "tb_cdc_option_c.v", "test_cdc_option_c_hil.py"])
def test_new_code_omega_hygiene(name):
    folder = "rtl" if name.endswith(".v") and name.startswith("cdc_") else "tb"
    content = text(name, folder)
    if name.endswith(".py"):
        tokens = list(tokenize.generate_tokens(io.StringIO(content).readline))
        assert not [token for token in tokens if token.type == tokenize.COMMENT]
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                assert not isinstance(node.value.value, str)
        assert chr(36) not in content
    else:
        assert strip_comments(content) == content
        if name == "cdc_sync.v":
            assert chr(36) not in content


def test_modified_rtl_has_no_dollar_signs():
    for name in RTL:
        assert chr(36) not in text(name, "rtl")


def test_omega_constants():
    assert OMEGA == 4 * math.pi
    assert PSI0 == 1000
    assert GAMMA_SYNC == 0.05
    assert TAU_SYNC == 20
    assert math.isclose(1 / GAMMA_SYNC, TAU_SYNC)
    assert ELL0 == 1


def package_files():
    files = [locate(name, "rtl") for name in RTL]
    files += [
        locate("ecp5_evn.lpf", "constraints"),
        locate("tb_cdc_option_c.v", "tb"),
        locate("tb_redteam_monitor.v", "tb"),
        Path(__file__).resolve(),
    ]
    for name in ("README_OPTION_C_2026-12-30.md", "option_c_synth_report_2026-12-30.md"):
        folder = "results" if name.startswith("option_c_synth") else None
        try:
            files.append(locate(name, folder))
        except FileNotFoundError:
            pass
    return files


def test_credit_and_no_obsolete_coder_reference():
    obsolete = "".join(chr(code) for code in (109, 111, 114, 97, 100, 105, 98))
    for path in package_files():
        assert obsolete not in path.read_text(encoding="utf-8").lower(), path.name
    assert CREDIT in Path(__file__).read_text(encoding="utf-8")
    readme = HERE / "README_OPTION_C_2026-12-30.md"
    if readme.is_file():
        assert CREDIT in readme.read_text(encoding="utf-8")


def test_protected_logic_unchanged_in_full_project():
    if not (HERE / "rtl").is_dir():
        pytest.skip("Flat upgrade package does not contain unchanged baseline modules")
    for name, expected in PROTECTED.items():
        path = HERE / name if name.endswith(".md") else HERE / "rtl" / name
        assert digest(path) == expected, name
    top = text("galactus255_top.v", "rtl")
    registers = re.findall(r"R_[A-Z0-9_]+\s*=\s*8'h[0-9A-Fa-f]+", top)
    normalized = chr(10).join(re.sub(r"\s+", "", item) for item in registers)
    assert len(registers) > 60
    assert hashlib.sha256(normalized.encode()).hexdigest() == "be88cdf3554ede3c08f13c93ffccaffd35223990484ef8a470f27c7ba8c2dff1"


def tool(name):
    found = shutil.which(name)
    assert found, name + " is required"
    return found


def test_dedicated_rtl_simulation():
    root = Path(os.environ["GALACTUS_ROOT"]).resolve() if "GALACTUS_ROOT" in os.environ else HERE
    rtl_dir = root / "rtl" if (root / "rtl").is_dir() else HERE
    sources = sorted(rtl_dir.glob("*.v"))
    if rtl_dir == HERE and not (HERE / "eight_laws_gate.v").is_file():
        pytest.skip("Full project RTL is required to simulate the board")
    with tempfile.TemporaryDirectory() as temporary:
        output = str(Path(temporary) / "cdc.vvp")
        tb = locate("tb_cdc_option_c.v", "tb")
        command = [
            tool("iverilog"), "-g2005", "-I", str(rtl_dir), "-I", str(tb.parent),
            "-s", "tb_cdc_option_c", "-o", output, str(tb),
        ] + [str(path) for path in sources]
        compiled = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=120)
        assert compiled.returncode == 0, compiled.stdout + compiled.stderr
        run = subprocess.run([tool("vvp"), "-n", output], cwd=root, capture_output=True, text=True, timeout=300)
        assert run.returncode == 0, run.stdout + run.stderr
        result = re.search(r"^RESULT tb_cdc_option_c pass=(\d+) fail=(\d+)", run.stdout, re.MULTILINE)
        assert result, run.stdout + run.stderr
        assert int(result.group(1)) >= 593
        assert int(result.group(2)) == 0, run.stdout

