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
import os
import re
import shutil
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT_PAGE = HERE / "phone_simulator.html"
LAPTOP_PAGE = HERE / "laptop_scenario.html"
PHONE_PAGE = HERE.parent / "sol-lattice-phone-simulator-pwa-2026-12-30" / "phone_simulator_omega_prime.html"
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


@pytest.mark.parametrize("page_path", [ROOT_PAGE, LAPTOP_PAGE, PHONE_PAGE], ids=["main", "laptop", "phone"])
@pytest.mark.parametrize("mobile", [False, True], ids=["desktop", "phone-sized"])
def test_c_engine_in_browser(page_path, mobile):
    from playwright.sync_api import sync_playwright

    handler = partial(SimpleHTTPRequestHandler, directory=str(HERE.parent))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as playwright:
            executable = os.environ.get("C_ENGINE_BROWSER_EXECUTABLE")
            browser = playwright.chromium.launch(executable_path=executable, headless=True)
            try:
                page = browser.new_page(
                    viewport={"width": 390 if mobile else 1365, "height": 844 if mobile else 900},
                    is_mobile=mobile,
                    has_touch=mobile,
                )

                def press(selector):
                    control = page.locator(selector)
                    if mobile:
                        control.tap()
                    else:
                        control.click()

                path = page_path.relative_to(HERE.parent).as_posix()
                url = f"http://127.0.0.1:{server.server_port}/{path}"

                def add_policy_probe(route):
                    response = route.fetch()
                    html = response.text().replace(
                        "</body>",
                        """<script>
                        try { new Function('return 1')(); document.body.dataset.evalBlocked = 'false'; }
                        catch (error) { document.body.dataset.evalBlocked = String(error instanceof EvalError); }
                        </script></body>""",
                    )
                    route.fulfill(response=response, body=html)

                page.route(url, add_policy_probe)
                page.goto(url, wait_until="load")
                page.wait_for_function(
                    "() => document.querySelector('#c-engine-status').textContent.includes('C engine: live')",
                    timeout=10000,
                )
                assert page.locator("body").get_attribute("data-eval-blocked") == "true"
                press("#c-law-run")
                assert "passes the Eight Laws gate" in page.locator("#c-law-out").inner_text()
                page.locator("#c-act").fill("0")
                press("#c-act-run")
                assert "not addressable" in page.locator("#c-act-out").inner_text()
                press("#c-q-run")
                assert "meets the quorum" in page.locator("#c-q-out").inner_text()
                page.locator("#c-q-approvals").fill("6")
                press("#c-q-run")
                assert "does not meet the quorum" in page.locator("#c-q-out").inner_text()
                page.locator("#c-ad-aead").select_option("fail")
                press("#c-ad-run")
                assert "Modeled verdict (simulation)" in page.locator("#c-ad-out").inner_text()
                page.locator("#c-ad-aead").select_option("pass")
                press("#c-ad-run")
                assert "admitted under the both-required rule" in page.locator("#c-ad-out").inner_text()
                press("#c-ad-run")
                assert "refused by the C envelope path" in page.locator("#c-ad-out").inner_text()
                press("#c-led-run")
                assert "1 entries" in page.locator("#c-led-out").inner_text()
                assert "hash chain valid" in page.locator("#c-led-out").inner_text()
                if mobile and page_path == LAPTOP_PAGE:
                    assert page.evaluate("() => document.documentElement.scrollWidth") <= 390
                if page_path == PHONE_PAGE:
                    page.unroute(url, add_policy_probe)
                    page.wait_for_function(
                        "() => navigator.serviceWorker.controller !== null",
                        timeout=10000,
                    )
                    page.context.set_offline(True)
                    page.reload(wait_until="load")
                    page.wait_for_function(
                        "() => document.querySelector('#c-engine-status').textContent.includes('C engine: live')",
                        timeout=10000,
                    )
                    press("#c-q-run")
                    assert "meets the quorum" in page.locator("#c-q-out").inner_text()
            finally:
                browser.close()
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
