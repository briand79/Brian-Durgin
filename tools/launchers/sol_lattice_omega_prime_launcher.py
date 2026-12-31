import argparse
import html
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import webbrowser
from urllib.parse import unquote, urlsplit


SYSTEM_NAME = "Sol Lattice AI Omega Prime"
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
READY = "[READY]"
PENDING = "[PENDING PR MERGE]"
INVALID = "[INVALID]"
OLD = "sol-lattice/sol_ai_lattice-2026-12-20"
CODE = OLD + "/lattice/code"
ALIGN = "sol-lattice/galactus255-sol-alignment-2026-12-30"
PWA = "sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30"
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "build_sim", "D_OS_AI_HIL_nested"}
CANONICAL = ("sol-lattice-ai-omega-prime", "sol-lattice/sol-lattice-ai-omega-prime")


def part(key, title, kind, names, known, requires=()):
    return {
        "key": key,
        "title": title,
        "kind": kind,
        "names": tuple(names),
        "known": tuple(known),
        "requires": tuple(requires),
    }


PARTS = {
    p["key"]: p
    for p in (
        part("d-os-ai-hil", "D_OS_AI_HIL GUI / OS", "hil", ("hil_rig.py",),
             (CODE + "/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/hil_rig.py",), ("core.py",)),
        part("plane-os", "plane_base_omega_os_ops", "script", ("run_all.py",),
             (CODE + "/plane_base_omega_os_ops_2026_12_19/code/run_all.py",)),
        part("phone-original", "Original Phone Simulator", "html", ("phone_simulator.html",),
             (OLD + "/phone_simulator.html",)),
        part("phone-pwa", "Sol Lattice AI Omega Prime PWA", "pwa", ("phone_simulator_omega_prime.html",),
             (PWA + "/phone_simulator_omega_prime.html",),
             ("manifest.webmanifest", "sw.js", "icons/icon-192.png", "icons/icon-512.png")),
        part("laptop", "Laptop Scenario Simulator", "html", ("laptop_scenario.html",),
             (OLD + "/laptop_scenario.html",)),
        part("virtual-board", "Galactus-255 Virtual Motherboard Simulator", "html",
             ("galactus255_virtual_board.html", "galactus255_virtual_board_v2_p1.html"),
             ("sol-lattice/galactus255-virtual-board-2026-12-30/galactus255_virtual_board.html",)),
        part("gateway", "UDP-50255 Host Gateway Daemon", "gateway", ("sol_lattice_udp_gateway.py",),
             ("sol-lattice/galactus255-eth-udp-gateway-2026-12-30/sol_lattice_udp_gateway.py",)),
        part("codec", "17-Byte Binary ChaCha20-Poly1305 Wire Codec", "codec", ("sol_lattice_wire_codec.py",),
             (ALIGN + "/sol_lattice_wire_codec.py",)),
        part("sol-driver", "Sol Lattice Host Driver", "sol-driver", ("sol_lattice_host_driver.py",),
             (ALIGN + "/sol_lattice_host_driver.py",
              CODE + "/verified-fixes-2026-12-19/advanced-fixes/sol_lattice_host_driver.py")),
        part("galactus-driver", "Galactus-255 Host Driver", "galactus-driver", ("galactus255_host_driver.py",),
             (ALIGN + "/galactus255_host_driver.py",
              CODE + "/verified-fixes-2026-12-19/advanced-fixes/galactus255_host_driver.py")),
        part("live-bridge", "Live Local GUI-to-FPGA Verilog Bridge", "bridge", ("sol_lattice_live_gui_bridge.py",),
             ("sol-lattice/galactus255-live-gui-bridge-2026-12-30/sol_lattice_live_gui_bridge.py",
              "sol-lattice/sol-lattice-live-gui-bridge-2026-12-30/sol_lattice_live_gui_bridge.py")),
        part("ci-sims", "Self-Contained Galactus-255 Chip & Board Simulations", "bash", ("run_ci_sims.sh",),
             ("sol-lattice/galactus255-selfcontained-ci-2026-12-30/run_ci_sims.sh",)),
        part("ecp5-bringup", "ECP5-5G Hardware Bring-Up and Flashing Kit", "ecp5", ("verify_live_ecp5_board.py",),
             ("sol-lattice/galactus255-ecp5-bringup-kit-2026-12-31/verify_live_ecp5_board.py",),
             ("flash_ecp5_sram.sh", "flash_ecp5_spi.sh", "flash_ecp5_windows.cmd")),
        part("iso7816-bridge", "ISO 7816 Chained Smart-Card-to-SPI Bridge", "script",
             ("slcr1_iso7816_chained_bridge.py",),
             ("sol-lattice/galactus255-iso7816-chaining-2026-12-31/slcr1_iso7816_chained_bridge.py",)),
    )
}

ENTRIES = (
    ("d-os-ai-hil", "D_OS_AI_HIL GUI / OS", ("d-os-ai-hil",)),
    ("plane-os", "plane_base_omega_os_ops", ("plane-os",)),
    ("phone", "Phone Simulator (original + PWA)", ("phone-original", "phone-pwa")),
    ("laptop", "Laptop Scenario Simulator", ("laptop",)),
    ("virtual-board", "Galactus-255 Virtual Motherboard Simulator", ("virtual-board",)),
    ("gateway", "UDP-50255 Host Gateway Daemon", ("gateway",)),
    ("codec", "17-Byte Binary ChaCha20-Poly1305 Wire Codec", ("codec",)),
    ("drivers", "Host Drivers (Sol Lattice + Galactus-255)", ("sol-driver", "galactus-driver")),
    ("live-bridge", "Live Local GUI-to-FPGA Verilog Bridge", ("live-bridge",)),
    ("ci-sims", "Self-Contained Galactus-255 Chip & Board Simulations", ("ci-sims",)),
    ("ecp5-bringup", "ECP5-5G Hardware Bring-Up and Flashing Kit", ("ecp5-bringup",)),
    ("iso7816-bridge", "ISO 7816 Chained Smart-Card-to-SPI Bridge", ("iso7816-bridge",)),
)


def find_root(override=None, location=None):
    if override is not None:
        return Path(override).expanduser().resolve()
    here = Path(location or __file__).resolve()
    for parent in here.parents:
        if (parent / "sol-lattice").is_dir() or (parent / "sol-lattice-ai-omega-prime").is_dir():
            return parent
    if here.parent.name == "launchers" and here.parent.parent.name == "tools":
        return here.parents[2]
    current = Path.cwd().resolve()
    for parent in (current, *current.parents):
        if (parent / "sol-lattice").is_dir() or (parent / "sol-lattice-ai-omega-prime").is_dir():
            return parent
    return here.parent


def inside(root, path):
    try:
        resolved = Path(path).resolve()
        resolved.relative_to(Path(root).resolve())
        return resolved
    except (OSError, ValueError, RuntimeError):
        return None


def matches_part(spec, path):
    if path.name not in spec["names"]:
        return False
    parents = path.parts[:-1]
    if any(name in SKIP_DIRS for name in parents):
        return False
    if spec["key"] == "d-os-ai-hil":
        return "D_OS_AI_HIL" in parents or any(name in CANONICAL_NAMES for name in parents)
    if spec["key"] == "plane-os":
        return any(name.startswith("plane_base_omega_os_ops") for name in parents) or any(
            name in CANONICAL_NAMES for name in parents
        ) and (path.parent / "os_core.py").is_file()
    return True


CANONICAL_NAMES = {"sol-lattice-ai-omega-prime"}


class Resolver:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.index = None

    def scan(self):
        if self.index is not None:
            return self.index
        names = {name for spec in PARTS.values() for name in spec["names"]}
        found = {name: [] for name in names}
        bases = [self.root / name for name in CANONICAL] + [self.root / "sol-lattice"]
        for name in names:
            candidate = self.root / name
            try:
                if candidate.is_file():
                    found[name].append(candidate)
            except OSError:
                pass
        seen = set()
        for base in bases:
            if not base.is_dir():
                continue
            for directory, dirs, files in os.walk(base, followlinks=False):
                current = Path(directory)
                if current in seen:
                    dirs[:] = []
                    continue
                seen.add(current)
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                for name in files:
                    if name in found:
                        found[name].append(current / name)
        self.index = found
        return found

    def usable(self, spec, candidate):
        resolved = inside(self.root, candidate)
        if resolved is None:
            return None
        try:
            if not resolved.is_file():
                return None
            for name in spec["requires"]:
                dependency = inside(self.root, resolved.parent / name)
                if dependency is None or not dependency.is_file():
                    return None
        except OSError:
            return None
        return resolved

    def relative(self, path):
        return Path(path).relative_to(self.root).as_posix()

    def resolve(self, key):
        spec = PARTS[key]
        for base in CANONICAL:
            for name in spec["names"]:
                for candidate in (self.root / base / name, self.root / base / "tools" / name):
                    resolved = self.usable(spec, candidate)
                    if resolved is not None and matches_part(spec, Path(self.relative(resolved))):
                        return resolved
        candidates = []
        index = self.scan()
        for name in spec["names"]:
            for candidate in index.get(name, []):
                rel = Path(self.relative(candidate))
                if not matches_part(spec, rel):
                    continue
                resolved = self.usable(spec, candidate)
                if resolved is not None:
                    candidates.append(resolved)
        if candidates:
            return sorted(candidates, key=lambda p: self.priority(spec, p))[0]
        return None

    def priority(self, spec, path):
        rel = self.relative(path)
        parts = PurePosixPath(rel).parts
        if parts and parts[0] in CANONICAL_NAMES:
            return (0, "", 0, rel)
        if rel.startswith(CANONICAL[1] + "/"):
            return (0, "", 0, rel)
        known_rank = 0 if spec["known"][0] == rel else 1
        dates = re.findall(r"20[0-9]{2}[-_][0-9]{2}[-_][0-9]{2}", rel)
        date = dates[0].replace("_", "-") if dates else ""
        reverse = "".join(chr(255 - ord(c)) if c.isdigit() else c for c in date)
        updated = 0 if "p1" in rel and date >= "2026-12-30" else 1
        if spec["key"] in ("d-os-ai-hil", "plane-os", "phone-original", "laptop"):
            return (1, "", known_rank, rel)
        return (1, reverse or "zzzzzzzzzz", updated * 10 + known_rank, rel)


def find_bash():
    if os.name == "nt":
        locations = []
        for env in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            value = os.environ.get(env)
            if value:
                locations.extend((
                    Path(value) / "Git" / "bin" / "bash.exe",
                    Path(value) / "Programs" / "Git" / "bin" / "bash.exe",
                ))
        git = shutil.which("git")
        if git:
            git_root = Path(git).resolve().parent.parent
            locations.extend((git_root / "bin" / "bash.exe", git_root.parent / "bin" / "bash.exe"))
        for location in locations:
            if location.is_file():
                return str(location)
    return shutil.which("bash")


def group_status(statuses):
    if INVALID in statuses:
        return INVALID
    if READY in statuses:
        return READY
    return PENDING


def load_module(path, name):
    path = Path(path).resolve()
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError("Cannot load " + str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class MemoryTransport:
    def __init__(self):
        self.registers = {
            0x00: int.from_bytes(b"G255", "big"),
            0x01: 1,
            0x02: 1,
            0x03: 0,
        }

    def read_reg(self, address):
        return self.registers.get(address, 0)

    def write_reg(self, address, value):
        self.registers[address] = value

    def close(self):
        return None


def codec_demo(path, args):
    if args:
        print("The wire codec demonstration does not take additional arguments.")
        return 2
    codec = load_module(path, "sol_lattice_launcher_codec")
    fields = (1, 255, 1, 1, 30, int(time.time()), codec.DECL_BIT)
    body = codec.build_body(*fields)
    plain = codec.encode_plaintext(*fields)
    if len(body) != 17:
        raise ValueError("Expected a 17-byte binary body")
    decoded = codec.parse_plaintext(plain)
    if decoded["src"] != 1 or decoded["dst"] != 255:
        raise ValueError("Plaintext round trip failed")
    key = os.urandom(32)
    nonce = os.urandom(12)
    encrypted = codec.encode_aead(key, nonce, *fields)
    restored, authenticated = codec.decode_aead(key, encrypted)
    if restored[12:] != body or authenticated["dst"] != 255:
        raise ValueError("ChaCha20-Poly1305 round trip failed")
    tampered = encrypted[:-1] + bytes([encrypted[-1] ^ 1])
    try:
        codec.decode_aead(key, tampered)
    except codec.SolLatticeWireError:
        pass
    else:
        raise ValueError("Tampered envelope was accepted")
    print("17-byte body: " + body.hex())
    print("Plaintext envelope: " + str(len(plain)) + " bytes, round trip PASS")
    print("ChaCha20-Poly1305 envelope: " + str(len(encrypted)) + " bytes, round trip PASS")
    print("Tamper detection: PASS")
    return 0


def driver_demo(path, kind, args):
    if args:
        print("The offline driver demonstration does not take additional arguments.")
        return 2
    module = load_module(path, "sol_lattice_launcher_" + kind.replace("-", "_"))
    transport = MemoryTransport()
    if kind == "sol-driver":
        driver = module.SolLatticeHostDriver(transport)
    else:
        driver = module.Galactus255HostDriver(transport)
    identity = driver.verify_identity()
    print(path.name + ": offline identity " + str(identity[0]) + ", version " + str(identity[1]) + " PASS")
    return 0


def json_text(value):
    return json.dumps(value, indent=2, default=str)


def hil_demo(path, args, port, open_browser):
    if any(arg != "--report" for arg in args):
        print("Usage: --launch d-os-ai-hil -- [--report]")
        return 2
    module = load_module(path, "sol_lattice_launcher_hil")
    report = module.hil_report()
    if "--report" in args:
        print(json_text(report))
        return 0 if report.get("passed") else 1
    if not report.get("passed"):
        print(json_text(report))
        return 1
    core = load_module(path.parent / "core.py", "sol_lattice_launcher_core")

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            route = urlsplit(self.path).path
            if route not in ("/", "/index.html", "/report.json"):
                self.send_error(404)
                return
            current = module.hil_report() if route == "/report.json" else report
            if route == "/report.json":
                body = json_text(current).encode("utf-8")
                content_type = "application/json; charset=utf-8"
            else:
                rows = "".join(
                    "<tr><td>" + str(node) + "</td><td>" + html.escape(str(core.band_for_act(node))) + "</td></tr>"
                    for node in (1, 16, 96, 166, 216, 255)
                )
                page = (
                    "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
                    "<meta name='viewport' content='width=device-width,initial-scale=1'>"
                    "<title>" + SYSTEM_NAME + " - D_OS_AI_HIL</title>"
                    "<style>body{font-family:system-ui,sans-serif;background:rgb(16,24,32);color:rgb(232,241,245);"
                    "max-width:1000px;margin:auto;padding:24px}pre{white-space:pre-wrap;background:rgb(24,38,50);"
                    "padding:16px;border-radius:8px}a{color:rgb(112,214,255)}td{padding:4px 18px 4px 0}</style>"
                    "</head><body><h1>" + SYSTEM_NAME + "</h1><h2>D_OS_AI_HIL</h2>"
                    "<p>Local simulation. No physical hardware is attached.</p>"
                    "<h3>Subsystem addresses</h3><table>" + rows + "</table>"
                    "<p><a href='/report.json'>Run a fresh simulation report</a></p>"
                    "<h3>Simulation report</h3><pre>" + html.escape(json_text(report)) + "</pre>"
                    "<footer>" + html.escape(CREDIT) + "</footer></body></html>"
                )
                body = page.encode("utf-8")
                content_type = "text/html; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *values):
            return None

    return serve(Handler, port, "/", open_browser)


def serve(handler, port, route, open_browser):
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    try:
        url = "http://127.0.0.1:" + str(server.server_address[1]) + route
        print("Open " + url, flush=True)
        print("Press Ctrl+C to stop and return to the launcher.", flush=True)
        if open_browser:
            try:
                webbrowser.open(url)
            except (OSError, webbrowser.Error):
                pass
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def pwa_demo(path, args, port, open_browser, original=None):
    if args:
        print("The PWA does not take additional arguments.")
        return 2
    directory = path.parent.resolve()

    class Handler(SimpleHTTPRequestHandler):
        extensions_map = dict(SimpleHTTPRequestHandler.extensions_map)
        extensions_map[".webmanifest"] = "application/manifest+json"
        extensions_map[".js"] = "text/javascript"

        def route_file(self):
            route = unquote(urlsplit(self.path).path)
            if route == "/":
                return "chooser"
            if route == "/original/phone_simulator.html" and original is not None:
                return original
            if route.startswith("/pwa/"):
                candidate = inside(directory, directory / route[len("/pwa/"):])
                if candidate is not None and candidate.is_file():
                    relative = candidate.relative_to(directory)
                    if relative.parts[0] == "icons" and candidate.suffix.lower() == ".png":
                        return candidate
                    if relative.as_posix() in (path.name, "manifest.webmanifest", "sw.js"):
                        return candidate
            return None

        def do_GET(self):
            self.deliver(True)

        def do_HEAD(self):
            self.deliver(False)

        def deliver(self, include_body):
            target = self.route_file()
            if target is None:
                self.send_error(404)
                return
            try:
                if target == "chooser":
                    links = []
                    if original is not None:
                        links.append(("<li><a href='/original/phone_simulator.html'>Original Phone Simulator</a></li>"))
                    links.append("<li><a href='/pwa/" + html.escape(path.name) + "'>" + SYSTEM_NAME + " PWA</a></li>")
                    links_html = "".join(links)
                    body = (
                        "<!doctype html><html lang='en'><meta charset='utf-8'>"
                        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
                        "<title>" + SYSTEM_NAME + "</title><body><h1>" + SYSTEM_NAME +
                        "</h1><h2>Phone Simulator</h2><ul>" + links_html + "</ul><p>" +
                        html.escape(CREDIT) + "</p></body></html>"
                    ).encode("utf-8")
                    content_type = "text/html; charset=utf-8"
                else:
                    body = target.read_bytes()
                    content_type = self.guess_type(str(target))
            except OSError:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if include_body:
                self.wfile.write(body)

        def log_message(self, format, *values):
            return None

    route = "/" if original is not None else "/pwa/" + path.name
    return serve(Handler, port, route, open_browser)


def lookup(identifier):
    value = str(identifier).strip().lower()
    for number, entry in enumerate(ENTRIES, 1):
        if value in (str(number), entry[0]):
            return entry
    if value in ("phone-original", "phone-pwa", "sol-driver", "galactus-driver"):
        return (value, PARTS[value]["title"], (value,))
    aliases = {
        "d_os_ai_hil": "d-os-ai-hil",
        "plane_base_omega_os_ops": "plane-os",
        "os": "d-os-ai-hil",
        "pwa": "phone-pwa",
    }
    if value in aliases:
        return lookup(aliases[value])
    return None


class Launcher:
    def __init__(self, root, port=0, open_browser=True, dry_run=False):
        self.root = Path(root).resolve()
        self.port = port
        self.open_browser = open_browser
        self.dry_run = dry_run

    def inspect(self, key, resolver, deep=False):
        spec = PARTS[key]
        path = resolver.resolve(key)
        if path is None:
            return {"key": key, "status": PENDING, "path": None, "detail": "Expected " + spec["known"][0]}
        detail = ""
        status = READY
        if deep and path.suffix == ".py":
            try:
                compile(path.read_bytes(), str(path), "exec", dont_inherit=True)
                for name in spec["requires"]:
                    dependency = path.parent / name
                    if dependency.suffix == ".py":
                        compile(dependency.read_bytes(), str(dependency), "exec", dont_inherit=True)
            except (OSError, SyntaxError, ValueError) as error:
                status = INVALID
                detail = str(error)
        if deep and key == "phone-pwa":
            try:
                manifest = json.loads((path.parent / "manifest.webmanifest").read_text(encoding="utf-8"))
                if not isinstance(manifest, dict):
                    raise ValueError("PWA manifest must be an object")
            except (OSError, ValueError) as error:
                status = INVALID
                detail = str(error)
        return {"key": key, "status": status, "path": resolver.relative(path), "detail": detail}

    def listing(self, deep=False):
        resolver = Resolver(self.root)
        print(SYSTEM_NAME + " - Unified Launcher")
        print("Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.")
        print("Repository: " + str(self.root))
        print()
        counts = {READY: 0, PENDING: 0, INVALID: 0}
        for number, (identifier, title, keys) in enumerate(ENTRIES, 1):
            items = [self.inspect(key, resolver, deep) for key in keys]
            status = group_status([item["status"] for item in items])
            print(f"{number:2}. {status} {identifier} - {title}")
            for item in items:
                counts[item["status"]] += 1
                shown = item["path"] if item["path"] is not None else item["detail"]
                sublabel = item["status"] + " " if len(keys) > 1 or deep else ""
                print(f"      {sublabel}{item['key']}: {shown}")
                if item["path"] is not None and item["detail"]:
                    print("      " + item["detail"])
        print()
        print(
            f"{counts[READY]} ready, {counts[PENDING]} pending PR merge, "
            f"{counts[INVALID]} invalid ({len(ENTRIES)} menu entries)."
        )
        return counts

    def command(self, key, path, args):
        kind = PARTS[key]["kind"]
        python = [sys.executable, "-B"]
        if kind == "script":
            return python + [str(path), *args]
        if kind == "gateway":
            return python + [str(path), "--bind-host", "127.0.0.1", *args]
        if kind == "bridge":
            return python + [str(path), *args]
        if kind == "ecp5":
            forwarded = list(args) if args else ["--mode", "dry-run"]
            return python + [str(path), *forwarded]
        if kind == "bash":
            bash = find_bash()
            if not bash:
                raise FileNotFoundError("Bash was not found. Install Bash (Git Bash on Windows) and Icarus Verilog.")
            script = path.as_posix() if os.name == "nt" else str(path)
            return [bash, script, *(args or ["--all"])]
        command = python + [
            str(Path(__file__).resolve()),
            "--root", str(self.root),
            "--port", str(self.port),
            "--worker", key,
        ]
        if not self.open_browser:
            command.append("--no-browser")
        if args:
            command.extend(["--", *args])
        return command

    def run_part(self, key, path, args, combined_phone=False):
        kind = PARTS[key]["kind"]
        if kind == "html":
            if args:
                print("Browser pages do not take additional arguments.")
                return 2
            url = path.as_uri()
            print(("Would open " if self.dry_run else "Open ") + url, flush=True)
            if self.dry_run or not self.open_browser:
                return 0
            try:
                opened = webbrowser.open(url)
            except (OSError, webbrowser.Error):
                opened = False
            if not opened:
                print("No browser opened automatically. Open the local file shown above.")
            return 0
        environment = os.environ.copy()
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        previous = environment.get("PYTHONPATH")
        extra = [str(path.parent)]
        if kind == "bridge":
            resolver = Resolver(self.root)
            for dependency in ("sol-driver", "gateway", "codec", "galactus-driver"):
                found = resolver.resolve(dependency)
                if found is not None and str(found.parent) not in extra:
                    extra.append(str(found.parent))
        if previous:
            extra.append(previous)
        environment["PYTHONPATH"] = os.pathsep.join(extra)
        command = self.command(key, path, args)
        if combined_phone:
            command.insert(command.index("--worker"), "--combined-phone")
        if self.dry_run:
            print("Would run: " + subprocess.list2cmdline(command))
            print("Working directory: " + str(path.parent))
            return 0
        try:
            result = subprocess.run(command, cwd=str(path.parent), env=environment)
            return normalize(result.returncode)
        except KeyboardInterrupt:
            return 130

    def launch(self, identifier, args=()):
        entry = lookup(identifier)
        if entry is None:
            print("Unknown launcher entry: " + str(identifier) + ". Use --list to see available entries.")
            return 2
        args = list(args)
        selected, title, keys = entry
        resolver = Resolver(self.root)
        available = {}
        for key in keys:
            path = resolver.resolve(key)
            if path is None:
                print(PENDING + " " + PARTS[key]["title"] + ". Expected " + PARTS[key]["known"][0])
            else:
                available[key] = path
        if not available:
            return 3
        print("Launching " + title, flush=True)
        try:
            if selected == "phone" and "phone-pwa" in available:
                original = available.get("phone-original")
                return self.run_part("phone-pwa", available["phone-pwa"], args, combined_phone=original is not None)
            result = 0
            for key, path in available.items():
                code = self.run_part(key, path, args)
                if code != 0 and result == 0:
                    result = code
            return result
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print("Could not launch " + title + ": " + str(error))
            return 1

    def interactive(self):
        while True:
            self.listing()
            print()
            try:
                choice = input("Select 1-12 or an ID, r to refresh, q to quit: ").strip()
                if choice.lower() in ("q", "quit", "exit", "0"):
                    return 0
                if choice.lower() in ("", "r", "refresh"):
                    continue
                if choice.lower() in ("3", "phone"):
                    print("  1. Original Phone Simulator")
                    print("  2. Sol Lattice AI Omega Prime PWA")
                    print("  3. Both (local web page)")
                    sub = input("Select phone simulator, or b to go back: ").strip().lower()
                    if sub in ("1", "2", "3"):
                        choice = {"1": "phone-original", "2": "phone-pwa", "3": "phone"}[sub]
                    else:
                        continue
                if choice.lower() in ("8", "drivers"):
                    print("  1. Sol Lattice Host Driver")
                    print("  2. Galactus-255 Host Driver")
                    print("  3. Both drivers")
                    sub = input("Select host driver, or b to go back: ").strip().lower()
                    if sub in ("1", "2", "3"):
                        choice = {"1": "sol-driver", "2": "galactus-driver", "3": "drivers"}[sub]
                    else:
                        continue
                code = self.launch(choice)
                if code not in (0, 3):
                    print("The selected component exited with code " + str(code) + ".")
                print()
            except (EOFError, KeyboardInterrupt):
                print()
                return 0


def normalize(code):
    return 128 - code if code < 0 else code


def port_number(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("Port must be an integer from 0 to 65535")
    if not 0 <= number <= 65535:
        raise argparse.ArgumentTypeError("Port must be an integer from 0 to 65535")
    return number


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    forwarded = []
    if "--" in arguments:
        separator = arguments.index("--")
        forwarded = arguments[separator + 1:]
        arguments = arguments[:separator]
    parser = argparse.ArgumentParser(
        description=SYSTEM_NAME + " unified launcher. Forward component arguments after --.",
        allow_abbrev=False,
    )
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--list", action="store_true", help="List all menu entries and their availability")
    actions.add_argument("--check", action="store_true", help="Check availability and validate component files")
    actions.add_argument("--launch", metavar="ID", help="Launch a menu number or component ID")
    parser.add_argument("--root", help="Use a specific repository root")
    parser.add_argument("--strict", action="store_true", help="With --check, fail if any component is pending")
    parser.add_argument("--dry-run", action="store_true", help="With --launch, show the command without running it")
    parser.add_argument("--no-browser", action="store_true", help="Print local URLs without opening a browser")
    parser.add_argument("--port", type=port_number, default=0, help="Local web port; default selects a free port")
    parser.add_argument("--worker", choices=tuple(PARTS), help=argparse.SUPPRESS)
    parser.add_argument("--combined-phone", action="store_true", help=argparse.SUPPRESS)
    options = parser.parse_args(arguments)
    if forwarded and not (options.launch or options.worker):
        parser.error("Additional arguments require --launch")
    if options.strict and not options.check:
        parser.error("--strict requires --check")
    if options.dry_run and not options.launch:
        parser.error("--dry-run requires --launch")
    if options.worker and (options.list or options.check or options.launch):
        parser.error("Conflicting actions")
    root = find_root(options.root)
    if options.root is not None and not root.is_dir():
        print("Repository directory not found: " + str(root))
        return 2
    sys.dont_write_bytecode = True
    if options.worker:
        resolver = Resolver(root)
        key = options.worker
        path = resolver.resolve(key)
        if path is None:
            print(PENDING + " " + PARTS[key]["title"])
            return 3
        try:
            if key == "codec":
                return codec_demo(path, forwarded)
            if key in ("sol-driver", "galactus-driver"):
                return driver_demo(path, key, forwarded)
            if key == "d-os-ai-hil":
                return hil_demo(path, forwarded, options.port, not options.no_browser)
            if key == "phone-pwa":
                original = resolver.resolve("phone-original") if options.combined_phone else None
                return pwa_demo(path, forwarded, options.port, not options.no_browser, original)
            print("Unsupported worker: " + key)
            return 2
        except KeyboardInterrupt:
            return 130
        except Exception as error:
            print("Could not run " + PARTS[key]["title"] + ": " + str(error))
            return 1
    launcher = Launcher(root, options.port, not options.no_browser, options.dry_run)
    if options.list:
        launcher.listing()
        return 0
    if options.check:
        counts = launcher.listing(deep=True)
        if counts[INVALID] or (options.strict and counts[PENDING]):
            return 1
        return 0
    if options.launch is not None:
        return launcher.launch(options.launch, forwarded)
    return launcher.interactive()


if __name__ == "__main__":
    raise SystemExit(main())
