import json
import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / "phone_simulator.html"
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
const board = S.createParameterBoard();
const led = S.createLedger();
const inR = S.setParameterValue(board, led, {sector: "hospital", headline: true, parameter: "Emergency department waiting"}, 20);
const outR = S.setParameterValue(board, led, {sector: "hospital", headline: true, parameter: "Emergency department waiting"}, 95);
const store = S.createSupplyStore();
const led2 = S.createLedger();
S.setSupplyLevel(store, led2, "hospital", "Medical oxygen", 0.2);
const consumed = S.consumeSupply(store, led2, "hospital", "Medical oxygen");
const crossLed = S.createLedger();
const cross = S.runCrossCascade(0, crossLed);
const wxLed = S.createLedger();
const wx = S.runWeatherEvent(0, S.createParameterBoard(), wxLed);
const named = S.quorumDrillNamed([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], S.createLedger());
process.stdout.write(JSON.stringify({
  offlineApi: typeof sandbox.solPhoneSimulator,
  sectors: S.SECTOR_PROFILES.map(s => s.name),
  subsystems: S.SECTOR_PROFILES.reduce((n, s) => n + s.subsystems.length, 0),
  facilities: S.FACILITY_PROFILES.map(f => f.departments.length),
  inOk: inR.inRange === true,
  outAlarm: outR.inRange === false && led.entries.some(e => e.kind === "parameter" && e.severity === "alarm"),
  impact: outR.impact ? outR.impact.people : 0,
  supplyOut: consumed.out === true && led2.entries.some(e => e.kind === "supply-out" && e.band === "protection"),
  crossSectors: cross.steps.map(s => s.sectorName),
  crossLedgered: ["Gas", "Hospital", "Comms"].every(n => crossLed.entries.some(e => e.kind === "cross-cascade" && e.summary.includes(n))),
  weatherEffects: wx.effects.length,
  weatherLedgered: ["Sewer", "Water", "Transport", "Fire", "Housing"].every(n => wxLed.entries.some(e => e.kind === "weather" && e.summary.includes(n))),
  seats: S.SEAT_NAMES,
  posts: [12, 13, 14, 15].map(n => S.commandNodeName(n)),
  namedOk: named.ok === true && named.seat_record[6].name === "Indigenous Steward 2"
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
class PhoneSimulatorProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = PAGE.read_text(encoding="utf-8")
        parser = Ids()
        parser.feed(cls.text)
        cls.ids = parser.ids
        cls.script = cls.text.split("<script>", 1)[1].split("</script>", 1)[0]
        with tempfile.TemporaryDirectory() as tmp:
            script_file = Path(tmp) / "page.js"
            script_file.write_text(cls.script, encoding="utf-8")
            driver = Path(tmp) / "driver.js"
            driver.write_text(DRIVER, encoding="utf-8")
            proc = subprocess.run([NODE, str(driver), str(script_file)], capture_output=True, text=True, timeout=120)
            assert proc.returncode == 0, proc.stderr
            cls.r = json.loads(proc.stdout)

    def test_single_script_tag_preserved(self):
        self.assertEqual(self.text.count("<script>"), 1)
        self.assertNotIn("<script src=", self.text)

    def test_ids_unique_and_original_ids_kept(self):
        self.assertEqual(len(self.ids), len(set(self.ids)))
        for rid in ("individual-sectors", "individual-results", "fields", "votes", "run", "neutral", "results", "stages", "recover", "example"):
            self.assertIn(rid, self.ids)

    def test_extension_panels_present(self):
        for rid in ("fac-facility", "fac-department", "fac-guide", "sec-sector", "sec-params", "sec-cross", "sec-weather", "sup-scope", "sup-item", "report-output"):
            self.assertIn(rid, self.ids)

    def test_original_simulator_still_runs(self):
        self.assertEqual(self.r["offlineApi"], "object")

    def test_fifteen_sectors_in_brians_order(self):
        self.assertEqual(self.r["sectors"], SECTOR_NAMES)
        self.assertEqual(self.r["subsystems"], 61)
        self.assertEqual(self.r["facilities"], [5, 6, 6])

    def test_numeric_input_rule_and_impact(self):
        self.assertTrue(self.r["inOk"])
        self.assertTrue(self.r["outAlarm"])
        self.assertGreater(self.r["impact"], 0)

    def test_supplies_out_raises_protection_alarm(self):
        self.assertTrue(self.r["supplyOut"])

    def test_cross_sector_cascade_ledgered(self):
        self.assertEqual(self.r["crossSectors"], ["Gas", "Hospital", "Comms", "Hospital"])
        self.assertTrue(self.r["crossLedgered"])

    def test_weather_rolls_across_sectors(self):
        self.assertEqual(self.r["weatherEffects"], 6)
        self.assertTrue(self.r["weatherLedgered"])

    def test_command_nodes_named(self):
        self.assertEqual(self.r["seats"], SEAT_NAMES)
        self.assertEqual(self.r["posts"], ["All-Stop Authority", "Ledger Anchor", "Cage Watch", "Succession Watch"])
        self.assertTrue(self.r["namedOk"])
        for name in SEAT_NAMES + self.r["posts"]:
            self.assertIn(name, self.text)
        self.assertIn("no quorum vote", self.text)


if __name__ == "__main__":
    unittest.main()
