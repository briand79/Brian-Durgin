import hashlib
import json
import os
import re
import shutil
import subprocess

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
COPIES = [
    os.path.join(HERE, "android", "app", "src", "main", "assets", "www", "index.html"),
    os.path.join(HERE, "android", "app", "src", "main", "assets", "www", "phone_simulator_omega_prime.html"),
    os.path.join(HERE, "ios", "SolLatticeOmegaPrime", "www", "index.html"),
    os.path.join(HERE, "ios", "SolLatticeOmegaPrime", "www", "phone_simulator_omega_prime.html"),
]
NODE = shutil.which("node")
MARKERS = ["FACILITY_PROFILES", "createAdmissionGate", "admissionCheck", "runDrill", "runCascade", "quorumDrill", "allStopWave",
           "redTeamAttack", "alarmsByBand", "shiftReport", "computeTrend", "createHandover", "linkSites", "traineeScore",
           "createCustomProfile", "auditWalkthrough", "createWorkOrder", "signOffWorkOrder", "explainRefusal",
           "fac-facility", "fac-department", "env-sig", "env-admit", "qd-seats", "wave-run", "rt-replay", "ledger-list",
           "report-output", "trend-svg", "ho-sign", "link-run", "score-run", "custom-add", "audit-run", "wo-create", "explain-select",
           "Power Plant", "Water Treatment Plant", "Wastewater Plant", "29.5", "524.82", "both-required ruling"]


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def test_four_copies_byte_identical_after_extension():
    hashes = [sha256(p) for p in COPIES]
    assert len(set(hashes)) == 1, hashes
    for p in COPIES:
        assert os.path.getsize(p) > 100000, p


def test_new_features_present_in_copies():
    for p in COPIES:
        text = read(p)
        for marker in MARKERS:
            assert marker in text, (p, marker)


def core_script(path):
    text = read(path)
    scripts = re.findall(r"<script>(.*?)</script>", text, re.S)
    for body in scripts:
        if "SolLatticePhoneSim" in body and "FACILITY_PROFILES" in body:
            return body
    raise AssertionError("core script not found in " + path)


DRIVER = r"""
const fs = require("fs");
const vm = require("vm");
const src = fs.readFileSync(process.argv[2], "utf8");
const sandbox = {console, TextEncoder, TextDecoder};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(src, sandbox);
const S = sandbox.SolLatticePhoneSim;
const out = {};
out.facilities = S.FACILITY_PROFILES.map(f => f.id);
out.departments = S.FACILITY_PROFILES.reduce((n, f) => n + f.departments.length, 0);
out.scenarios = S.FACILITY_PROFILES.reduce((n, f) => n + f.departments.reduce((m, d) => m + d.scenarios.length, 0), 0);
const led = S.createLedger();
out.drill = S.runDrill("power", "control-room", 0, led);
out.admission = S.createAdmissionGate().check({aead: true, aead_ok: true, signature: "valid", src: 1, seq: 1, nonce: 1});
out.plain = S.createAdmissionGate().check({aead: false, signature: "valid", src: 1, seq: 1, nonce: 1});
out.quorumFail = S.quorumDrill([1, 2, 4], S.createLedger());
out.trend = S.computeTrend("water", "disinfection", true);
out.explain = S.explainRefusal("sig-invalid");
process.stdout.write(JSON.stringify(out));
"""


def test_mobile_copy_javascript_runs_profiles(tmp_path):
    if NODE is None:
        pytest.fail("node is required")
    core = tmp_path / "core.js"
    core.write_text(core_script(COPIES[0]), encoding="utf-8")
    driver = tmp_path / "driver.js"
    driver.write_text(DRIVER, encoding="utf-8")
    proc = subprocess.run([NODE, str(driver), str(core)], capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    assert out["facilities"] == ["power", "water", "wastewater"]
    assert out["departments"] == 17
    assert out["scenarios"] == 54
    assert out["drill"]["steps"]
    assert out["admission"]["admitted"] is True
    assert out["plain"]["admitted"] is False
    assert out["plain"]["reason"].startswith("AEAD not present")
    assert out["quorumFail"]["ok"] is False and out["quorumFail"]["code"] == 10
    assert out["trend"]["crossed"] is True
    assert len(out["explain"]["plain"]) > 30


NEW_MARKERS = [
    "SECTOR_PROFILES", "sectorProfile", "sectorSubsystem", "runSectorScenario", "CROSS_SECTOR_CASCADES", "runCrossCascade",
    "WEATHER_EVENTS", "runWeatherEvent", "createParameterBoard", "setParameterValue", "SEAT_NAMES", "COMMAND_POSTS",
    "commandNodeName", "SUPPLY_ITEMS", "createSupplyStore", "consumeSupply", "orderResupply", "quorumDrillNamed", "reportExtras",
    "sec-sector", "sec-params", "sec-cross", "sec-weather", "sup-scope", "sup-item", "fac-guide",
    "All-Stop Authority", "Ledger Anchor", "Cage Watch", "Succession Watch",
    "Ecology 1", "Indigenous Steward 2", "Agriculture 2", "At-Large",
    "Guide: the lattice in plain words", "no quorum vote",
    "Water", "Sewer", "Trash", "Gas", "Hospital", "Police", "Fire", "Military", "Transport", "Comms", "Housing", "Plants", "Organics", "Rocks", "Atmosphere",
]

DRIVER2 = r"""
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
const out = S.setParameterValue(board, led, {sector: "sewer", subsystem: 0, parameter: "Surcharge level"}, 97);
const store = S.createSupplyStore();
const led2 = S.createLedger();
S.setSupplyLevel(store, led2, "gas", "Odorant", 0.4);
const consumed = S.consumeSupply(store, led2, "gas", "Odorant");
const named = S.quorumDrillNamed([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], S.createLedger());
process.stdout.write(JSON.stringify({
  sectors: S.SECTOR_PROFILES.map(s => s.name),
  subsystems: S.SECTOR_PROFILES.reduce((n, s) => n + s.subsystems.length, 0),
  paramOut: out.inRange === false && led.entries.some(e => e.severity === "alarm"),
  supplyOut: consumed.out === true && led2.entries.some(e => e.kind === "supply-out" && e.band === "protection"),
  seats: S.SEAT_NAMES,
  post14: S.commandNodeName(14),
  namedOk: named.ok === true && named.seat_record[4].name === "Engineering 2"
}));
"""


def test_sector_features_present_in_copies():
    for p in COPIES:
        with open(p, encoding="utf-8") as fh:
            text = fh.read()
        for marker in NEW_MARKERS:
            assert marker in text, (p.name, marker)


def test_sector_engine_runs_from_a_mobile_copy(tmp_path):
    target = COPIES[0]
    with open(target, encoding="utf-8") as fh:
        target_text = fh.read()
    scripts = re.findall(r"<script>(.*?)</script>", target_text, re.S)
    core = [s for s in scripts if "SolLatticePhoneSim" in s and "FACILITY_PROFILES" in s][0]
    core_file = tmp_path / "core.js"
    core_file.write_text(core, encoding="utf-8")
    driver = tmp_path / "driver2.js"
    driver.write_text(DRIVER2, encoding="utf-8")
    proc = subprocess.run([NODE, str(driver), str(core_file)], capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    r = json.loads(proc.stdout)
    assert r["sectors"] == ["Water", "Sewer", "Trash", "Gas", "Hospital", "Police", "Fire", "Military", "Transport", "Comms", "Housing", "Plants", "Organics", "Rocks", "Atmosphere"]
    assert r["subsystems"] == 61
    assert r["paramOut"] is True
    assert r["supplyOut"] is True
    assert r["seats"][0] == "Ecology 1" and r["seats"][10] == "At-Large"
    assert r["post14"] == "Cage Watch"
    assert r["namedOk"] is True
