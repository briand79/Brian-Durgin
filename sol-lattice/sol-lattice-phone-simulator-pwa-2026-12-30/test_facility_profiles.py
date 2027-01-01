import json
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PAGE = HERE / "phone_simulator_omega_prime.html"
NODE = shutil.which("node")
BAND_RANGES = {"command": (1, 15), "monitoring": (16, 95), "intervention": (96, 165), "restoration": (166, 215), "protection": (216, 245), "science": (246, 255)}
EXPECTED_DEPARTMENTS = {
    "power": ["Control Room Operations", "Generation and Turbine", "Electrical Distribution and Switchyard", "Maintenance", "Safety and Compliance"],
    "water": ["Intake and Treatment", "Disinfection", "Distribution", "Laboratory and Water Quality", "Maintenance", "Safety and Compliance"],
    "wastewater": ["Headworks and Lift Stations", "Primary Treatment", "Aeration and Activated Sludge", "Clarification and Sludge Return", "Disinfection and Effluent", "Solids Handling"],
}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.scripts = []
        self._in_script = False
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "script":
            self._in_script = True
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "script" and self._in_script:
            self.scripts.append("".join(self._buf))
            self._in_script = False

    def handle_data(self, data):
        if self._in_script:
            self._buf.append(data)


def parse_page():
    text = PAGE.read_text(encoding="utf-8")
    p = PageParser()
    p.feed(text)
    p.close()
    return text, p


def core_script():
    _, p = parse_page()
    for body in p.scripts:
        if "SolLatticePhoneSim" in body and "FACILITY_PROFILES" in body:
            return body
    raise AssertionError("core script with facility profiles not found")


DRIVER = r"""
const fs = require("fs");
const vm = require("vm");
const src = fs.readFileSync(process.argv[2], "utf8");
const sandbox = {console, TextEncoder, TextDecoder};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(src, sandbox);
const S = sandbox.SolLatticePhoneSim;
const req = JSON.parse(fs.readFileSync(0, "utf8"));
function call(c) {
  const a = c.args || [];
  switch (c.fn) {
    case "exports": return Object.keys(S).sort();
    case "profiles": return S.FACILITY_PROFILES;
    case "truth": {
      const out = [];
      for (const aead of [true, false]) for (const ok of [true, false]) for (const sig of ["valid", "missing", "invalid"]) {
        const g = S.createAdmissionGate();
        const r = g.check({aead, aead_ok: ok, signature: sig, src: 16, seq: 1, nonce: 1});
        out.push({aead, ok, sig, admitted: r.admitted, aead_state: r.aead, reason: r.reason});
      }
      return out;
    }
    case "plainReason": return S.createAdmissionGate().check({aead: false, signature: "valid", src: 1, seq: 1, nonce: 1}).reason;
    case "drill": return S.runDrill(a[0], a[1], a[2], S.createLedger());
    case "cascade": return S.runCascade(a[0], a[1], a[2], S.createLedger());
    case "quorumDrill": return S.quorumDrill(a[0], S.createLedger());
    case "wave": return S.allStopWave(a[0], a[1], S.createLedger());
    case "redteam": return S.redTeamAttack(a[0], a[1] || {}, S.createLedger());
    case "ledgerRun": {
      const led = S.createLedger();
      S.runDrill("water", "intake-treatment", 3, led);
      S.runDrill("power", "safety-compliance", 1, led);
      const rep = S.createReplay(led.entries);
      const first = rep.current();
      rep.next();
      const second = rep.current();
      rep.prev();
      const back = rep.current();
      return {entries: led.entries, alarms: S.alarmsByBand(led.entries), first, second, back, playCount: rep.play().length};
    }
    case "report": {
      const led = S.createLedger();
      S.runDrill("water", "intake-treatment", 0, led);
      return S.shiftReport(led.entries, {facility: "Water Treatment Plant", department: "Intake and Treatment"});
    }
    case "trend": return S.computeTrend(a[0], a[1], a[2]);
    case "handover": {
      const out = {};
      const h1 = S.createHandover(); const l1 = S.createLedger();
      h1.sign(l1, "valid"); out.okPath = h1.verify(l1); out.okEntries = l1.entries.length;
      const h2 = S.createHandover(); const l2 = S.createLedger();
      h2.sign(l2, "invalid"); out.badSig = h2.verify(l2); out.badSigEntries = l2.entries.filter(e => e.kind === "handover").length;
      const h3 = S.createHandover(); const l3 = S.createLedger();
      h3.sign(l3, "valid"); l3.append("note", "monitoring", "changed after sign-off", "info"); out.mismatch = h3.verify(l3);
      return out;
    }
    case "link": {
      const dropped = S.linkSites("power", "control-room", "water", "intake-treatment", {dropAt: 4, exchanges: 6}, S.createLedger());
      const led = S.createLedger();
      const dropped2 = S.linkSites("power", "control-room", "water", "intake-treatment", {dropAt: 4, exchanges: 6}, led);
      const clean = S.linkSites("power", "control-room", "water", "intake-treatment", {dropAt: 0, exchanges: 6}, S.createLedger());
      return {dropped, clean, linkEntries: led.entries};
    }
    case "score": return [S.traineeScore(a[0]), S.traineeScore(a[1]), S.traineeScore(a[2])];
    case "custom": {
      const cp = S.createCustomProfile();
      const out = {added: null, errors: {}};
      out.added = cp.add("My pump", "monitoring", 40);
      for (const t of [["sol0", "Bad", "monitoring", 0], ["band", "Bad", "command", 40], ["dup", "Dup", "monitoring", 40], ["name", "   ", "monitoring", 41]]) {
        try { cp.add(t[1], t[2], t[3]); out.errors[t[0]] = ""; } catch (e) { out.errors[t[0]] = e.message; }
      }
      out.profile = cp.profile();
      return out;
    }
    case "audit": {
      return {clean: S.auditWalkthrough({effects: 0x80}), dirty: S.auditWalkthrough({effects: 0x81, unreviewed_change: true, traversal_short: true}),
              sheet: S.auditSheet(S.auditWalkthrough({effects: 0x81}), {facility: "Power Plant", department: "Control Room Operations"})};
    }
    case "workorder": {
      const led = S.createLedger();
      const wo = S.createWorkOrder("water", "intake-treatment", 3, 0, led);
      const bad = S.signOffWorkOrder(wo, {signature: "invalid"}, led);
      const afterBad = wo.status;
      const good = S.signOffWorkOrder(wo, {signature: "valid"}, led);
      return {wo, bad, afterBad, good, entries: led.entries};
    }
    case "explain": {
      const out = {};
      for (let code = 0; code <= 14; code++) out["law-" + code] = S.explainRefusal(code);
      for (const k of ["aead-missing", "aead-fail", "sig-missing", "sig-invalid", "replay", "not-enrolled", "quorum", "handover-mismatch", "handover-sig", "link-down", "custom-band", "sol0"]) out[k] = S.explainRefusal(k);
      return out;
    }
    default: throw new Error("unknown fn " + c.fn);
  }
}
const results = req.calls.map(c => {
  try { return {ok: true, value: call(c)}; } catch (e) { return {ok: false, error: String(e && e.message ? e.message : e)}; }
});
process.stdout.write(JSON.stringify(results));
"""


@pytest.fixture(scope="session")
def js(tmp_path_factory):
    d = tmp_path_factory.mktemp("facility_js")
    core = d / "core.js"
    core.write_text(core_script(), encoding="utf-8")
    driver = d / "driver.js"
    driver.write_text(DRIVER, encoding="utf-8")

    def run(calls):
        proc = subprocess.run([NODE, str(driver), str(core)], input=json.dumps({"calls": calls}), capture_output=True, text=True, timeout=120)
        assert proc.returncode == 0, proc.stderr
        return json.loads(proc.stdout)

    return run


def value(js, fn, *args):
    r = js([{"fn": fn, "args": list(args)}])[0]
    assert r["ok"], r
    return r["value"]


@pytest.fixture(scope="session")
def profiles(js):
    return value(js, "profiles")


def all_departments(profiles):
    return [(f, d) for f in profiles for d in f["departments"]]


def test_new_exports_present(js):
    names = value(js, "exports")
    for n in ("FACILITY_PROFILES", "profileDept", "enrolledActs", "createLedger", "ledger", "createReplay", "createAdmissionGate", "admissionCheck",
              "runDrill", "runCascade", "quorumDrill", "allStopWave", "redTeamAttack", "alarmsByBand", "shiftReport",
              "computeTrend", "createHandover", "linkSites", "traineeScore", "createCustomProfile", "auditWalkthrough", "auditSheet",
              "createWorkOrder", "signOffWorkOrder", "explainRefusal", "REFUSAL_EXPLANATIONS"):
        assert n in names, n


def test_page_has_new_panels_and_signature_select():
    text, p = parse_page()
    for rid in ("fac-facility", "fac-department", "fac-needs", "fac-params", "fac-nodes", "fac-scenario", "fac-cascade", "fac-drill-run",
                "fac-cascade-run", "fac-cascade-clock", "fac-drill-result", "env-sig", "env-admit", "env-admit-result",
                "qd-seats", "qd-run", "qd-result", "wave-run", "wave-result", "rt-replay", "rt-forged", "rt-rogue", "rt-result",
                "ledger-list", "replay-prev", "replay-next", "replay-play", "replay-status", "alarms-list", "alarms-refresh",
                "report-print", "report-output", "trend-disturb", "trend-run", "trend-svg", "trend-status",
                "ho-sig", "ho-tamper", "ho-sign", "ho-verify", "ho-result", "link-a", "link-b", "link-drop", "link-run", "link-result",
                "score-response", "score-par", "score-run", "score-result", "custom-name", "custom-band", "custom-act", "custom-add",
                "custom-clear", "custom-result", "custom-list", "audit-change", "audit-unlogged", "audit-traversal", "audit-run",
                "audit-print", "audit-result", "wo-sig", "wo-create", "wo-sign", "wo-result", "explain-select", "explain-run", "explain-out"):
        assert rid in p.ids, rid
    assert "29.5" in text and "524.82" in text
    assert "Simulation only" in text
    assert "modeled simulation step" in text


def test_facilities_and_departments(profiles):
    assert [f["id"] for f in profiles] == ["power", "water", "wastewater"]
    assert sum(len(f["departments"]) for f in profiles) == 17
    for f in profiles:
        assert [d["name"] for d in f["departments"]] == EXPECTED_DEPARTMENTS[f["id"]]
    total_scenarios = sum(len(d["scenarios"]) for _, d in all_departments(profiles))
    assert total_scenarios == 54


def test_department_content_complete(profiles):
    for f, d in all_departments(profiles):
        assert len(d["needs"]) > 20, d["id"]
        assert len(d["parameters"]) >= 4, d["id"]
        for p in d["parameters"]:
            assert p["name"] and p["unit"] and p["range"], (d["id"], p)
        assert len(d["scenarios"]) >= 2, d["id"]
        assert len(d["cascades"]) >= 1, d["id"]
        assert d["trend"]["parameter"] and d["trend"]["unit"], d["id"]


def test_node_maps_band_valid(profiles):
    for f, d in all_departments(profiles):
        acts = [n["act"] for n in d["nodes"]]
        assert len(acts) == len(set(acts)), d["id"]
        for n in d["nodes"]:
            assert 1 <= n["act"] <= 255, (d["id"], n)
            lo, hi = BAND_RANGES[n["band"]]
            assert lo <= n["act"] <= hi, (d["id"], n)
        node_acts = set(acts)
        for sc in d["scenarios"]:
            assert len(sc["steps"]) >= 2
            for st in sc["steps"]:
                assert st["act"] in node_acts, (d["id"], sc["name"])
        for c in d["cascades"]:
            assert len(c["steps"]) >= 3
            delays = [s["delayMs"] for s in c["steps"]]
            assert delays[0] == 0 and all(x >= 0 for x in delays)
            for st in c["steps"]:
                assert st["act"] in node_acts, (d["id"], c["name"])


def test_both_required_truth_table(js):
    rows = value(js, "truth")
    assert len(rows) == 12
    for r in rows:
        want = r["aead"] and r["ok"] and r["sig"] == "valid"
        assert r["admitted"] is want, r
    reason = value(js, "plainReason")
    assert reason.startswith("AEAD not present"), reason
    assert "both-required ruling" in reason


def test_drills_run_for_every_department(js, profiles):
    for f, d in all_departments(profiles):
        r = value(js, "drill", f["id"], d["id"], 0)
        assert r["scenario"] == d["scenarios"][0]["name"]
        assert len(r["steps"]) == len(d["scenarios"][0]["steps"])
        for s in r["steps"]:
            assert s["band"] in BAND_RANGES
            assert isinstance(s["code"], int)


def test_cascade_runs(js, profiles):
    for f, d in all_departments(profiles):
        r = value(js, "cascade", f["id"], d["id"], 0)
        times = [s["atMs"] for s in r["steps"]]
        assert times == sorted(times) and r["totalMs"] == times[-1] and r["totalMs"] > 0


def test_quorum_drill_paths(js):
    ok = value(js, "quorumDrill", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
    assert ok["ok"] is True and ok["code"] == 0 and ok["count"] == 9
    assert ok["compromised_seat"] == 3 and ok["refusing_seat"] == 8
    states = {s["seat"]: s["state"] for s in ok["seat_record"]}
    assert states[3] == "compromised-excluded" and states[8] == "refusing"
    fail = value(js, "quorumDrill", [1, 2, 4])
    assert fail["ok"] is False and fail["code"] == 0x0A


def test_all_stop_wave_covers_every_node(js, profiles):
    for f, d in all_departments(profiles):
        w = value(js, "wave", f["id"], d["id"])
        assert sorted(s["act"] for s in w["stops"]) == sorted(n["act"] for n in d["nodes"])
        assert len(set(s["act"] for s in w["stops"])) == len(d["nodes"])
        assert w["all_stop_ms"] == 29.5 and w["zeroize_ms"] == 524.82
        assert w["illustrative"] is True


def test_red_team_refusals(js):
    replay = value(js, "redteam", "replay")
    forged = value(js, "redteam", "forged")
    rogue = value(js, "redteam", "rogue", {"facility": "power", "department": "control-room"})
    assert replay["refused"] is True and replay["first_admitted"] is True
    assert replay["reason"].startswith("replay:")
    assert forged["refused"] is True and forged["reason"].startswith("ML-DSA-87 verification failed")
    assert rogue["refused"] is True and rogue["reason"] == "source not enrolled"
    assert len({replay["reason"], forged["reason"], rogue["reason"]}) == 3


def test_ledger_replay_and_alarms(js):
    r = value(js, "ledgerRun")
    seqs = [e["seq"] for e in r["entries"]]
    assert seqs == list(range(1, len(seqs) + 1))
    assert r["first"]["seq"] == 1 and r["second"]["seq"] == 2 and r["back"]["seq"] == 1
    assert r["playCount"] == len(seqs)
    assert set(r["alarms"].keys()) == set(BAND_RANGES.keys())
    total_alarms = sum(len(v) for v in r["alarms"].values())
    assert total_alarms >= 2
    report = value(js, "report")
    assert "Alarms by band:" in report and "Ledger entries:" in report


def test_trend_calm_and_disturbed(js, profiles):
    for f, d in all_departments(profiles):
        calm = value(js, "trend", f["id"], d["id"], False)
        storm = value(js, "trend", f["id"], d["id"], True)
        assert len(calm["points"]) == 24 and calm["crossed"] is False, d["id"]
        assert storm["crossed"] is True and 0 <= storm["crossIndex"] < 24, d["id"]


def test_handover_paths(js):
    r = value(js, "handover")
    assert r["okPath"]["ok"] is True
    assert r["badSig"]["ok"] is False and r["badSig"]["explain"] == "handover-sig"
    assert r["badSigEntries"] >= 2
    assert r["mismatch"]["ok"] is False and r["mismatch"]["explain"] == "handover-mismatch"


def test_link_sites_drop_and_clean(js):
    r = value(js, "link")
    dropped = r["dropped"]
    assert dropped["dropped"] is True and dropped["restored"] is True
    down = [s for s in dropped["steps"] if s["status"] == "link-down"]
    assert len(down) == 3
    kinds = [e["summary"] for e in r["linkEntries"] if e["kind"] == "link" and e["band"] == "protection"]
    assert len(kinds) == 2
    clean = r["clean"]
    assert clean["dropped"] is False and all(s["admitted"] for s in clean["steps"])


def test_trainee_scoring(js):
    perfect, low, mid = value(js, "score",
                              {"stepsTotal": 4, "stepsPassed": 4, "refusalsTotal": 0, "responseMs": 1000, "parMs": 30000},
                              {"stepsTotal": 4, "stepsPassed": 0, "refusalsTotal": 2, "refusalsHandled": 0, "responseMs": 90000, "parMs": 30000},
                              {"stepsTotal": 4, "stepsPassed": 4, "refusalsTotal": 0, "responseMs": 5000, "parMs": 30000})
    assert perfect["score"] == 100 and perfect["grade"] == "A"
    assert low["score"] < 50
    assert mid["score"] >= low["score"] and mid["parts"]["response"] >= low["parts"]["response"]


def test_custom_profile_rules(js):
    r = value(js, "custom")
    assert r["added"]["act"] == 40 and r["added"]["band"] == "monitoring"
    assert "Sol 0" in r["errors"]["sol0"]
    assert "band" in r["errors"]["band"]
    assert "already placed" in r["errors"]["dup"]
    assert r["errors"]["name"] != ""
    assert len(r["profile"]["nodes"]) == 1


def test_audit_walkthrough(js):
    r = value(js, "audit")
    assert r["clean"]["verdict"] == "PASS" and r["clean"]["caught"] == 0 and len(r["clean"]["laws"]) == 9
    assert r["dirty"]["verdict"] == "FAIL" and r["dirty"]["caught"] == 3
    caught = {l["law"] for l in r["dirty"]["laws"] if l["result"] == "caught"}
    assert caught == {0, 5, 8}
    assert "Verdict: FAIL" in r["sheet"]


def test_work_order_flow(js):
    r = value(js, "workorder")
    wo = r["wo"]
    assert wo["status"] == "signed-off" or wo["status"] == "open"
    assert wo["item"] and len(wo["isolation"]) == 4 and wo["fault"]
    assert r["bad"]["admitted"] is False and r["afterBad"] == "open"
    assert r["good"]["admitted"] is True and r["good"]["work_order"]["status"] == "signed-off"
    kinds = [e["kind"] for e in r["entries"]]
    assert kinds.count("work-order") >= 3


def test_refusal_explainer_coverage(js):
    r = value(js, "explain")
    for code in range(1, 15):
        x = r["law-" + str(code)]
        assert len(x["plain"]) > 30 and len(x["rule"]) > 0, code
    for k in ("aead-missing", "aead-fail", "sig-missing", "sig-invalid", "replay", "not-enrolled", "quorum", "handover-mismatch", "handover-sig", "link-down", "custom-band", "sol0"):
        assert len(r[k]["plain"]) > 30, k


def test_omega_clean_this_file():
    import ast
    src = Path(__file__).read_text(encoding="utf-8")
    assert src.count(chr(35)) == 0
    assert src.count(chr(36)) == 0
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            assert ast.get_docstring(node, clean=False) is None


SECTOR_NAMES = ["Water", "Sewer", "Trash", "Gas", "Hospital", "Police", "Fire", "Military", "Transport", "Comms", "Housing", "Plants", "Organics", "Rocks", "Atmosphere"]
SEAT_NAMES = ["Ecology 1", "Ecology 2", "Ecology 3", "Engineering 1", "Engineering 2", "Indigenous Steward 1", "Indigenous Steward 2", "Agriculture 1", "Agriculture 2", "Ethics", "At-Large"]

DRIVER2 = r"""
const fs = require("fs");
const vm = require("vm");
const src = fs.readFileSync(process.argv[2], "utf8");
const sandbox = {console, TextEncoder, TextDecoder};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(src, sandbox);
const S = sandbox.SolLatticePhoneSim;
const req = JSON.parse(fs.readFileSync(0, "utf8"));
function call(c) {
  const a = c.args || [];
  switch (c.fn) {
    case "sectors": return S.SECTOR_PROFILES;
    case "sectorActs": { const out = {}; for (const s of S.SECTOR_PROFILES) out[s.id] = S.sectorActs(s.id); return out; }
    case "sectorSubsystem": return S.sectorSubsystem(a[0], a[1]);
    case "board": {
      const board = S.createParameterBoard();
      const led = S.createLedger();
      const inR = S.setParameterValue(board, led, {sector: "water", subsystem: 0, parameter: "Reservoir level"}, 50);
      const afterIn = led.entries.length;
      const outR = S.setParameterValue(board, led, {sector: "water", subsystem: 0, parameter: "Reservoir level"}, 10);
      const facLed = S.createLedger();
      const imp = S.setParameterValue(board, facLed, {facility: "water", department: "disinfection", parameter: "Chlorine residual"}, 0.05);
      S.setPopulation(board, facLed, {sector: "gas"}, 1000);
      const imp2 = S.setParameterValue(board, facLed, {sector: "gas", subsystem: 2, parameter: "District pressure"}, 5);
      return {inR, afterIn, outR, entries: led.entries, imp, imp2, stored: S.getParameterValue(board, {sector: "water", subsystem: 0, parameter: "Reservoir level"})};
    }
    case "cross": {
      const out = [];
      for (const i of [0, 1]) { const led = S.createLedger(); const r = S.runCrossCascade(i, led); out.push({steps: r.steps, entries: led.entries}); }
      return out;
    }
    case "weather": {
      const board = S.createParameterBoard();
      const led = S.createLedger();
      const r = S.runWeatherEvent(a[0], board, led);
      return {effects: r.effects, entries: led.entries};
    }
    case "supplies": {
      const store = S.createSupplyStore();
      const led = S.createLedger();
      const start = S.supplyLevel(store, "water", "Chlorine");
      const c1 = S.consumeSupply(store, led, "water", "Chlorine");
      S.setSupplyLevel(store, led, "water", "Chlorine", 0.5);
      const c2 = S.consumeSupply(store, led, "water", "Chlorine");
      const mv = S.orderResupply(store, led, "water", "Chlorine", 10);
      const st1 = S.advanceResupply(store, led, mv.id).status;
      const st2 = S.advanceResupply(store, led, mv.id).status;
      return {start, c1, c2, status1: st1, status2: st2, level: S.supplyLevel(store, "water", "Chlorine"), entries: led.entries, items: S.SUPPLY_ITEMS.length};
    }
    case "seats": {
      const led = S.createLedger();
      const named = S.quorumDrillNamed([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], led);
      return {names: S.SEAT_NAMES, posts: [12, 13, 14, 15].map(n => S.commandNodeName(n)), none16: S.commandNodeName(16), named, entries: led.entries};
    }
    case "sectorDrill": {
      const a = S.runSectorScenario("fire", 3, 0, S.createLedger());
      const b = S.runSectorScenario("water", 1, 0, S.createLedger());
      return {a, b};
    }
    default: throw new Error("unknown fn " + c.fn);
  }
}
const results = req.calls.map(c => {
  try { return {ok: true, value: call(c)}; } catch (e) { return {ok: false, error: String(e && e.message ? e.message : e)}; }
});
process.stdout.write(JSON.stringify(results));
"""


@pytest.fixture(scope="session")
def js2(tmp_path_factory):
    d = tmp_path_factory.mktemp("sector_js")
    core = d / "core.js"
    core.write_text(core_script(), encoding="utf-8")
    driver = d / "driver2.js"
    driver.write_text(DRIVER2, encoding="utf-8")

    def run(calls):
        proc = subprocess.run([NODE, str(driver), str(core)], input=json.dumps({"calls": calls}), capture_output=True, text=True, timeout=120)
        assert proc.returncode == 0, proc.stderr
        return json.loads(proc.stdout)

    return run


def value2(js2, fn, *args):
    r = js2([{"fn": fn, "args": list(args)}])[0]
    assert r["ok"], r
    return r["value"]


@pytest.fixture(scope="session")
def sectors(js2):
    return value2(js2, "sectors")


def test_fifteen_sectors_exact_names_in_brians_order(sectors):
    assert [s["name"] for s in sectors] == SECTOR_NAMES
    assert [s["id"] for s in sectors] == ["water", "sewer", "trash", "gas", "hospital", "police", "fire", "military", "transport", "comms", "housing", "plants", "organics", "rocks", "atmosphere"]


def test_sector_content_depth(sectors):
    for s in sectors:
        assert len(s["about"]) > 60, s["id"]
        assert len(s["wants"]) > 40, s["id"]
        assert s["population"]["default"] > 0 and s["population"]["unit"], s["id"]
        assert len(s["parameters"]) >= 3, s["id"]
        assert len(s["scenarios"]) >= 2, s["id"]
        assert len(s["subsystems"]) >= 3, s["id"]
        for p in s["parameters"]:
            assert len(p["meaning"]) > 15 and len(p["beyond"]) > 15, (s["id"], p["name"])
            assert p["lo"] is not None or p["hi"] is not None, (s["id"], p["name"])
            assert 1 <= p["act"] <= 255, (s["id"], p["name"])


def test_sector_subsystems_complete(js2, sectors):
    for s in sectors:
        for i, raw in enumerate(s["subsystems"]):
            sub = value2(js2, "sectorSubsystem", s["id"], i)
            assert len(sub["about"]) > 40, (s["id"], raw["name"])
            assert len(sub["nodes"]) >= 4, (s["id"], raw["name"])
            assert len(sub["parameters"]) >= 3, (s["id"], raw["name"])
            assert len(sub["scenarios"]) >= 2, (s["id"], raw["name"])
            for n in sub["nodes"]:
                lo, hi = BAND_RANGES[n["band"]]
                assert lo <= n["act"] <= hi, (s["id"], raw["name"], n)
            for p in sub["parameters"]:
                assert len(p["meaning"]) > 10 and len(p["beyond"]) > 10, (s["id"], raw["name"], p["name"])
                assert p["lo"] is not None or p["hi"] is not None, (s["id"], raw["name"], p["name"])


def test_sector_acts_never_include_sol_zero(js2, sectors):
    acts = value2(js2, "sectorActs")
    for s in sectors:
        assert 0 not in acts[s["id"]], s["id"]
        assert all(1 <= a <= 255 for a in acts[s["id"]]), s["id"]


def test_water_and_sewer_fold_in_facility_profiles(js2, sectors, profiles):
    water = [s for s in sectors if s["id"] == "water"][0]
    refs = {sub["name"]: sub.get("ref") for sub in water["subsystems"]}
    assert refs["Treatment"] == "water/intake-treatment"
    assert refs["Disinfection"] == "water/disinfection"
    resolved = value2(js2, "sectorSubsystem", "water", 1)
    dept = [d for f in profiles if f["id"] == "water" for d in f["departments"] if d["id"] == "intake-treatment"][0]
    assert [n["act"] for n in resolved["nodes"]] == [n["act"] for n in dept["nodes"]]
    sewer = [s for s in sectors if s["id"] == "sewer"][0]
    srefs = {sub["name"]: sub.get("ref") for sub in sewer["subsystems"]}
    assert srefs["Lift stations"] == "wastewater/headworks"
    assert srefs["Effluent"] == "wastewater/effluent"


def test_parameter_board_in_and_out_of_range(js2):
    r = value2(js2, "board")
    assert r["inR"]["inRange"] is True and r["afterIn"] == 0
    assert r["outR"]["inRange"] is False
    alarms = [e for e in r["entries"] if e["kind"] == "parameter" and e["severity"] == "alarm"]
    assert len(alarms) == 1 and alarms[0]["band"] == r["outR"]["band"]
    assert r["stored"] == 10


def test_parameter_impact_and_population_override(js2):
    r = value2(js2, "board")
    assert r["imp"]["impact"]["people"] == 48000
    assert r["imp2"]["impact"]["people"] == 400


def test_cross_sector_cascades_ledger_each_sector(js2):
    runs = value2(js2, "cross")
    first = runs[0]
    assert [s["sectorName"] for s in first["steps"]] == ["Gas", "Hospital", "Comms", "Hospital"]
    for name in ("Gas", "Hospital", "Comms"):
        assert any(e["kind"] == "cross-cascade" and name in e["summary"] for e in first["entries"]), name
    second = runs[1]
    for name in ("Atmosphere", "Transport", "Fire", "Housing"):
        assert any(e["kind"] == "cross-cascade" and name in e["summary"] for e in second["entries"]), name
    for run in runs:
        for s in run["steps"]:
            lo, hi = BAND_RANGES[s["band"]]
            assert lo <= s["act"] <= hi


def test_weather_event_rolls_across_sectors(js2):
    r = value2(js2, "weather", 0)
    assert len(r["effects"]) == 6
    assert all(e["inRange"] is False for e in r["effects"])
    for name in ("Atmosphere", "Sewer", "Water", "Transport", "Fire", "Housing"):
        assert any(e["kind"] == "weather" and name in e["summary"] for e in r["entries"]), name
    heat = value2(js2, "weather", 1)
    assert len(heat["effects"]) == 4
    for name in ("Atmosphere", "Hospital", "Plants", "Water"):
        assert any(e["kind"] == "weather" and name in e["summary"] for e in heat["entries"]), name


def test_supplies_lifecycle_and_transport_resupply(js2):
    r = value2(js2, "supplies")
    assert r["items"] >= 25
    assert r["start"] == 12 and r["c1"]["level"] == 11.2 and r["c1"]["out"] is False
    assert r["c2"]["out"] is True
    assert any(e["kind"] == "supply-out" and e["band"] == "protection" for e in r["entries"])
    assert any(e["kind"] == "resupply" and "Transport movement" in e["summary"] and "ordered" in e["summary"] for e in r["entries"])
    assert r["status1"] == "in transit" and r["status2"] == "delivered" and r["level"] == 10


def test_sector_scenarios_run(js2):
    r = value2(js2, "sectorDrill")
    assert r["a"]["scenario"] == "Chemical spill, unknown substance" and len(r["a"]["steps"]) == 2
    assert r["b"]["scenario"] == "Storm turbidity spike"


def test_command_node_names_and_quorum_seats(js2):
    r = value2(js2, "seats")
    assert r["names"] == SEAT_NAMES
    assert r["posts"] == ["All-Stop Authority", "Ledger Anchor", "Cage Watch", "Succession Watch"]
    assert r["none16"] is None
    named = r["named"]
    assert named["ok"] is True
    assert [s["name"] for s in named["seat_record"]] == SEAT_NAMES
    assert any("Ecology 3" in e["summary"] for e in r["entries"])
    text, p = parse_page()
    for name in SEAT_NAMES + ["All-Stop Authority", "Ledger Anchor", "Cage Watch", "Succession Watch"]:
        assert name in text, name
    assert "no quorum vote" in text
    assert "sec-sector" in p.ids and "sup-scope" in p.ids and "fac-guide" in p.ids


def test_guide_present_and_plain():
    page_text, _ = parse_page()
    for phrase in ("Guide: the lattice in plain words", "Act 0 is Sol", "both-required rule", "Law 7", "How to read the gauges", "Congress USB"):
        assert phrase in page_text, phrase


def test_department_information_depth(profiles):
    for f, d in all_departments(profiles):
        assert len(d["about"]) > 60, d["id"]
        assert len(d["parameters"]) >= 6, d["id"]
        for p in d["parameters"]:
            assert len(p["meaning"]) > 15 and len(p["beyond"]) > 15, (d["id"], p["name"])
            assert p["lo"] is not None or p["hi"] is not None, (d["id"], p["name"])
    fac = {f["id"]: f for f in profiles}
    assert fac["water"]["population"]["default"] == 48000
