import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

import pytest

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / "laptop_scenario.html"
NODE = shutil.which("node")

SECTOR_NAMES = ["Water", "Sewer", "Trash", "Gas", "Hospital", "Police", "Fire", "Military", "Transport", "Comms", "Housing", "Plants", "Organics", "Rocks", "Atmosphere"]
SEAT_NAMES = ["Ecology 1", "Ecology 2", "Ecology 3", "Engineering 1", "Engineering 2", "Indigenous Steward 1", "Indigenous Steward 2", "Agriculture 1", "Agriculture 2", "Ethics", "At-Large"]

DRIVER = r"""
const fs = require("fs");
const vm = require("vm");
const src = fs.readFileSync(process.argv[2], "utf8");
const sandbox = {console, TextEncoder, TextDecoder};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(src, sandbox);
const S = sandbox.SolLatticePhoneSim;
const gate = S.createAdmissionGate();
const plain = gate.check({src: 16, seq: 5, nonce: 9, aead: false, signature: "valid"});
const good = gate.check({src: 16, seq: 6, nonce: 10, aead: true, aead_ok: true, signature: "valid"});
const board = S.createParameterBoard();
const led = S.createLedger();
const outR = S.setParameterValue(board, led, {sector: "transport", subsystem: 0, parameter: "Incidents open"}, 99);
const store = S.createSupplyStore();
const led2 = S.createLedger();
S.setSupplyLevel(store, led2, "fire", "Foam concentrate", 1);
const consumed = S.consumeSupply(store, led2, "fire", "Foam concentrate");
const named = S.quorumDrillNamed([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], S.createLedger());
const wx = S.runWeatherEvent(0, S.createParameterBoard(), S.createLedger());
process.stdout.write(JSON.stringify({
  sectors: S.SECTOR_PROFILES.map(s => s.name),
  facilities: S.FACILITY_PROFILES.map(f => f.departments.length),
  scenarios: S.FACILITY_PROFILES.reduce((n, f) => n + f.departments.reduce((m, d) => m + d.scenarios.length, 0), 0),
  plainRefused: plain.admitted === false && plain.reason.startsWith("AEAD not present"),
  goodAdmitted: good.admitted === true,
  paramAlarm: outR.inRange === false && led.entries.some(e => e.severity === "alarm"),
  supplyOut: consumed.out === true,
  seats: S.SEAT_NAMES,
  posts: [12, 13, 14, 15].map(n => S.commandNodeName(n)),
  namedOk: named.ok === true,
  weatherEffects: wx.effects.length,
  paperFigures: [S.ALL_STOP_PAPER_MS, S.ZEROIZE_PAPER_MS]
}));
"""


class Ids(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k == "id":
                self.ids.append(v)


@unittest.skipUnless(NODE, "node is required")
class LaptopScenarioProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = PAGE.read_text(encoding="utf-8")
        parser = Ids()
        parser.feed(cls.text)
        cls.ids = parser.ids
        scripts = re.findall(r"<script>(.*?)</script>", cls.text, re.S)
        cls.added = scripts[-1]
        with tempfile.TemporaryDirectory() as tmp:
            script_file = Path(tmp) / "added.js"
            script_file.write_text(cls.added, encoding="utf-8")
            driver = Path(tmp) / "driver.js"
            driver.write_text(DRIVER, encoding="utf-8")
            proc = subprocess.run([NODE, str(driver), str(script_file)], capture_output=True, text=True, timeout=120)
            assert proc.returncode == 0, proc.stderr
            cls.r = json.loads(proc.stdout)

    def test_original_scenario_link_behaviour_kept(self):
        for rid in ("scenario", "copy", "share", "status"):
            self.assertIn(rid, self.ids)
        for phrase in ("Paste scenario or link", "It does not run a simulation", "This page cannot control hardware", "Laptop simulation scenario"):
            self.assertIn(phrase, self.text)
        self.assertIn("sol-lattice-desktop-scenario", self.text)

    def test_ids_unique(self):
        self.assertEqual(len(self.ids), len(set(self.ids)))

    def test_extension_panels_present(self):
        for rid in ("fac-facility", "fac-department", "fac-guide", "sec-sector", "sec-params", "sec-cross", "sec-weather", "sup-scope", "sup-item", "report-output", "qd-seats", "wave-run", "rt-replay", "trend-svg", "audit-run", "wo-create", "explain-select"):
            self.assertIn(rid, self.ids)

    def test_full_engine_present(self):
        self.assertEqual(self.r["sectors"], SECTOR_NAMES)
        self.assertEqual(self.r["facilities"], [5, 6, 6])
        self.assertEqual(self.r["scenarios"], 54)
        self.assertEqual(self.r["weatherEffects"], 6)
        self.assertEqual(self.r["paperFigures"], [29.5, 524.82])

    def test_both_required_admission(self):
        self.assertTrue(self.r["plainRefused"])
        self.assertTrue(self.r["goodAdmitted"])

    def test_numeric_inputs_supplies_and_quorum_names(self):
        self.assertTrue(self.r["paramAlarm"])
        self.assertTrue(self.r["supplyOut"])
        self.assertEqual(self.r["seats"], SEAT_NAMES)
        self.assertEqual(self.r["posts"], ["All-Stop Authority", "Ledger Anchor", "Cage Watch", "Succession Watch"])
        self.assertTrue(self.r["namedOk"])
        self.assertIn("no quorum vote", self.text)


def test_scenario_link_changes_in_open_tab():
    from playwright.sync_api import sync_playwright

    desktop = json.dumps({"type": "sol-lattice-desktop-scenario", "version": 1, "name": "first"})
    workbench = json.dumps({"type": "sol-lattice-workbench-scenario", "version": 1, "name": "second"})
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("C_ENGINE_BROWSER_EXECUTABLE"), headless=True
        )
        try:
            page = browser.new_page()
            page.add_init_script("""
                Object.defineProperty(navigator, 'clipboard', {
                    value: {writeText: () => new Promise(resolve => { window.finishCopy = resolve; })}
                });
            """)
            page.goto(PAGE.as_uri() + "#scenario=" + quote(desktop), wait_until="load")
            assert page.locator("#scenario").input_value() == desktop
            assert page.locator("#copy").is_enabled()
            assert page.locator("#share").is_enabled()
            page.locator("#copy").click()
            page.wait_for_function("() => typeof window.finishCopy === 'function'")
            page.evaluate("(fragment) => { location.hash = fragment; }", "scenario=" + quote(workbench))
            page.wait_for_function("(value) => document.querySelector('#scenario').value === value", arg=workbench)
            page.evaluate("() => window.finishCopy()")
            assert "simulation workbench" in page.locator("#status").inner_text()
            page.evaluate("() => { location.hash = 'scenario=%not-valid'; }")
            page.wait_for_function("() => document.querySelector('#status').textContent.startsWith('Could not read scenario:')")
            assert page.locator("#scenario").input_value() == ""
            assert page.locator("#copy").is_disabled()
            assert page.locator("#share").is_disabled()
            page.go_back()
            page.wait_for_function("(value) => document.querySelector('#scenario').value === value", arg=workbench)
            assert page.locator("#copy").is_enabled()
            assert page.locator("#share").is_enabled()
            page.go_back()
            page.wait_for_function("(value) => document.querySelector('#scenario').value === value", arg=desktop)
            assert "visual simulator" in page.locator("#status").inner_text()
            page.evaluate("() => { location.hash = ''; }")
            page.wait_for_function("() => document.querySelector('#status').textContent.startsWith('Could not read scenario:')")
            assert page.locator("#scenario").input_value() == ""
            assert page.locator("#copy").is_disabled()
            assert page.locator("#share").is_disabled()
        finally:
            browser.close()


@pytest.mark.parametrize(
    "page_path",
    [
        ROOT / "phone_simulator.html",
        PAGE,
        ROOT.parent / "sol-lattice-phone-simulator-pwa-2026-12-30" / "phone_simulator_omega_prime.html",
    ],
    ids=["main", "laptop", "phone"],
)
@pytest.mark.parametrize("viewport_width", [320, 390])
def test_mobile_controls_after_long_drill_output(page_path, viewport_width):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("C_ENGINE_BROWSER_EXECUTABLE"), headless=True
        )
        try:
            page = browser.new_page(viewport={"width": viewport_width, "height": 844}, is_mobile=True, has_touch=True)
            page.set_default_timeout(5000)
            page.add_init_script("window.printCalls = 0; window.print = () => { window.printCalls++; };")
            page.goto(page_path.as_uri(), wait_until="load")
            for facility in page.locator("#fac-facility option").evaluate_all("(xs) => xs.map(x => x.value)"):
                page.locator("#fac-facility").select_option(facility)
                for department in page.locator("#fac-department option").evaluate_all("(xs) => xs.map(x => x.value)"):
                    page.locator("#fac-department").select_option(department)
                    page.locator("#fac-drill-run").tap()
                    assert "Drill " in page.locator("#fac-drill-result").inner_text()
            assert page.evaluate("() => document.documentElement.scrollWidth") <= viewport_width
            page.locator("#sec-sector").select_option("gas")
            page.locator("#sec-params input").first.fill("100000")
            page.locator("#sec-params input").first.dispatch_event("change")
            assert "OUTSIDE" in page.locator("#sec-status").inner_text()
            assert page.evaluate("() => document.documentElement.scrollWidth") <= viewport_width
            page.locator("#sec-cross-run").tap()
            assert "ran across" in page.locator("#sec-status").inner_text()
            page.locator("#sec-weather-run").tap()
            assert "Weather" in page.locator("#sec-status").inner_text()
            for seat in page.locator("#qd-seats input").all():
                seat.check()
            page.locator("#qd-run").tap()
            assert "PROCEEDS" in page.locator("#qd-result").inner_text()
            for seat in page.locator("#qd-seats input").all():
                seat.uncheck()
            page.locator("#qd-run").tap()
            assert "DENY quorum" in page.locator("#qd-result").inner_text()
            for button in ("rt-replay", "rt-forged", "rt-rogue"):
                page.locator("#" + button).tap()
                assert "REFUSED" in page.locator("#rt-result").inner_text()
            page.locator("#ho-sign").tap()
            page.locator("#ho-verify").tap()
            assert "accepted" in page.locator("#ho-result").inner_text()
            page.locator("#ho-tamper").check()
            page.locator("#ho-sign").tap()
            page.locator("#ho-verify").tap()
            assert "REFUSED" in page.locator("#ho-result").inner_text()
            page.locator("#sup-set-value").fill("0")
            page.locator("#sup-set").tap()
            page.locator("#sup-consume").tap()
            assert "OUT" in page.locator("#sup-status").inner_text()
            page.locator("#sup-order").tap()
            for _ in range(4):
                if "delivered" in page.locator("#sup-movements").inner_text():
                    break
                page.locator("#sup-advance").tap()
            assert "delivered" in page.locator("#sup-movements").inner_text()
            for button in ("report-print", "audit-print", "sec-full-report"):
                page.locator("#" + button).tap()
            assert page.evaluate("() => window.printCalls") == 3
            assert page.evaluate("() => document.documentElement.scrollWidth") <= viewport_width
        finally:
            browser.close()


if __name__ == "__main__":
    unittest.main()
