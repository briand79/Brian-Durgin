import ast
import functools
import hashlib
import importlib.util
import atexit
import io
import os
import re
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import tokenize
import urllib.error
import urllib.request
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
GATEWAY = "sol-lattice/galactus255-eth-udp-gateway-2026-12-30"
ALIGNMENT = "sol-lattice/galactus255-sol-alignment-2026-12-30"
PACKAGE = "sol-lattice/galactus255-macos-ci-2026-12-30"
INDEX = "tools/repository/generate_shareable_file_index.py"
RAW_MAIN = "https://raw.githubusercontent.com/briand79/Brian-Durgin/main/"
HASH = chr(35)
DOLLAR = chr(36)


class UniqueLoader(yaml.SafeLoader):
    pass


def construct_unique(loader, node, deep=False):
    seen = set()
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise yaml.constructor.ConstructorError(None, None, "duplicate YAML key: " + str(key), key_node.start_mark)
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_unique)


def locate_workflow():
    override = os.environ.get("SOL_LATTICE_MACOS_WORKFLOW")
    candidates = [Path(override)] if override else [
        HERE / "sol-lattice-macos.yml",
        HERE.parent / "workflow" / "sol-lattice-macos.yml",
    ]
    if not override:
        for base in [HERE, *HERE.parents, Path.cwd()]:
            candidates.append(base / ".github" / "workflows" / "sol-lattice-macos.yml")
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError("sol-lattice-macos.yml")


def is_repo(base):
    return (base / GATEWAY / "test_udp_gateway.py").is_file() and (base / ALIGNMENT / "sol_lattice_wire_codec.py").is_file()


def fetch_main(path):
    request = urllib.request.Request(RAW_MAIN + path, headers={"User-Agent": "Sol-Lattice-AI-Omega-Prime-CI"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


ALIGNMENT_FILES = [ALIGNMENT + "/" + name for name in (
    "sol_lattice_wire_codec.py",
    "sol_lattice_host_driver.py",
    "galactus255_host_driver.py",
    "p0_vectors/manifest.txt",
)]


@functools.lru_cache(maxsize=1)
def local_root():
    override = os.environ.get("SOL_LATTICE_ROOT")
    if override:
        base = Path(override).resolve()
        assert is_repo(base), "SOL_LATTICE_ROOT does not contain the required packages"
        return base
    for base in [HERE, *HERE.parents, Path.cwd(), *Path.cwd().parents]:
        for candidate in (base, base / "reference" / "repo"):
            if is_repo(candidate):
                return candidate.resolve()
    base = Path(tempfile.mkdtemp(prefix="sol-lattice-main-"))
    atexit.register(shutil.rmtree, str(base), True)
    download = list(ALIGNMENT_FILES)
    manifest = fetch_main(ALIGNMENT + "/p0_vectors/manifest.txt")
    assert manifest is not None
    for line in manifest.decode("utf-8").splitlines():
        download.append(ALIGNMENT + "/p0_vectors/" + line.split()[0] + ".hex")
    for path in download:
        content = fetch_main(path)
        assert content is not None, path
        target = base / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    return base


@functools.lru_cache(maxsize=1)
def workflow():
    return yaml.load(locate_workflow().read_text(encoding="utf-8"), Loader=UniqueLoader)


def job():
    jobs = workflow()["jobs"]
    assert len(jobs) == 1
    return next(iter(jobs.values()))


def steps():
    return job()["steps"]


def step(name):
    matches = [s for s in steps() if s.get("name") == name]
    assert len(matches) == 1, name
    return matches[0]


def expanded_commands():
    result = []
    for s in steps():
        if "run" in s:
            text = s["run"]
            for key, value in workflow().get("env", {}).items():
                text = text.replace(DOLLAR + "{" + key + "}", str(value))
                text = re.sub(re.escape(DOLLAR + key) + r"\b", lambda match, v=str(value): v, text)
            result.append(text)
    return "\n".join(result)


def repository_paths():
    text = expanded_commands()
    found = set(re.findall(r"(?:sol-lattice|tools)/[A-Za-z0-9_./-]+", text))
    for value in workflow().get("env", {}).values():
        if str(value).startswith(("sol-lattice/", "tools/")):
            found.add(str(value))
    return sorted(found)


def is_added_package(path):
    return path == PACKAGE or path.startswith(PACKAGE + "/")


@functools.lru_cache(maxsize=None)
def main_exists(path):
    url = RAW_MAIN + path
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Sol-Lattice-AI-Omega-Prime-CI"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status == 200
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return False
        raise


def omega_audit(path):
    text = Path(path).read_text(encoding="utf-8")
    tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    tree = ast.parse(text, filename=str(path))
    standalone = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr):
            value = node.value
            if isinstance(value, ast.Constant) and isinstance(value.value, (str, bytes)):
                standalone += 1
            elif isinstance(value, ast.JoinedStr):
                standalone += 1
    return {
        "hash": text.count(HASH),
        "dollar": text.count(DOLLAR),
        "comments": sum(t.type == tokenize.COMMENT for t in tokens),
        "docstrings": standalone,
    }


def test_yaml_syntax_and_name():
    data = workflow()
    assert isinstance(data, dict)
    assert data["name"] == "Sol Lattice AI Omega Prime macOS CI"
    assert data["permissions"] == {"contents": "read"}
    with pytest.raises(yaml.YAMLError):
        yaml.load("name: first\nname: second\n", Loader=UniqueLoader)


def test_triggers():
    data = workflow()
    triggers = data.get("on", data.get(True))
    assert isinstance(triggers, dict)
    assert set(triggers) == {"push", "pull_request", "workflow_dispatch"}
    assert triggers["push"] == {"branches": ["main"]}
    assert triggers["pull_request"] in (None, {})
    assert triggers["workflow_dispatch"] in (None, {})


def test_runner_and_shell():
    data = workflow()
    current = job()
    assert current["runs-on"] == DOLLAR + "{{ matrix.os }}"
    assert current["timeout-minutes"] == 30
    assert current["strategy"]["fail-fast"] is False
    assert current["strategy"]["matrix"]["os"] == ["macos-14", "macos-15"]
    assert data["defaults"]["run"]["shell"] == "bash"
    assert not current.get("continue-on-error", False)
    assert current["steps"][0]["uses"] == "actions/checkout@v4"
    for s in steps():
        assert not s.get("continue-on-error", False)
        assert "if" not in s
        if "run" in s:
            result = subprocess.run(["bash", "-n"], input=s["run"], text=True, capture_output=True)
            assert result.returncode == 0, result.stderr


def test_installs_dependencies():
    setup = [s for s in steps() if s.get("uses") == "actions/setup-python@v5"]
    assert len(setup) == 1
    assert setup[0]["with"]["python-version"] == "3.11"
    install = shlex.split(step("Install Python test dependencies")["run"])
    assert install[:4] == ["python", "-m", "pip", "install"]
    assert {"pytest", "cryptography", "PyYAML"}.issubset(install[4:])
    assert "brew install icarus-verilog" in step("Install Icarus Verilog")["run"].splitlines()


def test_gateway_suite_command():
    command = step("Run UDP-50255 gateway tests")["run"]
    assert "python -m pytest" in command
    assert DOLLAR + "GATEWAY_DIR/test_udp_gateway.py" in command
    assert workflow()["env"]["GATEWAY_DIR"] == GATEWAY
    assert "293 passed in " in command
    assert "PIPESTATUS" in command
    assert "sol_macos_socket_compat.py" in command


def test_hardware_testbench_command():
    command = step("Run Ethernet and UDP hardware testbench")["run"]
    assert "iverilog -g2001" in command
    assert "tb_eth_udp_bridge.v" in command
    assert "sol_lattice_eth_udp_rx.v" in command
    assert "vvp -n" in command
    assert "TB_ETH_UDP_BRIDGE RESULT checks=547 passed=547 failed=0" in command
    assert "TB_ETH_UDP_BRIDGE PASS" in command


def test_alignment_and_index_commands():
    command = step("Run Sol Lattice wire codec and host driver unit checks")["run"]
    assert PACKAGE + "/test_macos_ci_workflow.py" in expanded_commands()
    assert "alignment_unit" in command
    assert workflow()["env"]["ALIGNMENT_DIR"] == ALIGNMENT
    assert workflow()["env"]["MACOS_CI_DIR"] == PACKAGE
    index = step("Verify shareable file index if present")["run"]
    assert "if [ -f " + INDEX + " ]; then" in index
    assert "python " + INDEX + " --check" in index


@pytest.mark.parametrize("present,exit_code", [(False, 0), (True, 0), (True, 7)])
def test_index_step_is_conditional(tmp_path, present, exit_code):
    if present:
        target = tmp_path / INDEX
        target.parent.mkdir(parents=True)
        target.write_text("import sys\nassert sys.argv[1:] == ['--check']\nsys.exit(" + str(exit_code) + ")\n", encoding="utf-8")
    env = dict(os.environ)
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "python").symlink_to(sys.executable)
    env["PATH"] = str(bindir) + os.pathsep + env["PATH"]
    result = subprocess.run(
        ["bash", "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", step("Verify shareable file index if present")["run"]],
        cwd=str(tmp_path), env=env, text=True, capture_output=True,
    )
    assert result.returncode == exit_code, result.stdout + result.stderr


def test_paths_exist_on_github_main():
    paths = repository_paths()
    required = {
        GATEWAY + "/test_udp_gateway.py",
        GATEWAY + "/tb_eth_udp_bridge.v",
        GATEWAY + "/sol_lattice_eth_udp_rx.v",
        INDEX,
    }
    assert required.issubset(paths)
    in_actions = os.environ.get("GITHUB_ACTIONS") == "true"
    force_main = os.environ.get("SOL_LATTICE_CHECK_MAIN") == "1"
    checkout = local_root()
    for path in paths:
        if is_added_package(path):
            continue
        if path in (GATEWAY, ALIGNMENT, INDEX):
            continue
        if not in_actions or force_main:
            assert main_exists(path), "Missing from briand79/Brian-Durgin main: " + path
        else:
            assert (checkout / path).is_file(), "Missing from checkout: " + path
    for path in [ALIGNMENT + "/" + name for name in ("sol_lattice_wire_codec.py", "sol_lattice_host_driver.py", "galactus255_host_driver.py", "p0_vectors/manifest.txt")]:
        if not in_actions or force_main:
            assert main_exists(path), "Missing from briand79/Brian-Durgin main: " + path
        else:
            assert (checkout / path).is_file(), path
    if not in_actions or force_main:
        assert not main_exists(GATEWAY + "/this-file-does-not-exist.py")


def test_added_package_files_present():
    assert locate_workflow().is_file()
    assert Path(__file__).is_file()
    installed = local_root() / PACKAGE
    if installed.is_dir():
        assert (installed / "test_macos_ci_workflow.py").is_file()
        installed_workflow = local_root() / ".github" / "workflows" / "sol-lattice-macos.yml"
        if installed_workflow.exists():
            assert installed_workflow.read_bytes() == locate_workflow().read_bytes()


def test_omega_clean_python():
    root = local_root()
    files = [
        Path(__file__).resolve(),
        root / GATEWAY / "sol_lattice_udp_gateway.py",
        root / GATEWAY / "test_udp_gateway.py",
        root / ALIGNMENT / "sol_lattice_wire_codec.py",
        root / ALIGNMENT / "sol_lattice_host_driver.py",
        root / ALIGNMENT / "galactus255_host_driver.py",
    ]
    clean = {"hash": 0, "dollar": 0, "comments": 0, "docstrings": 0}
    for path in files:
        if not path.exists() and path.parent == root / GATEWAY and not os.environ.get("GITHUB_ACTIONS"):
            content = fetch_main(GATEWAY + "/" + path.name)
            assert content is not None
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp) / path.name
                target.write_bytes(content)
                assert omega_audit(target) == clean, str(path)
        else:
            assert path.is_file(), str(path)
            assert omega_audit(path) == clean, str(path)
    command = step("Run UDP-50255 gateway tests")["run"]
    start = command.index("cat > ")
    embedded = command[start:].split("<<'PY'\n", 1)[1].split("\nPY", 1)[0]
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "embedded.py"
        target.write_text(embedded, encoding="utf-8")
        assert omega_audit(target) == clean


def test_omega_audit_detects_violations(tmp_path):
    samples = {
        "hash": HASH + " note\nx = 1\n",
        "dollar": "x = " + repr(DOLLAR) + "\n",
        "docstrings": repr("description") + "\nx = 1\n",
    }
    for kind, content in samples.items():
        target = tmp_path / (kind + ".py")
        target.write_text(content, encoding="utf-8")
        assert omega_audit(target)[kind] > 0


def test_socket_compatibility_for_python_311():
    command = step("Run UDP-50255 gateway tests")["run"]
    embedded = command.split("<<'PY'\n", 1)[1].split("\nPY", 1)[0]
    for platform, expected in (("darwin", 26), ("linux", 8)):
        script = (
            "import socket, sys\n"
            "if hasattr(socket, 'IP_PKTINFO'):\n"
            "    delattr(socket, 'IP_PKTINFO')\n"
            "sys.platform = " + repr(platform) + "\n"
            "if sys.platform == 'linux':\n"
            "    socket.IP_PKTINFO = 8\n"
            "exec(compile(sys.stdin.read(), 'compat', 'exec'))\n"
            "print(socket.IP_PKTINFO)\n"
        )
        result = subprocess.run([sys.executable, "-c", script], input=embedded, text=True, capture_output=True)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == str(expected)


@functools.lru_cache(maxsize=None)
def module(name):
    path = local_root() / ALIGNMENT / (name + ".py")
    spec = importlib.util.spec_from_file_location("macos_ci_" + name, str(path))
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


KEY = hashlib.sha256(b"G255-TEST-aead-key").digest()
PAY = bytes((j ^ 0x5A) & 0xFF for j in range(4))


def vector(name):
    path = local_root() / ALIGNMENT / "p0_vectors" / (name + ".hex")
    return bytes(int(x, 16) for x in path.read_text(encoding="utf-8").split())


class Transport:
    def __init__(self, result=0):
        self.writes = []
        self.memory = {}
        self.base = 0
        self.offset = 0
        self.result = result

    def write_reg(self, addr, value):
        self.writes.append((addr, value))
        if addr == 0x62:
            self.base = value
            self.offset = 0
        elif addr == 0x63:
            self.memory[self.base + self.offset] = value
            self.offset += 1

    def read_reg(self, addr):
        if addr == 0x00:
            return int.from_bytes(b"G255", "big")
        if addr == 0x01:
            return 2
        if addr == 0x02:
            return 255
        if addr == 0x61:
            return (self.result << 4) | (1 << 12)
        return 0


def test_alignment_unit_codec_reference_layout():
    wc = module("sol_lattice_wire_codec")
    plain = wc.encode_plaintext(20, 250, 7, 0x6A, 30, 100000, 0x80, b"")
    assert plain.hex() == "47323535010000000000001114fa000000070000006a001e000186a080"
    assert wc.parse_plaintext(plain)["src"] == 20
    master = wc.from_master_dict({"src": 255, "dst": 250, "seq": 3, "all_stop": True}, aead=False)
    assert master[5] == 0x04
    assert wc.parse_plaintext(master)["all_stop"] is True


def test_alignment_unit_codec_all_nodes():
    wc = module("sol_lattice_wire_codec")
    for node in range(1, 256):
        plain = wc.encode_plaintext(node, 256 - node, node, 1, 30, 100000, 0x80, bytes([node]))
        fields = wc.parse_plaintext(plain)
        assert (fields["src"], fields["dst"], fields["seq"], fields["payload"]) == (node, 256 - node, node, bytes([node]))


@pytest.mark.parametrize("bad", [0, 256, -1])
def test_alignment_unit_codec_refuses_invalid_addresses(bad):
    wc = module("sol_lattice_wire_codec")
    for src, dst in ((bad, 250), (20, bad)):
        with pytest.raises(wc.SolLatticeWireError):
            wc.encode_plaintext(src, dst, 1, 1, 30, 100000, 0x80)


def test_alignment_unit_codec_bounds():
    wc = module("sol_lattice_wire_codec")
    full = wc.encode_plaintext(255, 255, 1, 1, 30, 100000, 0x80, bytes(1472 - 29))
    assert len(full) == 1472
    with pytest.raises(wc.SolLatticeWireError):
        wc.encode_plaintext(255, 255, 1, 1, 30, 100000, 0x80, bytes(1472 - 28))
    for bad in (b"", full[:28], vector("plain_flag_b3"), full[:-1]):
        with pytest.raises(wc.SolLatticeWireError):
            wc.parse_plaintext(bad)
    flag = bytearray(wc.encode_plaintext(20, 250, 1, 1, 30, 100000, 0x80))
    flag[5] = 0x08
    with pytest.raises(wc.SolLatticeWireError):
        wc.parse_plaintext(bytes(flag))


def test_alignment_unit_codec_published_vectors():
    wc = module("sol_lattice_wire_codec")
    assert wc.ChaCha20Poly1305 is not None
    manifest = (local_root() / ALIGNMENT / "p0_vectors" / "manifest.txt").read_text(encoding="utf-8").splitlines()
    assert len(manifest) == 15
    for line in manifest:
        name, size = line.split()
        assert len(vector(name)) == int(size)
    plain_cases = [
        ("plain_src255_dst250", wc.encode_plaintext(255, 250, 1, 0x1001, 30, 100000, 0x80, PAY)),
        ("plain_src20_dst255", wc.encode_plaintext(20, 255, 1, 0x1002, 30, 100000, 0x80, PAY)),
        ("plain_src255_dst255", wc.encode_plaintext(255, 255, 2, 0x1003, 30, 100000, 0x80, PAY)),
        ("plain_allstop_to250", wc.encode_plaintext(30, 250, 1, 0x1004, 30, 100000, 0x80, b"", all_stop=True)),
    ]
    for name, encoded in plain_cases:
        assert encoded == vector(name), name
    aead_cases = [
        ("aead_src20_dst250", wc.encode_aead(KEY, (1).to_bytes(12, "big"), 20, 250, 1, 0x2001, 30, 100000, 0x80, PAY), 20, 250),
        ("aead_src255_dst250", wc.encode_aead(KEY, (2).to_bytes(12, "big"), 255, 250, 1, 0x2002, 30, 100000, 0x80, PAY), 255, 250),
        ("aead_src20_dst255", wc.encode_aead(KEY, (3).to_bytes(12, "big"), 20, 255, 2, 0x2003, 30, 100000, 0x80, PAY), 20, 255),
        ("aead_allstop", wc.encode_aead(KEY, (4).to_bytes(12, "big"), 30, 250, 1, 0x2004, 30, 100000, 0x80, b"", all_stop=True), 30, 250),
    ]
    for name, encoded, src, dst in aead_cases:
        assert encoded == vector(name), name
        decoded, fields = wc.decode_aead(KEY, encoded)
        assert (fields["src"], fields["dst"]) == (src, dst)
    with pytest.raises(wc.SolLatticeWireError):
        wc.decode_aead(KEY, vector("aead_tampered"))
    with pytest.raises(wc.SolLatticeWireError):
        wc.decode_aead(bytes(32), vector("aead_src20_dst250"))


class FakeSerial:
    def __init__(self, response=b"K"):
        self.writes = []
        self.response = response

    def write(self, data):
        self.writes.append(bytes(data))

    def read(self, size):
        return self.response[:size]


@pytest.mark.parametrize("name", ["sol_lattice_host_driver", "galactus255_host_driver"])
def test_alignment_unit_driver_serial_frames(name):
    driver = module(name)
    transport = driver.SerialTransport.__new__(driver.SerialTransport)
    serial = FakeSerial()
    transport._ser = serial
    transport.ser = serial
    transport.write_reg(0x55, 100000)
    assert transport._ser.writes == [bytes.fromhex("5755000186a0")]
    transport._ser.response = struct.pack(">I", 0x12345678)
    assert transport.read_reg(0x02) == 0x12345678
    assert transport._ser.writes[-1] == b"R\x02"
    transport._ser.response = b""
    with pytest.raises((RuntimeError, ValueError)):
        transport.write_reg(0x02, 1)
    with pytest.raises((RuntimeError, ValueError)):
        transport.read_reg(0x02)


@pytest.mark.parametrize("name,cls", [
    ("sol_lattice_host_driver", "SolLatticeHostDriver"),
    ("galactus255_host_driver", "Galactus255HostDriver"),
])
def test_alignment_unit_driver_identity_cram_and_auth(name, cls):
    driver = module(name)
    transport = Transport()
    host = getattr(driver, cls)(transport)
    assert host.verify_identity() == ("G255", 2)
    host.load_cram(0x800, b"\x01\x02\x03")
    assert transport.writes == [(0x62, 0x800), (0x63, 1), (0x63, 2), (0x63, 3)]
    transport.writes.clear()
    with pytest.raises(ValueError):
        host.load_cram(8191, b"\x01\x02")
    assert transport.writes == []
    success = host.run_op_auth(5, 3)
    assert transport.writes == [(0x64, 5), (0x65, 3), (0x60, 2)]
    assert success["result"] == 0
    assert not success["aborted"]
    transport.result = 6
    aborted = host.run_op_auth(5, 3)
    assert aborted["result"] == 6
    assert aborted["aborted"]
    transport.result = 5
    with pytest.raises(RuntimeError):
        host.run_op_auth(5, 3)


def test_alignment_unit_driver_domain_separated_pin():
    driver = module("galactus255_host_driver")
    transport = Transport()
    host = driver.Galactus255HostDriver(transport)
    salt = hashlib.sha256(b"G255-TEST-salt").digest()[:16]
    pin = b"20261213"
    digest = host.provision_and_seal(KEY, salt, pin, bytes(60), [bytes(60)] * 11, b"\x01\x02")
    stored = bytes(transport.memory[i] for i in range(driver.CRAM_KEYSTORE_LEN))
    assert driver.PIN_HASH_DOMAIN == b"G255/PIN/v1\x00"
    assert stored[0x20:0x30] == salt
    assert stored[0x30:0x50] == hashlib.sha256(b"G255/PIN/v1\x00" + salt + pin).digest()
    assert stored[0x30:0x50] != hashlib.sha256(salt + pin).digest()
    assert digest == hashlib.sha256(stored).digest()
