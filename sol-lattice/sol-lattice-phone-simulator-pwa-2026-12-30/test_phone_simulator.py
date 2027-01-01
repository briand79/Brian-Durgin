import ast
import hashlib
import importlib.util
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
SYSTEM_NAME = "Sol Lattice AI Omega Prime"
FORBIDDEN = ("mora" + "dib", "quantum" + " 9", "q" + "9", "six" + "-ring", "six" + " ring")
EXISTING_REL = Path("sol-lattice/sol_ai_lattice-2026-12-20")
DEPLOY_REL = Path(".github/workflows/deploy-phone-simulator.yml")
BANDS = (
    ("command", 1, 15, "192.168.8"),
    ("monitoring", 16, 95, "192.168.16"),
    ("intervention", 96, 165, "192.168.96"),
    ("restoration", 166, 215, "10.168.0"),
    ("protection", 216, 245, "10.216.0"),
    ("science", 246, 255, "10.246.0"),
)
KEY_HEX = "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f"
AEAD_NONCE_HEX = "070000004041424344454647"
NODE = shutil.which("node")
SIMULATOR_LINKS = (
    ("a", "href", "https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html"),
    ("a", "href", "https://briand79.github.io/Brian-Durgin/laptop-scenario.html"),
)


def find_up(rel):
    env = os.environ.get("SOL_LATTICE_REPO")
    roots = []
    if env:
        roots.append(Path(env))
    roots.extend([HERE] + list(HERE.parents))
    roots.append(Path("/tmp/briand_audit_repo"))
    roots.append(HERE / "ref")
    roots.append(HERE.parent / "ref")
    for root in roots:
        cand = root / rel
        if cand.exists():
            return cand
        flat = root / Path(rel).name
        if root.name == "ref" and flat.exists():
            return flat
    return None


def locate(name):
    for cand in (HERE / name, HERE.parent / name, HERE.parent / "build" / name, HERE / "deliverables" / name):
        if cand.exists():
            return cand
    raise FileNotFoundError(name)


NEW_HTML = locate("phone_simulator_omega_prime.html")
PWA_DIR = NEW_HTML.parent
EXISTING_DIR = find_up(EXISTING_REL)
DEPLOY = find_up(DEPLOY_REL)
GATEWAY_PY = find_up(Path("sol-lattice/galactus255-eth-udp-gateway-2026-12-30/sol_lattice_udp_gateway.py"))
CODEC_PY = find_up(Path("sol-lattice/galactus255-sol-alignment-2026-12-30/sol_lattice_wire_codec.py"))


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.refs = []
        self.scripts = []
        self.metas = []
        self.links = []
        self.tags = []
        self._in_script = False
        self._buf = []
        self._script_attrs = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "meta":
            self.metas.append(a)
        if tag == "link":
            self.links.append(a)
        for key in ("src", "href"):
            if key in a and a[key] is not None:
                self.refs.append((tag, key, a[key]))
        if tag == "script":
            self._in_script = True
            self._buf = []
            self._script_attrs = a

    def handle_endtag(self, tag):
        if tag == "script" and self._in_script:
            self.scripts.append((self._script_attrs, "".join(self._buf)))
            self._in_script = False

    def handle_data(self, data):
        if self._in_script:
            self._buf.append(data)


def parse_page(path):
    text = Path(path).read_text(encoding="utf-8")
    p = PageParser()
    p.feed(text)
    p.close()
    return text, p


@pytest.mark.parametrize("path", (
    NEW_HTML,
    EXISTING_DIR / "phone_simulator.html",
    EXISTING_DIR / "laptop_scenario.html",
))
def test_simulator_shortcuts_are_visible_before_tools(path):
    text, _ = parse_page(path)
    nav = re.search(r'<nav\b[^>]*aria-label="Simulator shortcuts"[^>]*>(.*?)</nav>', text, re.S)
    assert nav is not None
    assert text.index("<main>") < nav.start() < nav.end() < text.index("<section")
    assert "hidden" not in nav.group(0)
    parser = PageParser()
    parser.feed(nav.group(0))
    assert parser.refs == list(SIMULATOR_LINKS)
    assert ">Phone simulator</a>" in nav.group(0)
    assert ">Laptop simulator</a>" in nav.group(0)


def run_node(args, stdin=None):
    if NODE is None:
        pytest.fail("node is required to execute the phone simulator JavaScript")
    return subprocess.run([NODE] + args, input=stdin, capture_output=True, text=True, timeout=120)


@pytest.mark.parametrize("button_id", ("report-print", "audit-print", "sec-full-report"))
def test_reports_print_only_after_explicit_click(button_id):
    _, page = parse_page(NEW_HTML)
    ui = next(body for _, body in page.scripts if "const guard =" in body)
    prefix = ui.split("  const tbody =", 1)[0]
    handler = re.search(
        r'  (?:guard|bindAction)\("' + re.escape(button_id) + r'", \(\) => \{.*?\n  \}\);',
        ui, re.S,
    )
    assert handler is not None
    fixture = """
const elements = {};
let printCalls = 0;
globalThis.window = {print() { printCalls++; }};
globalThis.document = {
  getElementById(id) {
    if (!elements[id]) elements[id] = {
      value: "test", checked: false, textContent: "", listeners: {},
      addEventListener(event, callback) { this.listeners[event] = callback; }
    };
    return elements[id];
  }
};
globalThis.SolLatticePhoneSim = {
  profileFacility() { return {name: "Test facility"}; },
  profileDept() { return {name: "Test department"}; },
  shiftReport() { return "Shift report"; },
  reportExtras() { return "Sector report"; },
  auditWalkthrough() { return {}; },
  auditSheet() { return "Audit report"; }
};
"""
    context = """
  const facLedger = {entries: []};
  function curFac() { return GET_ELEMENT("fac-facility").value; }
  function curDept() { return GET_ELEMENT("fac-department").value; }
"""
    checks = """
  const initial = {printCalls, report: GET_ELEMENT("report-output").textContent};
  const button = GET_ELEMENT(BUTTON_ID);
  if (button.listeners.click) button.listeners.click();
  console.log(JSON.stringify({
    initial, printCalls, report: GET_ELEMENT("report-output").textContent,
    error: GET_ELEMENT("fac-status").textContent
  }));
})();
""".replace("BUTTON_ID", json.dumps(button_id))
    script = (fixture + prefix + context + handler.group(0) + checks).replace("GET_ELEMENT", chr(36))
    result = run_node(["-"], script)
    assert result.returncode == 0, result.stderr
    output = json.loads(result.stdout)
    assert output["initial"] == {"printCalls": 0, "report": ""}
    assert output["printCalls"] == 1
    assert output["report"]
    assert output["error"] == ""


def core_script():
    _, p = parse_page(NEW_HTML)
    for attrs, body in p.scripts:
        if "SolLatticePhoneSim" in body and "createLawsGate" in body:
            return body
    raise AssertionError("core script not found")


JS_DRIVER = r"""
const fs = require("fs");
const vm = require("vm");
const src = fs.readFileSync(process.argv[2], "utf8");
const sandbox = {console, TextEncoder, TextDecoder};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(src, sandbox);
const S = sandbox.SolLatticePhoneSim;
const req = JSON.parse(fs.readFileSync(0, "utf8"));
const hex = b => S.bytesToHex(b);
function call(c) {
  const a = c.args || [];
  switch (c.fn) {
    case "nodeToIp": return S.nodeToIp(a[0]);
    case "ipToNode": return S.ipToNode(a[0]);
    case "bandOf": return S.bandOf(a[0]);
    case "nodeMap": return S.nodeMap(a[0]);
    case "build": {
      const o = Object.assign({}, a[0]);
      if (o.payload_hex !== undefined) { o.payload = S.hexToBytes(o.payload_hex); delete o.payload_hex; }
      if (o.key_hex !== undefined) { o.key = S.hexToBytes(o.key_hex); delete o.key_hex; }
      if (o.aead_nonce_hex !== undefined) { o.aead_nonce = S.hexToBytes(o.aead_nonce_hex); delete o.aead_nonce_hex; }
      return hex(S.buildEnvelope(o));
    }
    case "body": {
      const o = Object.assign({}, a[0]);
      if (o.payload_hex !== undefined) { o.payload = S.hexToBytes(o.payload_hex); delete o.payload_hex; }
      return hex(S.buildBody(o));
    }
    case "inspect": {
      const d = S.hexToBytes(a[0]);
      const r = S.inspectEnvelope(d, a[1] === undefined || a[1] === null ? undefined : S.hexToBytes(a[1]));
      const out = Object.assign({}, r);
      if (out.payload !== undefined) out.payload = hex(out.payload);
      return out;
    }
    case "laws": {
      const g = S.createLawsGate();
      return a[0].map(t => t === "reset" ? (g.reset(), "reset") : g.evaluate(t));
    }
    case "quorum": return S.quorumCheck(a[0]);
    case "operator": return S.operatorSession(a[0]);
    case "uart": return S.uartFrame(a[0]);
    case "simulate": return S.simulate(a[0], a[1]);
    case "fourStage": return S.fourStage(a[0], a[1]);
    case "exports": return Object.keys(S).sort();
    default: throw new Error("unknown fn " + c.fn);
  }
}
const results = req.calls.map(c => {
  try {
    return {ok: true, value: call(c)};
  } catch (e) {
    return {ok: false, error: String(e && e.message ? e.message : e)};
  }
});
process.stdout.write(JSON.stringify(results));
"""


@pytest.fixture(scope="session")
def js(tmp_path_factory):
    d = tmp_path_factory.mktemp("phone_js")
    core = d / "core.js"
    core.write_text(core_script(), encoding="utf-8")
    driver = d / "driver.js"
    driver.write_text(JS_DRIVER, encoding="utf-8")

    def run(calls):
        proc = run_node([str(driver), str(core)], json.dumps({"calls": calls}))
        assert proc.returncode == 0, proc.stderr
        return json.loads(proc.stdout)

    return run


def one(js, fn, *args):
    return js([{"fn": fn, "args": list(args)}])[0]


def value(js, fn, *args):
    r = one(js, fn, *args)
    assert r["ok"], r
    return r["value"]


def expected_ip(node):
    for name, lo, hi, prefix in BANDS:
        if lo <= node <= hi:
            return prefix + "." + str(node), name
    return None, None


def test_node_is_available():
    assert NODE is not None
    proc = run_node(["--version"])
    assert proc.returncode == 0
    assert proc.stdout.strip().startswith("v")


def test_existing_phone_simulator_present_on_main():
    assert EXISTING_DIR is not None, "existing phone simulator directory not found"
    assert (EXISTING_DIR / "phone_simulator.html").is_file()
    assert (EXISTING_DIR / "laptop_scenario.html").is_file()


@pytest.mark.parametrize("name,required_ids", [
    ("phone_simulator.html", ["individual-sectors", "individual-results", "fields", "votes", "run", "neutral", "results", "stages", "recover", "example"]),
    ("laptop_scenario.html", ["scenario", "copy", "share", "status"]),
])
def test_existing_pages_integrity(name, required_ids):
    path = EXISTING_DIR / name
    text, p = parse_page(path)
    assert text.lstrip().lower().startswith("<!doctype html>")
    assert "html" in p.tags and "body" in p.tags and "script" in p.tags
    assert len(p.ids) == len(set(p.ids)), "duplicate ids"
    for rid in required_ids:
        assert rid in p.ids, rid
    assert "Content-Security-Policy" in text
    inline = [body for attrs, body in p.scripts if "src" not in attrs]
    assert inline, "no inline script"
    for i, body in enumerate(inline):
        proc = run_node(["--check", "-"], body)
        assert proc.returncode == 0, name + " script " + str(i) + ": " + proc.stderr


@pytest.mark.parametrize("name", ["phone_simulator.html", "laptop_scenario.html"])
def test_existing_pages_have_no_broken_references(name):
    path = EXISTING_DIR / name
    _, p = parse_page(path)
    for tag, key, ref in p.refs:
        if (tag, key, ref) in SIMULATOR_LINKS:
            continue
        if ref.startswith(chr(35)):
            assert ref[1:] in p.ids, ref
            continue
        if re.match(r"^[a-z]+:", ref) or ref.startswith("//"):
            pytest.fail("external reference in " + name + ": " + ref)
        target = (path.parent / ref.split(chr(35))[0].split("?")[0]).resolve()
        assert target.exists(), "broken local reference " + ref
    for attrs, _ in p.scripts:
        assert "src" not in attrs


def test_existing_sector_model_matches_new_page(js):
    text, p = parse_page(EXISTING_DIR / "phone_simulator.html")
    body = [b for a, b in p.scripts if "function simulate" in b][0]
    start = body.index("const sectors = [")
    end = body.index("function makeReport")
    model = body[start:end]
    inputs = []
    base = {s: 1 for s in ["electric", "water", "sewer", "trash", "gas", "hospitals", "police", "fire", "military", "transport_comms", "housing", "plants", "organics", "rocks", "atmosphere"]}
    inputs.append(dict(base))
    inputs.append(dict(base, military=2))
    inputs.append(dict(base, electric=3, plants=0.2))
    inputs.append(dict(base, hospitals=1.4, gas=5))
    driver = "const sectors_model = (function(){" + model + "; return {simulate, fourStage};})();\n" + \
        "const inputs = " + json.dumps(inputs) + ";\n" + \
        "const out = [];\n" + \
        "for (const i of inputs) { out.push(sectors_model.simulate(i, true)); out.push(sectors_model.simulate(i, false)); out.push(sectors_model.fourStage(i, 7)); out.push(sectors_model.fourStage(i, 5)); }\n" + \
        "process.stdout.write(JSON.stringify(out));\n"
    proc = run_node(["-"], driver)
    assert proc.returncode == 0, proc.stderr
    old = json.loads(proc.stdout)
    calls = []
    for i in inputs:
        calls += [{"fn": "simulate", "args": [i, True]}, {"fn": "simulate", "args": [i, False]}, {"fn": "fourStage", "args": [i, 7]}, {"fn": "fourStage", "args": [i, 5]}]
    new = js(calls)
    assert all(r["ok"] for r in new)
    assert [r["value"] for r in new] == old
    assert len(old) == 16


def test_new_page_branding_and_credit():
    text, p = parse_page(NEW_HTML)
    assert text.lstrip().lower().startswith("<!doctype html>")
    assert SYSTEM_NAME in text
    assert CREDIT in text
    low = text.lower()
    for attrs, body in p.scripts:
        if "SOL_ENGINE_WASM_B64" in body:
            low = low.replace(body.lower(), "")
    for word in FORBIDDEN:
        assert word not in low, word
    assert ("Sol Lattice " + "A" + "1") not in text


def test_new_page_required_elements_and_scripts():
    text, p = parse_page(NEW_HTML)
    required = ["install-app", "install-status", "ios-hint", "offline-status", "map-node", "map-ip", "map-result", "band-table",
                "env-src", "env-dst", "env-aead", "env-allstop", "env-build", "env-output", "law-task", "law-bits", "law-run", "law-result",
                "quorum-seats", "quorum-run", "quorum-result", "tok-present", "tok-pull", "tok-run", "tok-result",
                "uart-kind", "uart-gap", "uart-run", "uart-result", "sector-fields", "sector-run", "sector-results"]
    assert len(p.ids) == len(set(p.ids)), "duplicate ids"
    for rid in required:
        assert rid in p.ids, rid
    assert "<noscript>" in text
    for attrs, body in p.scripts:
        assert "src" not in attrs
        proc = run_node(["--check", "-"], body)
        assert proc.returncode == 0, proc.stderr


def test_new_page_offline_no_external_or_broken_references():
    text, p = parse_page(NEW_HTML)
    csp = [m.get("content", "") for m in p.metas if m.get("http-equiv") == "Content-Security-Policy"]
    assert csp and "default-src 'none'" in csp[0]
    for tag, key, ref in p.refs:
        if (tag, key, ref) in SIMULATOR_LINKS:
            continue
        if ref.startswith(chr(35)):
            assert ref[1:] in p.ids
            continue
        assert not re.match(r"^(https?:)?//", ref), "external reference " + ref
        assert not re.match(r"^[a-z]+:", ref), "unexpected scheme " + ref
        target = PWA_DIR / ref.split(chr(35))[0].split("?")[0]
        assert target.exists(), "broken local reference " + ref
    assert "fetch(" not in "".join(b for a, b in p.scripts)
    assert "XMLHttpRequest" not in text


def test_pwa_meta_and_manifest_links():
    text, p = parse_page(NEW_HTML)
    names = {m.get("name"): m.get("content") for m in p.metas if "name" in m}
    assert names.get("apple-mobile-web-app-capable") == "yes"
    assert names.get("mobile-web-app-capable") == "yes"
    assert names.get("apple-mobile-web-app-status-bar-style") in ("default", "black", "black-translucent")
    assert names.get("theme-color")
    assert "viewport" in names
    rels = {}
    for l in p.links:
        rels.setdefault(l.get("rel"), []).append(l.get("href"))
    assert "./manifest.webmanifest" in rels.get("manifest", [])
    assert "./icons/apple-touch-icon.png" in rels.get("apple-touch-icon", [])
    scripts = "".join(b for a, b in p.scripts)
    assert "beforeinstallprompt" in scripts
    assert "navigator.serviceWorker.register(\"./sw.js\")" in scripts
    assert "Add to Home Screen" in text
    assert 'id="install-app"' in text


def test_manifest_json():
    m = json.loads((PWA_DIR / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert m["name"] == SYSTEM_NAME
    assert m["short_name"] == "Sol Lattice"
    assert m["display"] == "standalone"
    assert m["start_url"] == "./phone_simulator_omega_prime.html"
    assert re.fullmatch(chr(35) + "[0-9a-fA-F]{6}", m["theme_color"])
    assert re.fullmatch(chr(35) + "[0-9a-fA-F]{6}", m["background_color"])
    sizes = {}
    for icon in m["icons"]:
        sizes[icon["sizes"]] = icon
        assert icon["type"] == "image/png"
        assert "maskable" in icon["purpose"] and "any" in icon["purpose"]
        assert (PWA_DIR / icon["src"]).is_file()
    assert "192x192" in sizes and "512x512" in sizes
    assert CREDIT in m["description"]


def png_size(path):
    data = Path(path).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", data[16:24])
    return w, h


@pytest.mark.parametrize("name,size", [("icons/icon-192.png", 192), ("icons/icon-512.png", 512), ("icons/apple-touch-icon.png", 180)])
def test_icons_exist_and_dimensions(name, size):
    path = PWA_DIR / name
    assert path.is_file()
    assert png_size(path) == (size, size)
    from PIL import Image
    im = Image.open(path)
    im.load()
    assert im.size == (size, size)
    assert len(im.convert("RGB").getcolors(maxcolors=1 << 20)) > 8


def test_service_worker_syntax_and_cache_list():
    sw = PWA_DIR / "sw.js"
    assert sw.is_file()
    proc = run_node(["--check", str(sw)])
    assert proc.returncode == 0, proc.stderr
    text = sw.read_text(encoding="utf-8")
    block = re.search(r"PRECACHE\s*=\s*\[(.*?)\]", text, re.S)
    assert block
    entries = re.findall(r'"([^"]+)"', block.group(1))
    for needed in ("./phone_simulator_omega_prime.html", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png"):
        assert needed in entries, needed
    for e in entries:
        if e == "./":
            continue
        assert (PWA_DIR / e).exists(), e
    for ev in ("install", "activate", "fetch"):
        assert 'addEventListener("' + ev + '"' in text
    assert "http://" not in text and "https://" not in text


def test_deploy_workflow_files_for_github_pages():
    assert DEPLOY is not None, "deploy-phone-simulator.yml not found"
    text = DEPLOY.read_text(encoding="utf-8")
    copied = re.findall(r"cp\s+(\S+)\s+", text)
    assert "sol-lattice/sol_ai_lattice-2026-12-20/phone_simulator.html" in copied
    assert "sol-lattice/sol_ai_lattice-2026-12-20/laptop_scenario.html" in copied
    assert "actions/upload-pages-artifact" in text
    assert "actions/deploy-pages" in text
    pwa_needed = ["phone_simulator_omega_prime.html", "manifest.webmanifest", "sw.js", "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png"]
    for f in pwa_needed:
        assert (PWA_DIR / f).exists(), f
    prefix = "sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/"
    for f in pwa_needed:
        assert prefix + f in copied, f
    assert "index.html" in text
    assert "laptop-scenario.html" in text
    assert "sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/**" in text


def test_exports_present(js):
    names = value(js, "exports")
    for n in ("nodeToIp", "ipToNode", "buildEnvelope", "inspectEnvelope", "createLawsGate", "quorumCheck", "operatorSession", "uartFrame", "simulate", "fourStage"):
        assert n in names


def test_all_255_node_to_ip_mappings(js):
    calls = [{"fn": "nodeMap", "args": [n]} for n in range(1, 256)]
    res = js(calls)
    assert len(res) == 255
    for n, r in zip(range(1, 256), res):
        ip, band = expected_ip(n)
        assert r["ok"], r
        assert r["value"] == {"node": n, "ip": ip, "band": band, "port": 50255, "science": n == 255}
    back = js([{"fn": "ipToNode", "args": [expected_ip(n)[0]]} for n in range(1, 256)])
    assert [r["value"] for r in back] == list(range(1, 256))


def test_node_255_science(js):
    m = value(js, "nodeMap", 255)
    assert m["ip"] == "10.246.0.255" and m["band"] == "science" and m["science"] is True
    assert value(js, "ipToNode", "10.246.0.255") == 255
    assert value(js, "bandOf", 246) == "science"


def test_sol_0_and_invalid_refused(js):
    bad_nodes = [0, 256, -1, 300]
    res = js([{"fn": "nodeToIp", "args": [n]} for n in bad_nodes] + [{"fn": "nodeToIp", "args": [1.5]}, {"fn": "nodeToIp", "args": ["5"]}])
    assert all(not r["ok"] for r in res)
    assert "Sol 0" in res[0]["error"]
    bad_ips = ["0.0.0.0", "192.168.8.0", "10.246.0.0", "192.168.0.1", "192.168.0.165", "192.168.8.16", "192.168.16.15", "192.168.96.166", "10.168.0.216", "10.216.0.246", "10.246.0.245", "10.0.0.1", "1.2.3", "256.1.1.1", "a.b.c.d", "192.168.08.1"]
    res = js([{"fn": "ipToNode", "args": [ip]} for ip in bad_ips])
    assert all(not r["ok"] for r in res), [r for r in res if r["ok"]]


def test_mappings_match_udp_gateway(js):
    assert GATEWAY_PY is not None
    gw = load_module(GATEWAY_PY, "gw_ref")
    calls = [{"fn": "nodeToIp", "args": [n]} for n in range(0, 257)]
    res = js(calls)
    checked = 0
    for n, r in zip(range(0, 257), res):
        try:
            ref = gw.node_to_ip(n)
        except gw.GatewayError:
            assert not r["ok"], n
            continue
        assert r["ok"] and r["value"] == ref, n
        checked += 1
    assert checked == 255
    ips = [expected_ip(n)[0] for n in range(1, 256)] + ["192.168.0.5", "0.0.0.0", "10.246.0.0", "192.168.8.200", "bad"]
    back = js([{"fn": "ipToNode", "args": [ip]} for ip in ips])
    for ip, r in zip(ips, back):
        try:
            ref = gw.ip_to_node(ip)
        except gw.GatewayError:
            assert not r["ok"], ip
            continue
        assert r["ok"] and r["value"] == ref, ip
    assert gw.UDP_PORT == 50255


def envelope_cases():
    cases = []
    for n in range(1, 256):
        dst = (n % 255) + 1
        base = {"src": n, "dst": dst, "seq": n * 3, "nonce": n * 11, "ttl": 30, "issued": n, "effects": 0x80, "payload_hex": (b"node" + bytes([n])).hex()}
        for aead in (False, True):
            for hb in (False, True):
                for stop in (False, True):
                    o = dict(base, aead=aead, heartbeat=hb, all_stop=stop)
                    if aead:
                        o["key_hex"] = KEY_HEX
                        o["aead_nonce_hex"] = AEAD_NONCE_HEX
                    cases.append(o)
    return cases


def test_envelopes_match_wire_codec(js):
    assert CODEC_PY is not None
    codec = load_module(CODEC_PY, "codec_ref")
    cases = envelope_cases()
    res = js([{"fn": "build", "args": [c]} for c in cases])
    key = bytes.fromhex(KEY_HEX)
    an = bytes.fromhex(AEAD_NONCE_HEX)
    mism = 0
    for c, r in zip(cases, res):
        payload = bytes.fromhex(c["payload_hex"])
        if c["aead"]:
            ref = codec.encode_aead(key, an, c["src"], c["dst"], c["seq"], c["nonce"], c["ttl"], c["issued"], c["effects"], payload, c["heartbeat"], c["all_stop"])
        else:
            ref = codec.encode_plaintext(c["src"], c["dst"], c["seq"], c["nonce"], c["ttl"], c["issued"], c["effects"], payload, c["heartbeat"], c["all_stop"])
        assert r["ok"], r
        if r["value"] != ref.hex():
            mism += 1
    assert mism == 0
    assert len(cases) == 255 * 8


def test_seventeen_byte_body_and_inspection(js):
    body = value(js, "body", {"src": 1, "dst": 255, "payload_hex": ""})
    assert len(bytes.fromhex(body)) == 17
    plain = value(js, "build", {"src": 1, "dst": 255, "aead": False})
    pb = bytes.fromhex(plain)
    assert len(pb) == 29 and pb[:4] == b"G255" and pb[5] == 0
    info = value(js, "inspect", plain)
    assert info["src"] == 1 and info["dst"] == 255 and info["aead"] is False and info["ttl"] == 30 and info["effects"] == 0x80
    aead = value(js, "build", {"src": 12, "dst": 255, "aead": True, "key_hex": KEY_HEX, "aead_nonce_hex": AEAD_NONCE_HEX})
    ab = bytes.fromhex(aead)
    assert len(ab) == 12 + 12 + 17 + 16 and ab[5] & 0x01
    opened = value(js, "inspect", aead, KEY_HEX)
    assert opened["opened"] is True and opened["src"] == 12 and opened["dst"] == 255 and opened["aead"] is True
    outer = value(js, "inspect", aead)
    assert outer["src"] is None and outer["opened"] is False
    codec = load_module(CODEC_PY, "codec_ref2")
    _, fields = codec.decode_aead(bytes.fromhex(KEY_HEX), ab)
    assert fields["src"] == 12 and fields["dst"] == 255
    wrong = one(js, "inspect", aead, "ff" + KEY_HEX[2:])
    assert not wrong["ok"] and "authentication failed" in wrong["error"]
    tampered = bytearray(ab)
    tampered[-1] ^= 0x01
    bad = one(js, "inspect", bytes(tampered).hex(), KEY_HEX)
    assert not bad["ok"]


def test_all_stop_flag_bit_2(js):
    for aead in (False, True):
        o = {"src": 3, "dst": 200, "aead": aead, "all_stop": True}
        if aead:
            o.update(key_hex=KEY_HEX, aead_nonce_hex=AEAD_NONCE_HEX)
        d = bytes.fromhex(value(js, "build", o))
        assert d[5] & 0x04 == 0x04
        info = value(js, "inspect", d.hex(), KEY_HEX if aead else None)
        assert info["all_stop"] is True and info["dst"] == 200
        gw = load_module(GATEWAY_PY, "gw_ref2")
        if not aead:
            assert gw.parse_envelope(d)["all_stop"] is True
        o["all_stop"] = False
        d2 = bytes.fromhex(value(js, "build", o))
        assert d2[5] & 0x04 == 0
    r = one(js, "build", {"src": 3, "dst": "ALL_STOP", "aead": False})
    assert not r["ok"] and "flag bit 2" in r["error"]
    for bad in ({"src": 0, "dst": 5}, {"src": 5, "dst": 0}, {"src": 256, "dst": 5}, {"src": 5, "dst": 256}):
        assert not one(js, "build", dict(bad, aead=False))["ok"]
    ok255 = value(js, "build", {"src": 255, "dst": 255, "aead": False})
    assert bytes.fromhex(ok255)[12] == 255


def test_eight_laws_law0_law1_final_denials(js):
    full_quorum = [1, 2, 3, 4, 5, 6, 7, 8]
    seq = [
        {"task_id": 10, "effects": 0x81, "operator_approved": True, "critical": True, "quorum_nodes": full_quorum},
        {"task_id": 10, "effects": 0x80, "operator_approved": True, "critical": True, "quorum_nodes": full_quorum},
        {"task_id": 11, "effects": 0x82, "operator_approved": True, "quorum_nodes": full_quorum},
        {"task_id": 11, "effects": 0x80, "operator_approved": True},
        {"task_id": 12, "effects": 0x80, "operator_approved": True},
        {"task_id": 13, "effects": 0x00, "operator_approved": True},
        {"task_id": 14, "effects": 0xC0, "operator_approved": True},
        {"task_id": 15, "effects": 0x84, "operator_approved": True},
        {"task_id": 16, "effects": 0x88, "operator_approved": True},
        {"task_id": 17, "effects": 0x90, "operator_approved": True},
        {"task_id": 18, "effects": 0x80, "operator_approved": True, "all_stop": True},
        {"task_id": 19, "effects": 0x80, "operator_approved": False},
        {"task_id": 20, "effects": 0xA0, "operator_approved": True, "quorum_nodes": [1, 2, 3, 4, 5, 6]},
        {"task_id": 21, "effects": 0xA0, "operator_approved": True, "quorum_nodes": full_quorum},
        {"task_id": 22, "effects": 0x83, "operator_approved": True},
        "reset",
        {"task_id": 10, "effects": 0x80, "operator_approved": True},
    ]
    out = value(js, "laws", seq)
    codes = [r if r == "reset" else r["code"] for r in out]
    assert codes == [0x01, 0x03, 0x02, 0x03, 0x00, 0x07, 0x02, 0x04, 0x05, 0x06, 0x0D, 0x09, 0x0A, 0x00, 0x01, "reset", 0x00]
    assert out[0]["final"] is True and out[2]["final"] is True
    assert out[6]["final"] is True and out[6]["code"] == 0x02
    assert out[1]["grant"] is False and out[4]["grant"] is True
    assert out[14]["latched"] == [10, 11, 14, 22]


def test_quorum_7_of_11_blocs(js):
    cases = {
        (1, 2, 3, 4, 5, 6, 7): True,
        (1, 2, 3, 4, 5, 6): False,
        (1, 2, 3, 4, 5, 6, 7, 8, 9): True,
        (1, 2, 3, 4, 5, 6, 10): True,
        (1, 2, 3, 4, 5, 7, 8, 10, 11): True,
        (1, 1, 1, 2, 3, 4, 5, 6): False,
        (12, 13, 14, 15, 1, 2, 3, 4, 5, 6): False,
        (12, 13, 14, 15, 1, 2, 3, 4, 5, 6, 7): True,
        (5, 6, 7, 8, 9, 10, 11): True,
        (): False,
    }
    res = js([{"fn": "quorum", "args": [list(k)]} for k in cases])
    for (k, want), r in zip(cases.items(), res):
        assert r["ok"] and r["value"]["ok"] is want, (k, r)
    q = value(js, "quorum", [12, 13, 14, 15, 1])
    assert q["ignored_without_seat"] == [12, 13, 14, 15] and q["count"] == 1
    q = value(js, "quorum", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
    assert q["blocs"] == [3, 3, 3, 2] and q["count"] == 11
    exhaustive_ok = 0
    combos = []
    for mask in range(1 << 11):
        combos.append([i + 1 for i in range(11) if mask & (1 << i)])
    res = js([{"fn": "quorum", "args": [c]} for c in combos])
    for c, r in zip(combos, res):
        blocs = [sum(1 for n in c if n in b) for b in ([1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11])]
        want = len(c) >= 7 and sum(1 for b in blocs if b) >= 3
        assert r["value"]["ok"] is want
        exhaustive_ok += 1
    assert exhaustive_ok == 2048


def test_operator_token_result_6_hot_pull(js):
    res = js([
        {"fn": "operator", "args": [{"token_present_at_start": True, "hot_pull": False}]},
        {"fn": "operator", "args": [{"token_present_at_start": True, "hot_pull": True, "pull_point": "SCLK edge 150"}]},
        {"fn": "operator", "args": [{"token_present_at_start": True, "hot_pull": True, "pull_point": "after SPI", "reinserted_before_end": True}]},
        {"fn": "operator", "args": [{"token_present_at_start": False}]},
    ])
    ok, pull, reinsert, absent = [r["value"] for r in res]
    assert ok["result"] == 0 and ok["cfg_unlock"] is True and ok["aborted"] is False
    assert pull["result"] == 6 and pull["cfg_unlock"] is False and pull["aborted"] is True
    assert reinsert["result"] == 6 and reinsert["cfg_unlock"] is False and reinsert["rescued_by_reinsert"] is False
    assert absent["cfg_unlock"] is False and absent["aborted"] is True


def test_uart_timeout_recovery(js):
    calls = []
    for baud in (115200, 4000000):
        calls += [
            {"fn": "uart", "args": [{"kind": "truncated-write", "gap_bits": 32, "baud": baud}]},
            {"fn": "uart", "args": [{"kind": "lone-r", "gap_bits": 40, "baud": baud}]},
            {"fn": "uart", "args": [{"kind": "truncated-write", "gap_bits": 20, "baud": baud}]},
            {"fn": "uart", "args": [{"kind": "clean", "gap_bits": 20, "baud": baud}]},
            {"fn": "uart", "args": [{"kind": "clean", "gap_bits": 0, "baud": baud}]},
        ]
    res = [r["value"] for r in js(calls)]
    for i in range(0, 10, 5):
        trunc, lone, waiting, gap20, clean = res[i:i + 5]
        for r in (trunc, lone):
            assert r["partial_dropped"] is True and r["parser_state"] == "IDLE" and r["reset_required"] is False and r["next_clean_frame_ok"] is True
            assert r["timeout_bits"] == 32
        assert waiting["partial_dropped"] is False and waiting["parser_state"] == "WAITING"
        assert gap20["partial_dropped"] is False and gap20["next_clean_frame_ok"] is True
        assert clean["next_clean_frame_ok"] is True and clean["parser_state"] == "IDLE"
    assert not one(js, "uart", {"kind": "clean", "gap_bits": -1})["ok"]
    assert not one(js, "uart", {"kind": "clean", "baud": 9600})["ok"]


def omega_audit(path):
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    docs = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node, clean=False) is not None:
                docs += 1
    return {"file": Path(path).name, "hash_chars": src.count(chr(35)), "dollar_chars": src.count(chr(36)), "docstrings": docs}


def test_omega_clean_python_files():
    files = [Path(__file__).resolve()]
    for f in files:
        a = omega_audit(f)
        assert a["hash_chars"] == 0 and a["dollar_chars"] == 0 and a["docstrings"] == 0, a
