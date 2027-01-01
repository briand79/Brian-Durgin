"""C engine wiring tests for the SOL Lattice root page and laptop page.

Both pages embed sol_c_engine.js (Plane Base Omega C core as WebAssembly,
package sol-lattice/galactus255-c-engine-wasm-2027-01-01) verbatim inside
their existing script blocks - the root page keeps its single <script>
tag - plus a CEngineBridge in the core script and a C engine panel.
Contract: "C engine: live" shows only when SolCEngine.available is true;
if the module cannot load, the C verdicts are disabled and the page says
so plainly; a page-side verdict is never presented as a C verdict.
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT_PAGE = HERE / "phone_simulator.html"
LAPTOP_PAGE = HERE / "laptop_scenario.html"
ENGINE_FILE = HERE / ".." / "galactus255-c-engine-wasm-2027-01-01" / "sol_c_engine.js"
NODE = shutil.which("node")

DRIVER = r"""
const fs = require("fs");
const vm = require("vm");
const files = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const sandbox = {console, TextEncoder, TextDecoder, atob, Buffer, setTimeout, Promise};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
for (const f of files) vm.runInContext(fs.readFileSync(f, "utf8"), sandbox, {filename: f});
const S = sandbox.SolLatticePhoneSim;
const B = S && S.CEngineBridge;
(async () => {
  const out = {hasBridge: !!B};
  if (!B) { process.stdout.write(JSON.stringify(out)); return; }
  out.lawBeforeLoad = B.lawGate(0, 100);
  out.loadOk = await B.load();
  out.status = B.status();
  if (out.loadOk) {
    out.lawPass = B.lawGate(0, 100);
    out.lawSol = B.lawGate(0, 0);
    out.addr1 = B.address(1);
    out.addr256 = B.address(256);
    out.quorum6 = B.quorum(6, 11);
    out.quorum7 = B.quorum(7, 11);
    out.admitOk = B.admit(100, 0, 1, true, true, "HELLO");
    out.admitMldsa = B.admit(100, 0, 3, true, false, "HELLO");
    out.ledger = B.ledger();
  }
  process.stdout.write(JSON.stringify(out));
})().catch((e) => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
"""


def run_driver(tmp_path, bodies):
    files = []
    for i, body in enumerate(bodies):
        p = tmp_path / f"s{i}.js"
        p.write_text(body, encoding="utf-8")
        files.append(str(p))
    driver = tmp_path / "driver.js"
    driver.write_text(DRIVER, encoding="utf-8")
    lst = tmp_path / "list.json"
    lst.write_text(json.dumps(files), encoding="utf-8")
    proc = subprocess.run([NODE, str(driver), str(lst)], capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def scripts_of(path):
    return re.findall(r"<script>(.*?)</script>", path.read_text(encoding="utf-8"), re.S)


def check_page(tmp_path, page, bodies_for_driver):
    text = page.read_text(encoding="utf-8")
    engine = ENGINE_FILE.read_text(encoding="utf-8")
    assert engine in text, "engine not embedded verbatim"
    assert 'id="c-engine-panel"' in text
    assert 'id="c-engine-status"' in text
    assert "C engine: live" in text
    assert "C-engine verdicts are disabled" in text
    out = run_driver(tmp_path, bodies_for_driver)
    assert out["hasBridge"] is True
    assert out["lawBeforeLoad"]["available"] is False
    assert out["loadOk"] is True
    assert out["status"]["live"] is True and out["status"]["message"] == "C engine: live"
    assert out["lawPass"]["status"] == 0
    assert out["lawSol"]["status"] == 2
    assert out["addr1"]["band"] == "command"
    assert out["addr256"]["status"] == 3
    assert out["quorum6"]["pass"] is False and out["quorum7"]["pass"] is True
    assert out["admitOk"]["status"] == 0
    assert out["admitMldsa"]["status"] == 1002 and out["admitMldsa"]["modeled"] is True
    assert out["ledger"]["count"] == 1 and out["ledger"]["chainValid"] is True


def test_root_page_single_script_and_engine_live(tmp_path):
    text = ROOT_PAGE.read_text(encoding="utf-8")
    assert text.count("<script>") == 1  # single-script invariant preserved
    bodies = scripts_of(ROOT_PAGE)
    assert len(bodies) == 1
    check_page(tmp_path, ROOT_PAGE, bodies)


def test_laptop_page_engine_in_extension_block(tmp_path):
    bodies = scripts_of(LAPTOP_PAGE)
    assert len(bodies) == 2
    assert "SOL_ENGINE_WASM_B64" in bodies[-1]
    check_page(tmp_path, LAPTOP_PAGE, [bodies[-1]])
