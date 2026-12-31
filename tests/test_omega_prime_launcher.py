import ast
import importlib.util
import io
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tokenize
import urllib.error
import urllib.request

import pytest


HERE = Path(__file__).resolve().parent
CANDIDATES = (
    HERE,
    HERE / "tools" / "launchers",
    HERE.parent / "tools" / "launchers",
    HERE.parent / "deliverables",
)
LOCATION = next(
    (directory for directory in CANDIDATES if (directory / "sol_lattice_omega_prime_launcher.py").is_file()),
    HERE,
)
LAUNCHER = LOCATION / "sol_lattice_omega_prime_launcher.py"
WINDOWS = LOCATION / "SOL_LATTICE_OMEGA_PRIME.cmd"
SPEC = importlib.util.spec_from_file_location("sol_lattice_omega_prime_launcher", LAUNCHER)
launcher = importlib.util.module_from_spec(SPEC)
sys.dont_write_bytecode = True
SPEC.loader.exec_module(launcher)

IDS = (
    "d-os-ai-hil",
    "plane-os",
    "phone",
    "laptop",
    "virtual-board",
    "gateway",
    "codec",
    "drivers",
    "live-bridge",
    "ci-sims",
    "ecp5-bringup",
    "iso7816-bridge",
)

STUB = """import json
import os
from pathlib import Path
import sys

print(json.dumps({"script": Path(__file__).name, "args": sys.argv[1:], "cwd": os.getcwd()}))
"""


def cli(root, *args, input_text=None, cwd=None, script=None):
    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, "-B", str(script or LAUNCHER), "--root", str(root), *args],
        input=input_text,
        text=True,
        capture_output=True,
        cwd=str(cwd or root),
        env=environment,
        timeout=30,
    )


@pytest.fixture
def empty(tmp_path):
    root = tmp_path / "empty repository"
    root.mkdir()
    return root


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repository with spaces"
    for key, spec in launcher.PARTS.items():
        path = root / spec["known"][0]
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".py":
            path.write_text(STUB, encoding="utf-8")
        elif path.suffix == ".sh":
            path.write_text('echo "simulation ' + chr(36) + '*"\n', encoding="utf-8")
        else:
            path.write_text("<html><body>simulation</body></html>", encoding="utf-8")
        for dependency in spec["requires"]:
            target = path.parent / dependency
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("{}" if dependency.endswith(".webmanifest") else "\n", encoding="utf-8")
    target = root / "tools" / "launchers"
    target.mkdir(parents=True)
    shutil.copy2(LAUNCHER, target / LAUNCHER.name)
    shutil.copy2(WINDOWS, target / WINDOWS.name)
    return root


def menu_lines(output):
    return [line for line in output.splitlines() if re.match(r"^\s*[0-9]+\. \[", line)]


def test_list_all_ready(repo, empty):
    result = cli(repo, "--list", cwd=empty)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = menu_lines(result.stdout)
    assert len(lines) == 12
    for number, (line, identifier) in enumerate(zip(lines, IDS), 1):
        assert line.strip().startswith(str(number) + ".")
        assert "[READY]" in line
        assert identifier in line
    assert "14 ready, 0 pending PR merge, 0 invalid" in result.stdout
    assert launcher.CREDIT in result.stdout


def test_list_empty_repository_is_pending(empty):
    result = cli(empty, "--list")
    assert result.returncode == 0
    assert result.stderr == ""
    lines = menu_lines(result.stdout)
    assert len(lines) == 12
    assert all("[PENDING PR MERGE]" in line for line in lines)


def test_check_ready_and_pending(repo, empty):
    ready = cli(repo, "--check", "--strict")
    assert ready.returncode == 0, ready.stdout + ready.stderr
    pending = cli(empty, "--check")
    assert pending.returncode == 0
    assert "[PENDING PR MERGE]" in pending.stdout
    strict = cli(empty, "--check", "--strict")
    assert strict.returncode == 1


def test_check_invalid_python(repo):
    path = repo / launcher.PARTS["gateway"]["known"][0]
    path.write_text("def broken(:\n", encoding="utf-8")
    result = cli(repo, "--check")
    assert result.returncode == 1
    assert "[INVALID]" in result.stdout
    assert "Traceback" not in result.stderr


def test_check_invalid_manifest(repo):
    path = (repo / launcher.PARTS["phone-pwa"]["known"][0]).parent / "manifest.webmanifest"
    path.write_text("invalid", encoding="utf-8")
    result = cli(repo, "--check")
    assert result.returncode == 1
    assert "[INVALID]" in result.stdout


def test_check_does_not_write_bytecode(repo):
    assert cli(repo, "--check").returncode == 0
    assert list(repo.rglob("__pycache__")) == []


def test_installed_root_is_independent_of_working_directory(repo, empty):
    installed = repo / "tools" / "launchers" / LAUNCHER.name
    result = subprocess.run(
        [sys.executable, "-B", str(installed), "--list"],
        cwd=str(empty),
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 0
    assert "Repository: " + str(repo.resolve()) in result.stdout
    assert "14 ready" in result.stdout


@pytest.mark.parametrize("number", range(1, 13))
def test_each_menu_entry_launches(repo, number):
    identifier = IDS[number - 1]
    by_id = cli(repo, "--launch", identifier, "--dry-run")
    by_number = cli(repo, "--launch", str(number), "--dry-run")
    assert by_id.returncode == 0, by_id.stdout + by_id.stderr
    assert by_number.returncode == 0, by_number.stdout + by_number.stderr
    assert by_id.stdout == by_number.stdout
    assert "Launching " in by_id.stdout
    assert "Would " in by_id.stdout


@pytest.mark.parametrize("number", range(1, 13))
def test_each_pending_entry_fails_cleanly(empty, number):
    result = cli(empty, "--launch", str(number))
    assert result.returncode == 3
    assert "[PENDING PR MERGE]" in result.stdout
    assert "Traceback" not in result.stdout + result.stderr


@pytest.mark.parametrize(
    "identifier,key",
    [
        ("d-os-ai-hil", "d-os-ai-hil"),
        ("plane-os", "plane-os"),
        ("phone-original", "phone-original"),
        ("phone-pwa", "phone-pwa"),
        ("laptop", "laptop"),
        ("virtual-board", "virtual-board"),
        ("gateway", "gateway"),
        ("codec", "codec"),
        ("sol-driver", "sol-driver"),
        ("galactus-driver", "galactus-driver"),
        ("live-bridge", "live-bridge"),
        ("ci-sims", "ci-sims"),
        ("ecp5-bringup", "ecp5-bringup"),
        ("iso7816-bridge", "iso7816-bridge"),
    ],
)
def test_each_component_resolves_expected_file(repo, identifier, key):
    result = cli(repo, "--launch", identifier, "--dry-run")
    assert result.returncode == 0, result.stdout + result.stderr
    expected = repo / launcher.PARTS[key]["known"][0]
    kind = launcher.PARTS[key]["kind"]
    if kind in ("script", "gateway", "bridge", "bash", "ecp5"):
        assert expected.name in result.stdout
    elif kind == "html":
        assert expected.as_uri() in result.stdout
    else:
        assert "--worker " + key in result.stdout


def test_actual_script_execution_and_forwarded_arguments(repo):
    import json

    result = cli(repo, "--launch", "plane-os", "--", "two words", "--example")
    assert result.returncode == 0, result.stdout + result.stderr
    data = json.loads(result.stdout.splitlines()[-1])
    assert data["script"] == "run_all.py"
    assert data["args"] == ["two words", "--example"]
    assert Path(data["cwd"]) == (repo / launcher.PARTS["plane-os"]["known"][0]).parent

    gateway = cli(repo, "--launch", "gateway")
    assert gateway.returncode == 0
    assert json.loads(gateway.stdout.splitlines()[-1])["args"] == ["--bind-host", "127.0.0.1"]


def test_child_failure_exit_code_is_preserved(repo):
    path = repo / launcher.PARTS["plane-os"]["known"][0]
    path.write_text("raise SystemExit(7)\n", encoding="utf-8")
    assert cli(repo, "--launch", "plane-os").returncode == 7


@pytest.mark.skipif(os.name == "nt" or shutil.which("bash") is None, reason="POSIX Bash unavailable")
def test_simulation_runner_execution(repo):
    result = cli(repo, "--launch", "ci-sims", "--", "--board")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "simulation --board" in result.stdout


def test_html_opens_only_local_file(repo, monkeypatch):
    opened = []
    monkeypatch.setattr(launcher.webbrowser, "open", lambda url: opened.append(url) or True)
    app = launcher.Launcher(repo)
    assert app.launch("laptop") == 0
    assert opened == [(repo / launcher.PARTS["laptop"]["known"][0]).resolve().as_uri()]


def test_partial_phone_and_driver_availability(repo):
    (repo / launcher.PARTS["phone-pwa"]["known"][0]).unlink()
    (repo / launcher.PARTS["sol-driver"]["known"][0]).unlink()
    listing = cli(repo, "--list")
    assert listing.returncode == 0
    assert "[PENDING PR MERGE] phone-pwa:" in listing.stdout
    assert "[READY] phone-original:" in listing.stdout
    phone = cli(repo, "--launch", "phone", "--no-browser")
    assert phone.returncode == 0
    assert "Open file:" in phone.stdout
    drivers = cli(repo, "--launch", "drivers", "--dry-run")
    assert drivers.returncode == 0
    assert "[PENDING PR MERGE] Sol Lattice Host Driver" in drivers.stdout
    assert "--worker galactus-driver" in drivers.stdout


def test_pwa_requires_installable_assets(repo):
    manifest = (repo / launcher.PARTS["phone-pwa"]["known"][0]).parent / "manifest.webmanifest"
    manifest.unlink()
    result = cli(repo, "--launch", "phone-pwa", "--dry-run")
    assert result.returncode == 3
    assert "[PENDING PR MERGE]" in result.stdout


def test_ecp5_kit_stays_pending_when_folder_is_absent(repo):
    path = repo / launcher.PARTS["ecp5-bringup"]["known"][0]
    path.unlink()
    listing = cli(repo, "--list")
    assert listing.returncode == 0
    assert "[PENDING PR MERGE] ecp5-bringup" in listing.stdout
    launch = cli(repo, "--launch", "ecp5-bringup")
    assert launch.returncode == 3
    assert "[PENDING PR MERGE]" in launch.stdout
    iso = cli(repo, "--launch", "iso7816-bridge", "--dry-run")
    assert iso.returncode == 0, iso.stdout + iso.stderr


def test_ecp5_defaults_to_dry_run_and_iso7816_resolves(repo):
    ecp5 = cli(repo, "--launch", "ecp5-bringup", "--dry-run")
    assert ecp5.returncode == 0, ecp5.stdout + ecp5.stderr
    assert "--mode dry-run" in ecp5.stdout
    iso = cli(repo, "--launch", "iso7816-bridge", "--dry-run")
    assert iso.returncode == 0, iso.stdout + iso.stderr
    assert "slcr1_iso7816_chained_bridge.py" in iso.stdout


def test_relocated_components_are_discovered(empty):
    bridge = empty / "sol-lattice" / "new-bridge-2026-12-31" / "sol_lattice_live_gui_bridge.py"
    bridge.parent.mkdir(parents=True)
    bridge.write_text(STUB, encoding="utf-8")
    assert launcher.Resolver(empty).resolve("live-bridge") == bridge.resolve()
    canonical = empty / "sol-lattice-ai-omega-prime" / "sol_lattice_live_gui_bridge.py"
    canonical.parent.mkdir()
    canonical.write_text(STUB, encoding="utf-8")
    assert launcher.Resolver(empty).resolve("live-bridge") == canonical.resolve()


def test_newer_components_take_precedence(repo):
    old = repo / launcher.PARTS["sol-driver"]["known"][1]
    old.parent.mkdir(parents=True, exist_ok=True)
    old.write_text(STUB, encoding="utf-8")
    latest = repo / "sol-lattice" / "galactus255-p1-cleanup-2026-12-30" / "sol_lattice_host_driver.py"
    latest.parent.mkdir(parents=True)
    latest.write_text(STUB, encoding="utf-8")
    assert launcher.Resolver(repo).resolve("sol-driver") == latest.resolve()
    latest.unlink()
    assert launcher.Resolver(repo).resolve("sol-driver") == (
        repo / launcher.PARTS["sol-driver"]["known"][0]
    ).resolve()


@pytest.mark.skipif(os.name == "nt", reason="Symbolic links may require Windows privileges")
def test_symlink_outside_repository_is_rejected(repo, empty):
    path = repo / launcher.PARTS["laptop"]["known"][0]
    outside = empty / "laptop_scenario.html"
    outside.write_text("outside", encoding="utf-8")
    path.unlink()
    path.symlink_to(outside)
    assert launcher.Resolver(repo).resolve("laptop") is None


def test_interactive_menu_visits_all_entries(repo, capsys, monkeypatch):
    answers = []
    for number in range(1, 13):
        answers.append(str(number))
        if number in (3, 8):
            answers.append("3")
    answers.extend(["unknown", "q"])
    iterator = iter(answers)
    app = launcher.Launcher(repo, dry_run=True)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(iterator))
    assert app.interactive() == 0
    output = capsys.readouterr().out
    for entry in launcher.ENTRIES:
        assert "Launching " + entry[1] in output
    assert "Unknown launcher entry: unknown" in output


def test_interactive_pending_and_eof(empty):
    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    installed = empty / "tools" / "launchers"
    installed.mkdir(parents=True)
    shutil.copy2(LAUNCHER, installed / LAUNCHER.name)
    result = subprocess.run(
        [sys.executable, "-B", str(installed / LAUNCHER.name)],
        input="9\n3\n2\n",
        text=True,
        capture_output=True,
        cwd=str(empty),
        env=environment,
        timeout=30,
    )
    assert result.returncode == 0
    assert "[PENDING PR MERGE] Live Local GUI-to-FPGA Verilog Bridge." in result.stdout
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize(
    "args",
    [
        ("--launch", "unknown"),
        ("--list", "--check"),
        ("--list", "--", "extra"),
        ("--strict",),
        ("--dry-run",),
    ],
)
def test_invalid_cli_arguments(empty, args):
    assert cli(empty, *args).returncode == 2


def test_windows_launcher_syntax_and_resolution(repo):
    installed = repo / "tools" / "launchers" / WINDOWS.name
    data = installed.read_bytes()
    text = data.decode("ascii")
    lines = text.splitlines()
    assert lines[:2] == ["@echo off", "setlocal"]
    assert not data.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in data
    assert data.endswith(b"\n")
    invocations = [
        line for line in lines
        if line == 'python "%~dp0sol_lattice_omega_prime_launcher.py" %*'
    ]
    assert len(invocations) == 2
    assert 'set "REPO_ROOT=%~dp0..\\.."' in lines
    assert 'set "SCRIPT=%REPO_ROOT%\\tools\\launchers\\sol_lattice_omega_prime_launcher.py"' in lines

    expanded_root = str(installed.parent) + "/../.."
    target = Path(expanded_root) / "tools" / "launchers" / LAUNCHER.name
    assert target.resolve() == (repo / "tools" / "launchers" / LAUNCHER.name).resolve()
    relative_target = installed.parent / LAUNCHER.name
    assert relative_target.read_bytes() == LAUNCHER.read_bytes()

    labels = [line[1:].lower() for line in lines if line.startswith(":")]
    assert len(labels) == len(set(labels))
    depth = 0
    for line in lines:
        stripped = line.strip()
        for label in re.findall(r"\bgoto\s+([A-Za-z_][A-Za-z0-9_]*)", stripped, re.IGNORECASE):
            assert label.lower() in labels
        assert stripped.count('"') % 2 == 0
        unquoted = re.sub(r'"[^"]*"', '""', stripped)
        depth += unquoted.count("(") - unquoted.count(")")
        assert depth >= 0
    assert depth == 0
    assert "exit /b %ERRORLEVEL%" in lines
    assert lines[-1] == "exit /b %RESULT%"
    result = subprocess.run(
        [sys.executable, "-B", str(target.resolve()), "--check"],
        cwd=str(repo.parent),
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.skipif(os.name != "nt", reason="Native Windows execution")
def test_windows_launcher_native_execution(repo):
    installed = repo / "tools" / "launchers" / WINDOWS.name
    result = subprocess.run(
        ["cmd.exe", "/d", "/c", str(installed), "--list"],
        cwd=str(repo.parent),
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(menu_lines(result.stdout)) == 12


def omega_audit(source):
    tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    tree = ast.parse(source)
    comments = sum(token.type == tokenize.COMMENT for token in tokens)
    docstrings = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if ast.get_docstring(node, clean=False) is not None:
                docstrings += 1
    hash_count = source.count(chr(35))
    dollars = source.count(chr(36))
    return comments, docstrings, hash_count, dollars


@pytest.mark.parametrize("path", [LAUNCHER, Path(__file__).resolve()], ids=["launcher", "tests"])
def test_python_is_omega_clean(path):
    assert omega_audit(path.read_text(encoding="utf-8")) == (0, 0, 0, 0)


def test_omega_audit_detects_violations():
    samples = (
        "value = 1 " + chr(35) + " comment\n",
        chr(34) * 3 + "document" + chr(34) * 3 + "\n",
        "def f():\n    " + chr(34) + "document" + chr(34) + "\n",
        "value = " + chr(34) + chr(36) + chr(34) + "\n",
    )
    for sample in samples:
        assert any(omega_audit(sample))


@pytest.mark.skipif(os.name == "nt", reason="POSIX signal termination")
@pytest.mark.parametrize("identifier", ["d-os-ai-hil", "phone", "phone-pwa"])
def test_local_web_servers(empty, identifier):
    actual = actual_repository()
    if actual is None:
        pytest.skip("Actual repository snapshot is not available")
    resolver = launcher.Resolver(actual)
    key = "d-os-ai-hil" if identifier == "d-os-ai-hil" else "phone-pwa"
    if resolver.resolve(key) is None:
        pytest.skip("Component is pending")
    process = subprocess.Popen(
        [sys.executable, "-B", str(LAUNCHER), "--root", str(actual), "--no-browser", "--launch", identifier],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    try:
        import select

        url = None
        output = []
        import time

        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            readable, _, _ = select.select([process.stdout], [], [], 0.2)
            if readable:
                line = process.stdout.readline()
                if not line:
                    break
                output.append(line)
                if line.startswith("Open http://127.0.0.1:"):
                    url = line.strip().split(" ", 1)[1]
                    break
        assert url is not None, "".join(output)
        with urllib.request.urlopen(url, timeout=10) as response:
            page = response.read().decode("utf-8")
            assert response.status == 200
            assert launcher.SYSTEM_NAME in page or identifier == "phone-pwa"
        from urllib.parse import urlsplit

        parsed = urlsplit(url)
        base = parsed.scheme + "://" + parsed.netloc
        if identifier == "d-os-ai-hil":
            with urllib.request.urlopen(base + "/report.json", timeout=10) as response:
                import json

                assert json.load(response)["passed"] is True
        else:
            with urllib.request.urlopen(base + "/pwa/manifest.webmanifest", timeout=10) as response:
                assert response.headers.get_content_type() == "application/manifest+json"
            with urllib.request.urlopen(base + "/pwa/sw.js", timeout=10) as response:
                assert response.status == 200
            routes = ["/pwa/../README.md", "/pwa/README.md"]
            if identifier == "phone" and resolver.resolve("phone-original") is not None:
                with urllib.request.urlopen(base + "/original/phone_simulator.html", timeout=10) as response:
                    assert response.status == 200
            for route in routes:
                with pytest.raises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(base + route, timeout=10)
                assert error.value.code == 404
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGTERM)
        process.wait(timeout=10)
        process.stdout.close()


def actual_repository():
    override = os.environ.get("SOL_LATTICE_TEST_ROOT")
    if override and Path(override).is_dir():
        return Path(override).resolve()
    for parent in (HERE, *HERE.parents):
        if (parent / "sol-lattice").is_dir():
            return parent
    return None


def test_actual_repository_pending_ecp5_and_ready_iso7816():
    actual = actual_repository()
    if actual is None:
        pytest.skip("Actual repository snapshot is not available")
    listing = cli(actual, "--list")
    assert listing.returncode == 0, listing.stdout + listing.stderr
    resolver = launcher.Resolver(actual)
    if resolver.resolve("ecp5-bringup") is None:
        assert "[PENDING PR MERGE] ecp5-bringup" in listing.stdout
        pending = cli(actual, "--launch", "ecp5-bringup")
        assert pending.returncode == 3
        assert "[PENDING PR MERGE]" in pending.stdout
    if resolver.resolve("iso7816-bridge") is not None:
        result = cli(actual, "--launch", "iso7816-bridge")
        assert result.returncode == 0, result.stdout + result.stderr
        assert "PASS" in result.stdout


@pytest.mark.parametrize("identifier", ["1", "2", "7", "8"])
def test_actual_repository_components(identifier):
    actual = actual_repository()
    if actual is None:
        pytest.skip("Actual repository snapshot is not available")
    resolver = launcher.Resolver(actual)
    entry = launcher.lookup(identifier)
    if not any(resolver.resolve(key) for key in entry[2]):
        pytest.skip("Component is pending")
    extra = ("--", "--report") if identifier == "1" else ()
    result = cli(actual, "--launch", identifier, *extra)
    assert result.returncode == 0, result.stdout + result.stderr
