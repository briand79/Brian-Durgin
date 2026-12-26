import json
import math
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "q9" / "code"))
sys.path.insert(0, str(ROOT / "q9" / "code" / "q9_phase_fault_correction_2026-12-19"))
sys.path.insert(0, str(ROOT / "plane-omega-prime" / "code" / "omega_q9_phase_advisory_2026-12-19"))

from sol_ai_lattice import SECTORS, SolAILattice
import application_lattice_simulation
import green_team_simulation
from quantum_nine_prime import advisory
from q9_phase_fault import apply_phase_fault, correct_phase_state, dual_syndrome_table, logical_phase_state
from omega_q9_phase_advisory import PHASE_CLEAN, PHASE_UNKNOWN, Proposal, enrolled_system, signed


class SimulationBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.lattice = SolAILattice()
        self.record = self.lattice.tick({name: 1.0 for name in SECTORS})
        self.system = enrolled_system()

    def execute_report(self, report):
        probe = Proposal("simulation boundary", 96)
        advice = self.system.q9.advise_from_report(probe, report)
        proposal = Proposal(probe.name, probe.act, phase_status=advice["phase_status"])
        result = self.system.execute(proposal, signed(self.system, 96, proposal, 1))
        return advice, result

    def test_q9_phase_results_require_an_explicit_interface(self):
        units, _ = logical_phase_state((1, 2, 3, 4))
        single = apply_phase_fault(units, 0, 1)
        double = apply_phase_fault(single, 4, 1)
        table = dual_syndrome_table()
        statuses = [correct_phase_state(state, table)[1] for state in (units, single, double)]
        self.assertEqual(statuses, ["CLEAN", "CORRECTED_SINGLE_PHASE", "DETECTED_UNCORRECTABLE"])

        for status in statuses:
            with self.subTest(status=status):
                advice, result = self.execute_report({"status": status})
                self.assertEqual(advice["phase_status"], PHASE_UNKNOWN)
                self.assertTrue(advice["blocks_execution"])
                self.assertFalse(advice["authority"])
                self.assertFalse(result.allowed)
                self.assertTrue(any("fail closed" in reason for reason in result.reasons))
        self.assertEqual(self.system.executed, [])

    def test_lattice_and_q9_advisories_are_not_phase_reports(self):
        q9_report = advisory([1.0] * 9)
        self.assertTrue(q9_report["advisory_only"])
        self.assertFalse(q9_report["physical_chip"])
        self.assertEqual(self.record["all_stop_request"], 0)
        self.assertEqual(
            self.lattice.proposal_gate(
                self.record, votes=7, operator_chip_present=True,
                operator_approved=True, signature_valid=True,
            ),
            "OPERATOR_APPROVED_EXECUTION_PERMITTED",
        )
        for report in (self.record, q9_report):
            with self.subTest(report=report):
                advice, result = self.execute_report(report)
                self.assertEqual(advice["phase_status"], PHASE_UNKNOWN)
                self.assertFalse(result.allowed)
        self.assertEqual(self.system.executed, [])

    def test_explicit_plane_phase_report_is_accepted_by_the_harness(self):
        advice, result = self.execute_report({"status": PHASE_CLEAN})
        self.assertEqual(advice["phase_status"], PHASE_CLEAN)
        self.assertFalse(advice["authority"])
        self.assertTrue(result.allowed)
        self.assertFalse(self.system.executed[0]["q9_authority"])
        self.assertEqual(self.record["all_stop_request"], 0)

    def test_application_scenarios_are_independent_and_simulation_only(self):
        names = tuple(application_lattice_simulation.SCENARIOS)
        report = application_lattice_simulation.build_report(names)
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["live_status_available"])
        self.assertFalse(report["control_available"])
        self.assertEqual(len(report["scenarios"]), 5)
        for scenario in report["scenarios"]:
            with self.subTest(scenario=scenario["scenario"]):
                timeline = scenario["timeline"]
                self.assertEqual([frame["tick"] for frame in timeline], [1, 2, 3, 4])
                self.assertEqual([frame["simulation_state"] for frame in timeline],
                                 ["HOLD", "HOLD", "HOLD", "IDLE"])
                self.assertEqual([frame["remaining_calm_ticks"] for frame in timeline],
                                 [3, 2, 1, 0])
                self.assertTrue(all(not frame["data_quality_fault"] for frame in timeline))
                self.assertEqual(timeline[0]["input"][scenario["stress_sector"]], 2.0)
                self.assertEqual(timeline[-1]["input"], {name: 1.0 for name in SECTORS})
        energy, research = report["scenarios"][0], report["scenarios"][3]
        self.assertGreater(energy["timeline"][0]["modeled_cascades"]["electric_to_water"], 0)
        self.assertGreater(research["timeline"][0]["modeled_cascades"]["rocks_to_organics"], 0)

    def test_application_scenario_cli_exports_without_overwriting(self):
        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "report.json"
            command = [sys.executable, program, "--scenario", "it-networks",
                       "--output", str(destination)]
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report, json.loads(destination.read_text(encoding="utf-8")))
            self.assertEqual([item["scenario"] for item in report["scenarios"]], ["it-networks"])
            original = destination.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertEqual(repeated.stdout, "")
            self.assertIn("Could not save simulation report", repeated.stderr)
            self.assertEqual(destination.read_bytes(), original)
            invalid = subprocess.run([sys.executable, program, "--scenario", "live"],
                                     capture_output=True, text=True, timeout=30)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertEqual(invalid.stdout, "")

    def test_application_scenario_custom_value_and_recovery(self):
        baseline = application_lattice_simulation.simulate_scenario("energy-water", 1.0)
        self.assertEqual(baseline["simulated_value"], 1.0)
        self.assertEqual([frame["simulation_state"] for frame in baseline["timeline"]],
                         ["IDLE", "IDLE"])
        reduced = application_lattice_simulation.simulate_scenario("energy-water", 0.0)
        self.assertEqual([frame["simulation_state"] for frame in reduced["timeline"]],
                         ["IDLE", "HOLD", "HOLD", "HOLD", "IDLE"])
        self.assertEqual(reduced["timeline"][-1]["remaining_calm_ticks"], 0)
        with self.assertRaises(ValueError):
            application_lattice_simulation.simulate_scenario("energy-water", True)

    def test_application_json_overviews_cover_hold_and_recovery(self):
        baseline = application_lattice_simulation.simulate_scenario("energy-water", 1)
        self.assertEqual(baseline["overview"], {
            "simulated_ticks": 2, "hold_ticks": 0, "first_hold_tick": None,
            "final_simulation_state": "IDLE", "final_team_display_label": "Green Team",
        })
        recovery = application_lattice_simulation.simulate_scenario("energy-water", 0)
        self.assertEqual(recovery["overview"], {
            "simulated_ticks": 5, "hold_ticks": 3, "first_hold_tick": 2,
            "final_simulation_state": "IDLE", "final_team_display_label": "Green Team",
        })
        sequence = application_lattice_simulation.simulate_sequence("energy-water", [2, 1])
        self.assertEqual(sequence["overview"], {
            "simulated_ticks": 2, "hold_ticks": 2, "first_hold_tick": 1,
            "final_simulation_state": "HOLD", "final_team_display_label": "Red Team",
        })
        comparison = application_lattice_simulation.build_custom_frames_comparison([
            ("neutral", [{}]), ("hold", [{"gas": 2}, {}]),
        ])
        self.assertIsNone(comparison["runs"][0]["scenarios"][0]["overview"]["first_hold_tick"])
        self.assertEqual(comparison["runs"][1]["scenarios"][0]["overview"], sequence["overview"])
        single = application_lattice_simulation.build_custom_frames_report([{"electric": 2}, {}])
        self.assertEqual(single["scenarios"][0]["overview"], sequence["overview"])

    def test_application_cli_rejects_bad_values_before_creating_output(self):
        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            for value in ("nan", "inf", "-1", "100001", "invalid"):
                with self.subTest(value=value):
                    result = subprocess.run(
                        [sys.executable, program, "--value", value, "--output", str(path)],
                        capture_output=True, text=True, timeout=30,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, "")
                    self.assertFalse(path.exists())
            result = subprocess.run(
                [sys.executable, program, "--scenario", "it-networks", "--value", "1.0"],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["scenarios"][0]["simulated_value"], 1.0)

    def test_application_sequence_preserves_explicit_ticks_and_latched_hold(self):
        result = application_lattice_simulation.simulate_sequence(
            "energy-water", [2, 2, 1, 1, 1]
        )
        self.assertEqual(result["simulated_values"], [2.0, 2.0, 1.0, 1.0, 1.0])
        self.assertEqual([frame["simulation_state"] for frame in result["timeline"]],
                         ["HOLD", "HOLD", "HOLD", "HOLD", "IDLE"])
        self.assertEqual([frame["remaining_calm_ticks"] for frame in result["timeline"]],
                         [3, 3, 2, 1, 0])
        held = application_lattice_simulation.simulate_sequence("energy-water", [2, 1])
        self.assertEqual(len(held["timeline"]), 2)
        self.assertEqual(held["timeline"][-1]["simulation_state"], "HOLD")
        for values in ([], [1, float("nan")], [True], [-1], [100001]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    application_lattice_simulation.simulate_sequence("energy-water", values)

    def test_application_sequence_html_cli_is_offline_and_does_not_add_ticks(self):
        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sequence.html"
            command = [sys.executable, program, "--scenario", "energy-water",
                       "--sequence", "2", "1", "--html-output", str(path)]
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["type"], "application_lattice_sequence")
            self.assertEqual(report["simulated_values"], [2.0, 1.0])
            self.assertFalse(report["live_status_available"])
            self.assertFalse(report["control_available"])
            page = path.read_text(encoding="utf-8")
            self.assertIn("<title>Application lattice simulation sequence</title>", page)
            self.assertIn("Sequence: 2.0, 1.0", page)
            self.assertIn("No extra recovery ticks are added", page)
            self.assertIn("Final simulated lattice state: HOLD / Red Team label", page)
            self.assertIn("Simulated HOLD ticks: 2 of 2", page)
            self.assertNotIn("Tick 3:", page)
            self.assertNotIn("<script", page)
            self.assertIn("default-src 'none'", page)
            original = path.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertEqual(repeated.stdout, "")
            self.assertEqual(path.read_bytes(), original)
            invalid_path = Path(directory) / "invalid.html"
            invalid = subprocess.run(
                [sys.executable, program, "--sequence", "1", "nan",
                 "--html-output", str(invalid_path)], capture_output=True, text=True, timeout=30,
            )
            self.assertNotEqual(invalid.returncode, 0)
            self.assertEqual(invalid.stdout, "")
            self.assertFalse(invalid_path.exists())

    def test_application_custom_frames_support_multiple_sectors(self):
        report = application_lattice_simulation.build_custom_frames_report(
            [{"electric": 2, "gas": 2}, {}, {}, {}]
        )
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["live_status_available"])
        self.assertFalse(report["control_available"])
        timeline = report["scenarios"][0]["timeline"]
        self.assertEqual([frame["simulation_state"] for frame in timeline],
                         ["HOLD", "HOLD", "HOLD", "IDLE"])
        self.assertEqual(timeline[0]["input"]["electric"], 2.0)
        self.assertEqual(timeline[0]["input"]["gas"], 2.0)
        self.assertEqual(timeline[0]["input"]["water"], 1.0)
        self.assertGreater(timeline[0]["modeled_cascades"]["electric_to_water"], 0)
        self.assertGreater(timeline[0]["modeled_cascades"]["gas_to_housing"], 0)
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("electric: 2.0; gas: 2.0", page)
        self.assertIn("all sectors neutral (1.0)", page)
        self.assertIn("No extra recovery ticks are added", page)
        self.assertIn("Final simulated lattice state: IDLE / Green Team label", page)

    def test_application_custom_frames_accept_range_boundaries(self):
        timeline = application_lattice_simulation.build_custom_frames_report(
            [{"electric": value} for value in (0, 1, 2, 100000)]
        )["scenarios"][0]["timeline"]
        self.assertEqual([frame["input"]["electric"] for frame in timeline],
                         [0.0, 1.0, 2.0, 100000.0])
        self.assertEqual(timeline[1]["simulation_state"], "HOLD")
        self.assertFalse(any(frame["data_quality_fault"] for frame in timeline))

    def test_application_custom_frames_report_spike_above_input_limit(self):
        report = application_lattice_simulation.build_custom_frames_report([
            {"electric": 1000, "water": 99999},
            {"electric": 999, "water": 100000},
        ])
        second = report["scenarios"][0]["timeline"][1]
        self.assertIn("A rapid increase was detected in water.", second["last_hold_triggers"])
        self.assertIn("A rapid increase was detected in water.", second["release_blockers"])
        self.assertFalse(second["data_quality_fault"])
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("A rapid increase was detected in water.", page)

    def test_application_tick_metrics_match_model_and_render_for_sequences(self):
        report = application_lattice_simulation.build_sequence_report(
            ("energy-water",), [0, 1]
        )
        timeline = report["scenarios"][0]["timeline"]
        model = SolAILattice()
        for item, value in zip(timeline, (0, 1)):
            record = model.tick({"electric": value})
            self.assertEqual(item["modeled_peak"], record["peak"])
            self.assertEqual(item["modeled_composite"], record["composite"])
            self.assertEqual(item["rapid_increase_detected"], bool(record["spike"]))
        self.assertFalse(timeline[0]["rapid_increase_detected"])
        self.assertTrue(timeline[1]["rapid_increase_detected"])
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("Simulated inputs: electric: 0.0", page)
        self.assertIn("Simulated inputs: all sectors neutral (1.0)", page)
        self.assertIn("Modeled peak: 1; composite: 1; rapid increase: yes", page)
        self.assertIn("not a live alert or measurement", page)

    @unittest.skipUnless(shutil.which("node"), "JavaScript runtime not available")
    def test_phone_simulator_matches_python_model(self):
        page = (ROOT / "phone_simulator.html").read_text(encoding="utf-8")
        self.assertIn("connect-src 'none'", page)
        self.assertNotIn("<script src=", page)
        self.assertEqual(page.count("<script>"), 1)
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        neutral = {name: 1.0 for name in SECTORS}
        cases = []
        for sector in SECTORS:
            for value in (0, 0.05, 0.75, 1, 1.15, 1.35, 1.75, 2, 100000):
                cases.append({"input": dict(neutral, **{sector: value}), "recover": True})
            for value in (1.15, 1.35, 1.75, 1.8):
                for adjacent in (math.nextafter(value, 0), math.nextafter(value, math.inf)):
                    cases.append({"input": dict(neutral, **{sector: adjacent}), "recover": True})
        cases.extend([
            {"input": dict(neutral, electric=1000, water=99999), "recover": False},
            {"input": dict(neutral, rocks=2, organics=2, plants=2), "recover": True},
            {"input": {name: 1.35 for name in SECTORS}, "recover": False},
            {"input": {name: 100000 for name in SECTORS}, "recover": True},
        ])
        generator = random.Random(20261226)
        for _ in range(60):
            frame = dict(neutral)
            for sector in generator.sample(SECTORS, 4):
                frame[sector] = generator.uniform(0, 3)
            cases.append({"input": frame, "recover": bool(generator.getrandbits(1))})
        runner = """
const vm = require("node:vm");
const input = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
vm.runInThisContext(input.script);
const {simulate, fourStage} = globalThis.solPhoneSimulator;
const results = input.cases.map(item => simulate(item.input, item.recover));
const stages = input.stageCases.map(item => fourStage(item.input, item.votes));
const rejected = input.invalid.map(item => {
  try { simulate(item.input, item.recover); return false; }
  catch (error) { return error instanceof Error; }
});
const rejectedVotes = input.invalidVotes.map(votes => {
  try { fourStage(input.neutral, votes); return false; }
  catch (error) { return error instanceof Error; }
});
process.stdout.write(JSON.stringify({results, stages, rejected, rejectedVotes}));
"""
        invalid = [
            {"input": dict(neutral, electric=value), "recover": True}
            for value in (-1, 100001, True, None, "1")
        ] + [
            {"input": {}, "recover": True},
            {"input": dict(neutral, unknown=1), "recover": True},
            {"input": neutral, "recover": "yes"},
        ]
        stage_cases = [
            {"input": dict(neutral, electric=value), "votes": votes}
            for value in (0, 1, 2)
            for votes in (0, 6, 7, 11)
        ]
        result = subprocess.run(
            [shutil.which("node"), "-e", runner],
            input=json.dumps({
                "script": script, "cases": cases, "invalid": invalid,
                "neutral": neutral, "stageCases": stage_cases,
                "invalidVotes": [-1, 12, 2.5, True, None, "7"],
            }),
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertTrue(all(output["rejected"]))
        self.assertTrue(all(output["rejectedVotes"]))
        for case, actual in zip(cases, output["results"]):
            with self.subTest(case=case):
                expected = application_lattice_simulation.build_custom_frames_report(
                    [case["input"]], recover=case["recover"]
                )["scenarios"][0]["timeline"]
                self.assertEqual(len(actual), len(expected))
                for browser_tick, python_tick in zip(actual, expected):
                    self.assertEqual(browser_tick["state"], python_tick["simulation_state"])
                    self.assertEqual(browser_tick["spike"], python_tick["rapid_increase_detected"])
                    self.assertEqual(browser_tick["reasons"], python_tick["last_hold_triggers"])
                    self.assertEqual(browser_tick["blockers"], python_tick["release_blockers"])
                    self.assertEqual(browser_tick["remaining"], python_tick["remaining_calm_ticks"])
                    self.assertEqual(browser_tick["source"], python_tick.get("input_origin", "supplied"))
                    self.assertAlmostEqual(browser_tick["peak"], python_tick["modeled_peak"], delta=1e-10)
                    self.assertAlmostEqual(browser_tick["composite"], python_tick["modeled_composite"], delta=1e-10)
                    for name, value in python_tick["modeled_cascades"].items():
                        self.assertAlmostEqual(browser_tick["cascades"][name], value, delta=1e-10)
        for case, process in zip(stage_cases, output["stages"]):
            with self.subTest(stage_case=case):
                supplied = application_lattice_simulation.build_custom_frames_report(
                    [case["input"]], recover=True
                )["scenarios"][0]["timeline"]
                self.assertEqual(process["inspected"]["state"], supplied[0]["simulation_state"])
                self.assertEqual(process["comparison"]["state"], "IDLE")
                self.assertEqual(process["comparison"]["peak"], 1)
                self.assertEqual(process["votes"], case["votes"])
                self.assertEqual(process["thresholdMet"], case["votes"] >= 7)
                self.assertEqual(process["changed"],
                                 [name for name in SECTORS if case["input"][name] != 1])
                expected_recovery = supplied[1:] if case["votes"] >= 7 else []
                self.assertEqual([item["state"] for item in process["recovery"]],
                                 [item["simulation_state"] for item in expected_recovery])
                self.assertEqual([item["remaining"] for item in process["recovery"]],
                                 [item["remaining_calm_ticks"] for item in expected_recovery])

    @unittest.skipUnless(shutil.which("node"), "JavaScript runtime not available")
    def test_phone_simulator_scenario_links_round_trip_and_validate(self):
        page = (ROOT / "phone_simulator.html").read_text(encoding="utf-8")
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        runner = """
const assert = require("node:assert/strict");
const vm = require("node:vm");
const script = require("node:fs").readFileSync(0, "utf8");
vm.runInThisContext(script);
const api = globalThis.solPhoneSimulator;
const scenario = {
  format: "sol-lattice-scenario", version: 1,
  sectors: Object.fromEntries(api.sectors.map(name => [name, name === "electric" ? 0 : 1])),
  votes: 7, recover: false
};
const link = api.createScenarioLink("https://briand79.github.io/Brian-Durgin/?mode=test#old", scenario);
assert.equal(link.split("#", 1)[0], "https://briand79.github.io/Brian-Durgin/?mode=test");
assert.deepEqual(api.parseScenarioFragment(new URL(link).hash), scenario);
assert.equal(api.parseScenarioFragment("#other=value"), null);
assert.throws(() => api.createScenarioLink("file:///phone_simulator.html", scenario),
  /hosted simulator/);
const invalid = {...scenario, sectors: {...scenario.sectors, electric: 100001}};
assert.throws(() => api.parseScenarioFragment("#scenario=" + encodeURIComponent(JSON.stringify(invalid))),
  /Invalid or unsupported scenario/);
process.stdout.write("scenario link checks passed");
"""
        result = subprocess.run(
            [shutil.which("node"), "-e", runner], input=script,
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "scenario link checks passed")

    @unittest.skipUnless(shutil.which("node"), "JavaScript runtime not available")
    def test_sector_comparison_matches_independent_python_runs(self):
        page = (ROOT / "phone_simulator.html").read_text(encoding="utf-8")
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        comparisons = [
            {"format": "sol-lattice-comparison", "version": 1, "recover": recovery,
             "cases": [{"sector": sector, "value": value}, {"sector": "water", "value": 1}]}
            for sector in SECTORS for value in (0, 1, 2, 100000) for recovery in (False, True)
        ]
        runner = """
const vm = require("node:vm"), fs = require("node:fs"), assert = require("node:assert/strict");
const data = JSON.parse(fs.readFileSync(0, "utf8"));
vm.runInThisContext(data.script);
const api = globalThis.solPhoneSimulator;
const valid = data.comparisons[0];
for (const bad of [null, {}, {...valid, cases: []}, {...valid, recover: "yes"},
  {...valid, cases: [{sector: "unknown", value: 2}, valid.cases[1]]},
  {...valid, cases: [{sector: "electric", value: -1}, valid.cases[1]]},
  {...valid, cases: [{sector: "electric", value: true}, valid.cases[1]]},
  {...valid, cases: [{sector: "electric", value: Infinity}, valid.cases[1]]}])
  assert.throws(() => api.compareSectors(bad));
process.stdout.write(JSON.stringify(data.comparisons.map(api.compareSectors)));
"""
        result = subprocess.run(
            [shutil.which("node"), "-e", runner],
            input=json.dumps({"script": script, "comparisons": comparisons}),
            capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        for comparison, actual in zip(comparisons, json.loads(result.stdout)):
            for inputs, case in zip(comparison["cases"], actual):
                with self.subTest(inputs=inputs, recover=comparison["recover"]):
                    frame = {name: inputs["value"] if name == inputs["sector"] else 1 for name in SECTORS}
                    expected = application_lattice_simulation.build_custom_frames_report(
                        [frame], recover=comparison["recover"])["scenarios"][0]["timeline"]
                    self.assertEqual([tick["state"] for tick in case["timeline"]],
                                     [tick["simulation_state"] for tick in expected])
                    self.assertEqual(case["timeline"][0]["input"], frame)
                    for browser_tick, python_tick in zip(case["timeline"], expected):
                        self.assertAlmostEqual(browser_tick["peak"], python_tick["modeled_peak"], delta=1e-10)
                        self.assertAlmostEqual(browser_tick["composite"], python_tick["modeled_composite"], delta=1e-10)
                        self.assertEqual(browser_tick["reasons"], python_tick["last_hold_triggers"])

    @unittest.skipUnless(shutil.which("node"), "JavaScript runtime not available")
    def test_phone_simulator_saves_and_shares_current_results_only(self):
        page = (ROOT / "phone_simulator.html").read_text(encoding="utf-8")
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        runner = """
const assert = require("node:assert/strict");
const vm = require("node:vm");
const script = require("node:fs").readFileSync(0, "utf8");
let captured, downloaded;
const storedScenarios = new Map();
class Element {
  constructor(tag) {
    this.tag = tag; this.children = []; this.listeners = {}; this._text = "";
    this.value = ""; this.disabled = false; this.checked = false;
  }
  set textContent(value) { this._text = String(value); this.children = []; }
  get textContent() { return this._text + this.children.map(child => child.textContent).join(""); }
  get valueAsNumber() { return this.value === "" ? NaN : Number(this.value); }
  appendChild(child) { this.children.push(child); return child; }
  replaceChildren() { this.children = []; this._text = ""; }
  addEventListener(type, handler) { this.listeners[type] = handler; }
  dispatch(type) { if (this.listeners[type]) return this.listeners[type](); }
  click() {
    if (this.disabled) return;
    if (this.tag === "a") downloaded = {name: this.download, href: this.href};
    else return this.dispatch("click");
  }
  remove() {}
  focus() {}
  select() { this.selected = true; }
  querySelectorAll() {
    const found = [];
    function visit(node) {
      for (const child of node.children) {
        if (child.tag === "h3" || child.tag === "p") found.push(child);
        visit(child);
      }
    }
    visit(this);
    return found;
  }
}
const ids = {};
for (const name of ["fields", "error", "results", "stages", "votes", "recover",
                    "copy-results", "save", "share", "save-status", "report-preview", "report-text",
                    "run", "neutral", "save-scenario", "load-scenario", "example", "load-example",
                    "compare-examples", "save-example-comparison", "comparison-status",
                    "example-comparison", "scenario-status", "remember-scenario",
                    "forget-scenario", "share-scenario", "scenario-link-status",
                    "scenario-link-preview", "scenario-link-text",
                    "individual-sectors", "individual-input-status", "individual-results",
                    "individual-status", "individual-preview", "individual-report",
                    "individual-link-preview", "individual-link-text", "individual-copy",
                    "individual-share", "individual-save", "individual-link",
                    "pair-fields", "pair-recover", "pair-results", "pair-status",
                    "pair-storage-status", "pair-preview", "pair-report", "pair-copy",
                    "pair-share", "pair-save", "pair-link", "pair-link-preview",
                    "pair-link-text", "pair-run"]) ids[name] = new Element("div");
ids["pair-recover"].checked = true;
ids["pair-copy"].disabled = true;
ids["pair-share"].disabled = true;
ids["pair-save"].disabled = true;
ids.votes.value = "0";
ids.recover.checked = true;
ids["remember-scenario"].checked = true;
ids["copy-results"].disabled = true;
ids.save.disabled = true;
ids.share.disabled = true;
ids["save-example-comparison"].disabled = true;
ids["report-preview"].hidden = true;
ids["scenario-link-preview"].hidden = true;
Object.defineProperty(globalThis, "navigator", {value: {}, configurable: true});
globalThis.document = {
  body: new Element("body"),
  getElementById: name => ids[name],
  createElement: tag => new Element(tag)
};
const linkedScenario = {
  format: "sol-lattice-scenario", version: 1,
  sectors: Object.fromEntries([
    "electric", "water", "sewer", "trash", "gas", "hospitals", "police", "fire",
    "military", "transport_comms", "housing", "plants", "organics", "rocks", "atmosphere"
  ].map(name => [name, 1])),
  votes: 0, recover: true
};
const linkedHash = "#scenario=" + encodeURIComponent(JSON.stringify(linkedScenario));
storedScenarios.set("sol-lattice-offline-scenario-v1", JSON.stringify({
  ...linkedScenario, sectors: {...linkedScenario.sectors, electric: 99}, votes: 11, recover: false
}));
storedScenarios.set("sol-lattice-individual-inputs-v1", JSON.stringify({
  ...linkedScenario.sectors, water: 3
}));
globalThis.location = {
  protocol: "https:", href: "https://briand79.github.io/Brian-Durgin/" + linkedHash,
  hash: linkedHash
};
globalThis.URL = {
  createObjectURL(blob) { captured = blob; return "blob:test"; },
  revokeObjectURL() {}
};
globalThis.localStorage = {
  getItem(key) { return storedScenarios.get(key) || null; },
  setItem(key, value) { storedScenarios.set(key, value); },
  removeItem(key) { storedScenarios.delete(key); }
};
globalThis.setTimeout = () => 1;
vm.runInThisContext(script);
(async () => {
  const electric = ids.fields.children[0].children[0];
  assert.equal(ids["individual-sectors"].children.length, 15);
  const electricSector = ids["individual-sectors"].children[0];
  const sectorNumber = electricSector.children[1].children[0];
  const sectorSlider = electricSector.children[2].children[0];
  const sectorRun = electricSector.children[3];
  assert.equal(ids["individual-sectors"].children[1].children[1].children[0].value, "3");
  sectorSlider.value = "2";
  sectorSlider.dispatch("input");
  assert.equal(sectorNumber.value, "2");
  sectorRun.click();
  assert.match(ids["individual-results"].textContent, /Electric simulated at 2/);
  assert.match(ids["individual-results"].textContent, /Tick 1 \\(supplied\\): HOLD/);
  assert.equal(ids["individual-copy"].disabled, false);
  assert.equal(electric.value, "1");
  assert.equal(JSON.parse(localStorage.getItem("sol-lattice-individual-inputs-v1")).electric, 2);
  for (const [index, group] of ids["individual-sectors"].children.entries()) {
    const slider = group.children[2].children[0];
    slider.value = "2";
    slider.dispatch("input");
    group.children[3].click();
    const name = globalThis.solPhoneSimulator.sectors[index];
    const frame = Object.fromEntries(globalThis.solPhoneSimulator.sectors.map(
      sector => [sector, sector === name ? 2 : 1]));
    const expected = globalThis.solPhoneSimulator.simulate(frame, true)[0].state;
    assert.match(ids["individual-results"].textContent,
      new RegExp("Tick 1 \\\\(supplied\\\\): " + expected));
    assert.match(group.children[4].textContent, new RegExp("initial " + expected));
    assert.equal(electric.value, "1");
  }
  assert.match(electricSector.children[4].textContent, /initial HOLD/);
  sectorRun.click();
  let sectorCopied;
  navigator.clipboard = {writeText: async value => { sectorCopied = value; }};
  await ids["individual-copy"].click();
  assert.match(sectorCopied, /Individual sector simulation/);
  let sectorLink;
  navigator.share = async data => { sectorLink = data.url; };
  await ids["individual-link"].click();
  const linkedSector = JSON.parse(decodeURIComponent(sectorLink.split("#scenario=")[1]));
  assert.equal(linkedSector.sectors.electric, 2);
  assert.equal(linkedSector.sectors.water, 1);
  navigator.share = undefined;
  sectorNumber.value = "42";
  sectorNumber.dispatch("input");
  assert.equal(sectorSlider.value, "10");
  assert.equal(ids["individual-copy"].disabled, true);
  sectorNumber.value = "-1";
  sectorNumber.dispatch("input");
  sectorRun.click();
  assert.match(ids["individual-status"].textContent, /finite value/);
  assert.equal(JSON.parse(localStorage.getItem("sol-lattice-individual-inputs-v1")).electric, 42);
  navigator.clipboard = undefined;
  const pairA = ids["pair-fields"].children[0];
  const pairB = ids["pair-fields"].children[1];
  const pairValueA = pairA.children[2].children[0];
  const pairSliderA = pairA.children[3].children[0];
  const pairValueB = pairB.children[2].children[0];
  const beforeCombined = electric.value;
  ids["pair-run"].click();
  assert.match(ids["pair-report"].value, /Side-by-side sector comparison/);
  assert.ok(ids["pair-report"].value.includes("Initial state | HOLD | IDLE"));
  assert.equal(electric.value, beforeCombined);
  let pairCopied, pairShared;
  navigator.clipboard = {writeText: async value => { pairCopied = value; }};
  await ids["pair-copy"].click();
  assert.equal(pairCopied, ids["pair-report"].value);
  navigator.share = async value => { pairShared = value; };
  await ids["pair-share"].click();
  assert.equal(pairShared.text, pairCopied);
  await ids["pair-link"].click();
  const pairData = JSON.parse(decodeURIComponent(pairShared.url.split("#comparison=")[1]));
  assert.equal(pairData.cases[0].value, 2);
  assert.equal(pairData.cases[1].value, 1);
  pairSliderA.value = "1";
  pairSliderA.dispatch("input");
  assert.equal(pairValueA.value, "1");
  assert.equal(ids["pair-copy"].disabled, true);
  assert.equal(ids["pair-report"].value, "");
  ids["pair-run"].click();
  assert.ok(ids["pair-report"].value.includes("Initial state | IDLE | IDLE"));
  pairValueA.value = "42";
  pairValueA.dispatch("input");
  assert.equal(pairSliderA.value, "10");
  assert.equal(pairValueA.value, "42");
  const storedPair = localStorage.getItem("sol-lattice-comparison-v1");
  pairValueB.value = "-1";
  pairValueB.dispatch("input");
  assert.equal(localStorage.getItem("sol-lattice-comparison-v1"), storedPair);
  ids["pair-run"].click();
  assert.match(ids["pair-status"].textContent, /Invalid or unsupported comparison/);
  assert.equal(ids["pair-copy"].disabled, true);
  pairValueB.value = "1";
  pairValueB.dispatch("input");
  ids["pair-recover"].checked = false;
  ids["pair-recover"].dispatch("change");
  ids["pair-run"].click();
  assert.ok(ids["pair-report"].value.includes("Neutral recovery: disabled"));
  assert.ok(!ids["pair-report"].value.includes("Tick 2"));
  navigator.share = undefined;
  navigator.clipboard = undefined;
  await ids["pair-copy"].click();
  assert.equal(ids["pair-preview"].open, true);
  assert.match(ids["pair-status"].textContent, /Clipboard unavailable/);
  let finishPairShare;
  navigator.share = () => new Promise(resolve => { finishPairShare = resolve; });
  const pendingPairShare = ids["pair-share"].click();
  pairSliderA.value = "2";
  pairSliderA.dispatch("input");
  const pairStatus = ids["pair-status"].textContent;
  finishPairShare();
  await pendingPairShare;
  assert.equal(ids["pair-status"].textContent, pairStatus);
  navigator.share = undefined;
  assert.equal(electric.value, "1");
  assert.equal(ids.votes.value, "0");
  assert.match(ids["scenario-status"].textContent, /Shared-link scenario loaded/);
  assert.deepEqual(JSON.parse(localStorage.getItem("sol-lattice-offline-scenario-v1")), linkedScenario);
  assert.equal(ids.save.disabled, true);
  assert.equal(ids["copy-results"].disabled, true);
  assert.equal(ids.share.disabled, true);
  assert.equal(ids["report-preview"].hidden, true);
  ids.save.click();
  assert.equal(downloaded, undefined);
  electric.value = "0";
  electric.dispatch("input");
  ids.votes.value = "7";
  ids.votes.dispatch("input");
  let remembered = JSON.parse(localStorage.getItem("sol-lattice-offline-scenario-v1"));
  assert.equal(remembered.sectors.electric, 0);
  assert.equal(remembered.votes, 7);
  assert.equal(remembered.recover, true);
  ids.run.click();
  assert.equal(ids["copy-results"].disabled, false);
  assert.equal(ids.save.disabled, false);
  await ids["copy-results"].click();
  assert.equal(ids["report-preview"].open, true);
  assert.equal(ids["report-text"].selected, true);
  assert.match(ids["save-status"].textContent, /Clipboard access is unavailable/);
  let copiedReport;
  navigator.clipboard = {writeText: async text => { copiedReport = text; }};
  await ids["copy-results"].click();
  assert.equal(copiedReport, ids["report-text"].value);
  assert.match(ids["save-status"].textContent, /copied to your clipboard/);
  navigator.clipboard = {writeText: async () => { throw new Error("clipboard blocked"); }};
  await ids["copy-results"].click();
  assert.match(ids["save-status"].textContent, /Could not copy the report:.*clipboard blocked/);
  navigator.clipboard = undefined;
  ids.save.click();
  assert.deepEqual(downloaded, {name: "sol-lattice-simulation.txt", href: "blob:test"});
  assert.equal(captured.type, "text/plain;charset=utf-8");
  const report = await captured.text();
  assert.match(ids["save-status"].textContent, /browser was asked/i);
  assert.equal(ids["report-text"].value, report);
  assert.equal(ids["report-preview"].hidden, false);
  await ids.share.click();
  assert.equal(ids["report-preview"].open, true);
  assert.match(ids["save-status"].textContent, /sharing is unavailable/i);
  let shared;
  navigator.share = async data => { shared = data; };
  await ids.share.click();
  assert.deepEqual(shared, {title: "Sol AI Lattice simulation report", text: report});
  assert.match(ids["save-status"].textContent, /handed to your device/i);
  navigator.share = async () => { const error = new Error("cancelled"); error.name = "AbortError"; throw error; };
  await ids.share.click();
  assert.match(ids["save-status"].textContent, /cancelled or unavailable/i);
  navigator.share = async () => { throw new Error("share failed"); };
  await ids.share.click();
  assert.match(ids["save-status"].textContent, /Could not open sharing:.*share failed/);
  let finishShare;
  navigator.share = () => new Promise(resolve => { finishShare = resolve; });
  const pendingShare = ids.share.click();
  assert.equal(ids.share.disabled, true);
  electric.value = "2";
  electric.dispatch("input");
  assert.equal(ids.save.disabled, true);
  assert.equal(ids["copy-results"].disabled, true);
  assert.equal(ids.share.disabled, true);
  assert.equal(ids["report-preview"].hidden, true);
  assert.equal(ids["report-text"].value, "");
  ids.run.click();
  assert.equal(ids.save.disabled, false);
  assert.equal(ids.share.disabled, true);
  const newStatus = ids["save-status"].textContent;
  finishShare();
  await pendingShare;
  assert.equal(ids["save-status"].textContent, newStatus);
  assert.equal(ids.share.disabled, false);
  ids.votes.value = "6";
  await ids.share.click();
  assert.equal(ids.save.disabled, true);
  assert.equal(ids.share.disabled, true);
  assert.equal(ids["report-preview"].hidden, true);
  ids.run.click();
  ids.recover.checked = false;
  ids.recover.dispatch("change");
  assert.equal(ids.save.disabled, true);
  assert.equal(ids.share.disabled, true);
  ids.run.click();
  assert.equal(ids.save.disabled, false);
  ids.save.click();
  const secondReport = await captured.text();
  assert.match(secondReport, /Imaginary votes: 6 of 11/);
  assert.match(secondReport, /electric: 2/);
  assert.doesNotMatch(secondReport, /Source: neutral recovery/);
  assert.doesNotMatch(secondReport, /Recovery tick/);
  URL.createObjectURL = () => { throw new Error("downloads blocked"); };
  ids.save.click();
  assert.match(ids["save-status"].textContent, /Could not request a save:.*downloads blocked/);
  ids.votes.value = "12";
  ids.votes.dispatch("input");
  ids.run.click();
  assert.equal(ids.save.disabled, true);
  assert.equal(ids.share.disabled, true);
  assert.match(ids.error.textContent, /whole number from 0 to 11/);
  ids.neutral.click();
  assert.equal(ids.save.disabled, true);
  assert.equal(ids.share.disabled, true);
  assert.equal(electric.value, "1");
  assert.equal(ids.votes.value, "0");

  URL.createObjectURL = blob => { captured = blob; return "blob:test"; };
  electric.value = "2";
  ids.votes.value = "7";
  ids.recover.checked = false;
  ids["save-scenario"].click();
  assert.equal(downloaded.name, "sol-lattice-scenario.json");
  assert.equal(captured.type, "application/json;charset=utf-8");
  const saved = await captured.text();
  const scenario = JSON.parse(saved);
  assert.equal(scenario.format, "sol-lattice-scenario");
  assert.equal(scenario.version, 1);
  assert.equal(scenario.sectors.electric, 2);
  assert.equal(scenario.votes, 7);
  assert.equal(scenario.recover, false);
  assert.equal(Object.keys(scenario.sectors).length, 15);
  let sharedScenarioLink;
  navigator.share = async data => { sharedScenarioLink = data; };
  await ids["share-scenario"].click();
  assert.equal(sharedScenarioLink.title, "Sol AI Lattice simulated scenario");
  assert.ok(sharedScenarioLink.url.startsWith("https://briand79.github.io/Brian-Durgin/#scenario="));
  assert.deepEqual(JSON.parse(decodeURIComponent(sharedScenarioLink.url.split("#scenario=")[1])), scenario);
  assert.match(ids["scenario-link-status"].textContent, /link shared/);
  assert.equal(ids["scenario-link-preview"].hidden, false);
  navigator.share = undefined;
  let copiedScenarioLink;
  navigator.clipboard = {writeText: async link => { copiedScenarioLink = link; }};
  await ids["share-scenario"].click();
  assert.equal(copiedScenarioLink, sharedScenarioLink.url);
  assert.match(ids["scenario-link-status"].textContent, /link copied/);
  navigator.clipboard = undefined;
  await ids["share-scenario"].click();
  assert.equal(ids["scenario-link-preview"].open, true);
  assert.equal(ids["scenario-link-text"].selected, true);
  assert.equal(ids["scenario-link-text"].value, sharedScenarioLink.url);
  ids.run.click();
  ids.neutral.click();
  async function load(text, size = 100) {
    ids["load-scenario"].files = [{size, text: async () => text}];
    await ids["load-scenario"].dispatch("change");
  }
  await load(saved);
  assert.equal(electric.value, "2");
  assert.equal(ids.votes.value, "7");
  assert.equal(ids.recover.checked, false);
  assert.equal(ids.save.disabled, true);
  assert.equal(ids.share.disabled, true);
  assert.match(ids.results.textContent, /Scenario loaded/);
  assert.match(ids["scenario-status"].textContent, /Run simulation/);
  ids.run.click();
  assert.match(ids.results.textContent, /Tick 1: HOLD/);
  assert.match(ids.stages.textContent, /Imaginary votes: 7 of 11/);
  assert.doesNotMatch(ids.results.textContent, /neutral recovery/);
  const invalidScenarios = [
    "not json", JSON.stringify({...scenario, version: 2}),
    JSON.stringify({...scenario, votes: 12}),
    JSON.stringify({...scenario, votes: true}),
    JSON.stringify({...scenario, recover: "false"}),
    JSON.stringify({...scenario, sectors: {...scenario.sectors, electric: -1}}),
    JSON.stringify({...scenario, sectors: {...scenario.sectors, electric: null}}),
    JSON.stringify({...scenario, sectors: {...scenario.sectors, extra: 1}}),
    JSON.stringify({...scenario, sectors: {electric: 1}})
  ];
  for (const bad of invalidScenarios) {
    await load(bad);
    assert.match(ids["scenario-status"].textContent, /Could not load scenario/);
    assert.equal(electric.value, "2");
    assert.equal(ids.votes.value, "7");
    assert.equal(ids.save.disabled, false);
  }
  await load(saved, 65537);
  assert.match(ids["scenario-status"].textContent, /too large/);
  let finishLoad;
  ids["load-scenario"].files = [{size: 100, text: () => new Promise(resolve => { finishLoad = resolve; })}];
  const pendingLoad = ids["load-scenario"].dispatch("change");
  electric.value = "3";
  electric.dispatch("input");
  finishLoad(saved);
  await pendingLoad;
  assert.equal(electric.value, "3");
  assert.match(ids["scenario-status"].textContent, /not applied/);
  electric.value = "-1";
  ids["save-scenario"].click();
  assert.match(ids["scenario-status"].textContent, /invalid input/);
  assert.match(ids.error.textContent, /Electric needs/);

  ids["load-example"].click();
  assert.equal(electric.value, "-1");
  assert.match(ids["scenario-status"].textContent, /Choose an example/);
  const military = ids.fields.children[8].children[0];
  for (const [example, expectedMilitary, expectedVotes, holdCount, threshold] of [
    ["neutral", "1", "7", "0 of 2", "threshold of 7 is met"],
    ["hold", "2", "7", "3 of 4", "threshold of 7 is met"],
    ["below", "2", "5", "3 of 4", "threshold of 7 is not met"]
  ]) {
    ids["example"].value = example;
    ids["load-example"].click();
    assert.equal(electric.value, "1");
    assert.equal(military.value, expectedMilitary);
    assert.equal(ids.votes.value, expectedVotes);
    assert.equal(ids.recover.checked, true);
    assert.equal(ids.error.textContent, "");
    assert.equal(ids.save.disabled, true);
    assert.equal(ids.share.disabled, true);
    assert.match(ids.results.textContent, /Example scenario loaded/);
    assert.doesNotMatch(ids.results.textContent, /Tick 1/);
    ids.run.click();
    assert.match(ids.results.textContent, new RegExp("HOLD ticks: " + holdCount));
    assert.match(ids.results.textContent, /Final simulated state: IDLE/);
    assert.ok(ids.stages.textContent.includes(threshold));
    assert.equal(ids.stages.textContent.includes("Recovery tick"), example !== "below");
  }
  const currentInputs = [electric.value, military.value, ids.votes.value, ids.recover.checked];
  const priorReport = ids["report-text"].value;
  assert.equal(ids["save-example-comparison"].disabled, true);
  ids["compare-examples"].click();
  const comparison = ids["example-comparison"].textContent;
  assert.match(comparison, /Side-by-side simulated example outcomes/);
  assert.ok(comparison.includes("Neutral (7 of 11 imaginary votes)IDLE0 HOLD tick(s) of 2; final IDLE"));
  assert.ok(comparison.includes("HOLD and recovery (7 of 11 imaginary votes)HOLD3 HOLD tick(s) of 4; final IDLE"));
  assert.ok(comparison.includes("Below vote threshold (5 of 11 imaginary votes)HOLD3 HOLD tick(s) of 4; final IDLENot run (5 of 11 imaginary votes)"));
  assert.deepEqual([electric.value, military.value, ids.votes.value, ids.recover.checked], currentInputs);
  assert.equal(ids["report-text"].value, priorReport);
  assert.equal(ids.save.disabled, false);
  assert.equal(ids["save-example-comparison"].disabled, false);
  ids["save-example-comparison"].click();
  assert.equal(downloaded.name, "sol-lattice-example-comparison.txt");
  assert.equal(captured.type, "text/plain;charset=utf-8");
  const comparisonReport = await captured.text();
  assert.match(comparisonReport, /Hypothetical model scenarios only/);
  assert.ok(comparisonReport.includes("Neutral (7 of 11 imaginary votes) | IDLE | 0 HOLD tick(s) of 2; final IDLE"));
  assert.ok(comparisonReport.includes("HOLD and recovery (7 of 11 imaginary votes) | HOLD | 3 HOLD tick(s) of 4; final IDLE"));
  assert.ok(comparisonReport.includes("Below vote threshold (5 of 11 imaginary votes) | HOLD | 3 HOLD tick(s) of 4; final IDLE | Not run"));
  assert.match(ids["comparison-status"].textContent, /browser was asked/i);
  URL.createObjectURL = () => { throw new Error("downloads blocked"); };
  ids["save-example-comparison"].click();
  assert.match(ids["comparison-status"].textContent, /Could not request a comparison save:.*downloads blocked/);
  URL.createObjectURL = blob => { captured = blob; return "blob:test"; };
  ids["example"].value = "";
  ids["load-example"].click();
  assert.match(ids["scenario-status"].textContent, /Choose an example/);
  assert.deepEqual([electric.value, military.value, ids.votes.value, ids.recover.checked], currentInputs);
  ids["save-scenario"].click();
  const exampleFile = JSON.parse(await captured.text());
  assert.equal(exampleFile.sectors.military, 2);
  assert.equal(exampleFile.votes, 5);
  assert.equal(exampleFile.recover, true);
  remembered = JSON.parse(localStorage.getItem("sol-lattice-offline-scenario-v1"));
  assert.equal(remembered.sectors.military, 2);
  assert.equal(remembered.votes, 5);
  let finishExampleLoad;
  ids["load-scenario"].files = [{size: 100, text: () => new Promise(resolve => { finishExampleLoad = resolve; })}];
  const loadingBeforeExample = ids["load-scenario"].dispatch("change");
  ids["example"].value = "neutral";
  ids["load-example"].click();
  finishExampleLoad(saved);
  await loadingBeforeExample;
  assert.equal(military.value, "1");
  assert.equal(ids.votes.value, "7");
  assert.match(ids["scenario-status"].textContent, /not applied/);
  const savedBeforeDisable = localStorage.getItem("sol-lattice-offline-scenario-v1");
  ids["remember-scenario"].checked = false;
  ids["remember-scenario"].dispatch("change");
  electric.value = "3";
  electric.dispatch("input");
  assert.equal(localStorage.getItem("sol-lattice-offline-scenario-v1"), savedBeforeDisable);
  ids["remember-scenario"].checked = true;
  ids["remember-scenario"].dispatch("change");
  remembered = JSON.parse(localStorage.getItem("sol-lattice-offline-scenario-v1"));
  assert.equal(remembered.sectors.electric, 3);
  const savedBeforeFailure = localStorage.getItem("sol-lattice-offline-scenario-v1");
  localStorage.setItem = () => { throw new Error("storage blocked"); };
  electric.value = "4";
  electric.dispatch("input");
  assert.equal(localStorage.getItem("sol-lattice-offline-scenario-v1"), savedBeforeFailure);
  assert.match(ids["scenario-status"].textContent, /Could not remember.*storage blocked/);
  localStorage.setItem = (key, value) => { storedScenarios.set(key, value); };
  ids["forget-scenario"].click();
  assert.equal(localStorage.getItem("sol-lattice-offline-scenario-v1"), null);
  assert.equal(localStorage.getItem("sol-lattice-individual-inputs-v1"), null);
  assert.equal(localStorage.getItem("sol-lattice-comparison-v1"), null);
  assert.equal(ids["remember-scenario"].checked, false);
  assert.equal(electric.value, "4");
  ids["forget-scenario"].click();
  assert.match(ids["scenario-status"].textContent, /forgotten/);
  process.stdout.write(report);
})().catch(error => { console.error(error); process.exitCode = 1; });
"""
        result = subprocess.run(
            [shutil.which("node"), "-e", runner], input=script,
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = result.stdout
        self.assertIn("Hypothetical and advisory only", report)
        self.assertIn("not live readings", report)
        self.assertIn("electric: 0", report)
        for sector in SECTORS[1:]:
            self.assertIn(sector + ": 1", report)
        self.assertIn("Tick 1: IDLE / Green Team label", report)
        self.assertIn("Source: neutral recovery", report)
        self.assertIn("A rapid increase was detected in electric.", report)
        self.assertIn("Imaginary votes: 7 of 11", report)
        self.assertIn("4. HOLD and recovery", report)
        self.assertIn("no VPN, chip, real votes, or code changes", report)

    def test_custom_frames_optional_recovery_handles_return_to_neutral(self):
        cases = [
            (2, ["HOLD", "HOLD", "HOLD", "IDLE"], 3),
            (0, ["IDLE", "HOLD", "HOLD", "HOLD", "IDLE"], 4),
            (1, ["IDLE", "IDLE"], 1),
            (100000, ["HOLD", "HOLD", "HOLD", "IDLE"], 3),
        ]
        for value, expected, added in cases:
            with self.subTest(value=value):
                report = application_lattice_simulation.build_custom_frames_report(
                    [{"electric": value}], recover=True
                )
                scenario = report["scenarios"][0]
                timeline = scenario["timeline"]
                self.assertEqual([item["simulation_state"] for item in timeline], expected)
                self.assertEqual(scenario["recovery"], {
                    "supplied_ticks": 1, "added_neutral_ticks": added,
                    "max_neutral_ticks": 4, "reached_idle": True,
                })
                self.assertEqual([item["input_origin"] for item in timeline],
                                 ["supplied"] + ["neutral_recovery"] * added)
                self.assertTrue(all(
                    item["input"] == {sector: 1.0 for sector in SECTORS}
                    for item in timeline[1:]
                ))
                self.assertEqual(scenario["overview"]["simulated_ticks"], len(expected))
                self.assertFalse(report["live_status_available"])
                self.assertFalse(report["control_available"])
        exact = application_lattice_simulation.build_custom_frames_report([{"electric": 0}])
        self.assertEqual(len(exact["scenarios"][0]["timeline"]), 1)
        self.assertNotIn("recovery", exact["scenarios"][0])

    def test_custom_frame_recovery_reports_exhausted_limit(self):
        ticks = iter(range(1, 6))
        with patch.object(application_lattice_simulation, "_record_tick",
                          side_effect=lambda lattice, frame: {
                              "tick": next(ticks), "simulation_state": "HOLD",
                          }):
            scenario = application_lattice_simulation.build_custom_frames_report(
                [{}], recover=True
            )["scenarios"][0]
        self.assertEqual(scenario["recovery"]["added_neutral_ticks"], 4)
        self.assertFalse(scenario["recovery"]["reached_idle"])
        self.assertEqual(scenario["overview"]["final_simulation_state"], "HOLD")

    def test_custom_frame_recovery_cli_renders_source_and_rejects_bad_options(self):
        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "frames.json"
            destination = Path(directory) / "recovery.html"
            source.write_text('[{"electric": 0}]', encoding="utf-8")
            command = [sys.executable, program, "--frames-json", str(source),
                       "--recover", "--html-output", str(destination)]
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            scenario = json.loads(result.stdout)["scenarios"][0]
            self.assertEqual(scenario["recovery"]["added_neutral_ticks"], 4)
            page = destination.read_text(encoding="utf-8")
            self.assertIn("Tick source: supplied frame", page)
            self.assertEqual(page.count("Tick source: automatic neutral recovery"), 4)
            self.assertIn("Automatic neutral recovery adds at least one tick", page)
            self.assertIn("Final simulated lattice state: IDLE / Green Team label", page)
            self.assertNotIn("No extra recovery ticks are added", page)
            original = destination.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertEqual(destination.read_bytes(), original)
            bad = Path(directory) / "bad.html"
            for options in (["--recover"], ["--recover", "--sequence", "2"],
                            ["--recover", "--compare", "2"]):
                with self.subTest(options=options):
                    result = subprocess.run([sys.executable, program] + options + [
                        "--html-output", str(bad)], capture_output=True, text=True, timeout=30)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse(bad.exists())
            source.write_text('[{"electric": true}]', encoding="utf-8")
            invalid = subprocess.run([sys.executable, program, "--frames-json", str(source),
                                      "--recover", "--html-output", str(bad)],
                                     capture_output=True, text=True, timeout=30)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertFalse(bad.exists())

    def test_included_multi_sector_example_runs_offline(self):
        source = ROOT / "reports" / "example-multi-sector-frames.json"
        program = ROOT / "application_lattice_simulation.py"
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "preview.html"
            result = subprocess.run(
                [sys.executable, str(program), "--frames-json", str(source),
                 "--html-output", str(destination)],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            timeline = report["scenarios"][0]["timeline"]
            self.assertEqual([frame["simulation_state"] for frame in timeline],
                             ["HOLD", "HOLD", "HOLD", "IDLE"])
            self.assertEqual(timeline[0]["input"]["electric"], 2.0)
            self.assertEqual(timeline[0]["input"]["gas"], 2.0)
            self.assertTrue(report["simulation_only"])
            page = destination.read_text(encoding="utf-8")
            self.assertIn("Final simulated lattice state: IDLE / Green Team label", page)

    def test_application_custom_frames_cli_rejects_bad_input_without_output(self):
        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "frames.json"
            destination = Path(directory) / "report.html"
            command = [sys.executable, program, "--frames-json", str(source),
                       "--html-output", str(destination)]
            for content in ('[]', '{}', '[1]', '[{"electric": true}]', '[{"unknown": 2}]',
                            '[{"electric": -1}]', '[{}, {"electric": 100001}]',
                            '[{"electric": NaN}]', '[{"electric": 1e999}]',
                            '[{"electric": 1, "electric": 2}]', '[{"electric":'):
                with self.subTest(content=content):
                    source.write_text(content, encoding="utf-8")
                    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, "")
                    self.assertFalse(destination.exists())
            source.write_text('[{"electric": 2, "gas": 2}, {}]', encoding="utf-8-sig")
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["type"], "application_lattice_custom_frames")
            self.assertEqual(len(report["scenarios"][0]["timeline"]), 2)
            self.assertIn("Final simulated lattice state: HOLD", destination.read_text(encoding="utf-8"))
            original = destination.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertEqual(destination.read_bytes(), original)
            conflicting = subprocess.run(command + ["--scenario", "energy-water"],
                                         capture_output=True, text=True, timeout=30)
            self.assertNotEqual(conflicting.returncode, 0)
            self.assertEqual(conflicting.stdout, "")

    def test_custom_frame_comparison_validates_before_running(self):
        examples = [("held.json", [{"electric": 2}]),
                    ("recovered.json", [{"gas": 2}, {}, {}, {}])]
        report = application_lattice_simulation.build_custom_frames_comparison(examples)
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["live_status_available"])
        self.assertFalse(report["control_available"])
        for run, (_, frames) in zip(report["runs"], examples):
            independent = application_lattice_simulation.build_custom_frames_report(frames)
            self.assertEqual(run["scenarios"], independent["scenarios"])
        self.assertEqual(
            [run["scenarios"][0]["timeline"][-1]["simulation_state"] for run in report["runs"]],
            ["HOLD", "IDLE"],
        )
        report["runs"][0]["source_name"] = "<script>alert(1)</script>"
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertNotIn("<script>", page)
        self.assertIn("electric: 2.0", page)
        self.assertIn("gas: 2.0", page)
        self.assertIn("Final simulated lattice state: HOLD / Red Team label", page)
        self.assertIn("Final simulated lattice state: IDLE / Green Team label", page)
        with patch.object(application_lattice_simulation, "_simulate_custom_frames") as simulate:
            with self.assertRaisesRegex(ValueError, "input 2"):
                application_lattice_simulation.build_custom_frames_comparison(
                    [("good", [{}]), ("bad", [{"gas": True}])]
                )
            simulate.assert_not_called()
        with self.assertRaises(ValueError):
            application_lattice_simulation.build_custom_frames_comparison([examples[0]])

    def test_custom_comparison_recovery_is_independent_and_validated_first(self):
        examples = [("stress", [{"electric": 2}]), ("return", [{"electric": 0}])]
        report = application_lattice_simulation.build_custom_frames_comparison(
            examples, recover=True
        )
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["live_status_available"])
        self.assertFalse(report["control_available"])
        for run, (_, frames) in zip(report["runs"], examples):
            independent = application_lattice_simulation.build_custom_frames_report(
                frames, recover=True
            )
            self.assertEqual(run["scenarios"], independent["scenarios"])
        scenarios = [run["scenarios"][0] for run in report["runs"]]
        self.assertEqual([item["recovery"]["added_neutral_ticks"] for item in scenarios], [3, 4])
        self.assertEqual([item["overview"]["first_hold_tick"] for item in scenarios], [1, 2])
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("Automatic neutral recovery adds at least one tick", page)
        self.assertNotIn("No extra recovery ticks are added", page)
        self.assertEqual(page.count("Tick source: supplied frame"), 2)
        self.assertEqual(page.count("Tick source: automatic neutral recovery"), 7)
        with patch.object(application_lattice_simulation, "_simulate_custom_frames") as simulate:
            with self.assertRaisesRegex(ValueError, "input 2"):
                application_lattice_simulation.build_custom_frames_comparison(
                    [("good", [{}]), ("bad", [{"gas": True}])], recover=True
                )
            simulate.assert_not_called()

    def test_custom_comparison_recovery_cli_outputs_and_errors(self):
        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.json"
            second = Path(directory) / "second.json"
            destination = Path(directory) / "comparison.html"
            first.write_text('[{"electric": 2}]', encoding="utf-8")
            second.write_text('[{"electric": 0}]', encoding="utf-8")
            args = ["--compare-frames", str(first), str(second), "--recover"]
            result = subprocess.run([sys.executable, program] + args + [
                "--html-output", str(destination)], capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual([run["scenarios"][0]["recovery"]["added_neutral_ticks"]
                              for run in report["runs"]], [3, 4])
            page = destination.read_text(encoding="utf-8")
            self.assertEqual(page.count("Tick source: automatic neutral recovery"), 7)
            original = destination.read_bytes()
            repeated = subprocess.run([sys.executable, program] + args + [
                "--html-output", str(destination)], capture_output=True, text=True, timeout=30)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertEqual(destination.read_bytes(), original)
            output = Path(directory) / "report.json"
            saved = subprocess.run([sys.executable, program] + args + [
                "--output", str(output)], capture_output=True, text=True, timeout=30)
            self.assertEqual(saved.returncode, 0, saved.stderr)
            self.assertEqual(json.loads(saved.stdout), json.loads(output.read_text(encoding="utf-8")))
            second.write_text('[{"electric": true}]', encoding="utf-8")
            invalid_output = Path(directory) / "invalid.html"
            invalid = subprocess.run([sys.executable, program] + args + [
                "--html-output", str(invalid_output)], capture_output=True, text=True, timeout=30)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertEqual(invalid.stdout, "")
            self.assertIn("input 2", invalid.stderr)
            self.assertFalse(invalid_output.exists())

    def test_custom_frame_comparison_cli_and_failures(self):
        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "held.json"
            second = Path(directory) / "recovered.json"
            page_path = Path(directory) / "comparison.html"
            first.write_text('[{"electric": 2}]', encoding="utf-8")
            second.write_text('[{"gas": 2}, {}, {}, {}]', encoding="utf-8")
            command = [sys.executable, program, "--compare-frames", str(first),
                       str(second), "--html-output", str(page_path)]
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["type"], "application_lattice_custom_frames_comparison")
            self.assertEqual([run["source_name"] for run in report["runs"]],
                             ["held.json", "recovered.json"])
            self.assertEqual(report["runs"][0]["scenarios"][0]["overview"]["hold_ticks"], 1)
            self.assertEqual(report["runs"][1]["scenarios"][0]["overview"]["hold_ticks"], 3)
            page = page_path.read_text(encoding="utf-8")
            self.assertIn("Input 1: held.json (1 tick)", page)
            self.assertIn("Input 2: recovered.json (4 ticks)", page)
            self.assertIn("Each column is an independent simulation.", page)
            self.assertIn("No extra recovery ticks are added", page)
            self.assertIn("default-src 'none'", page)
            self.assertNotIn("<script", page)
            original = page_path.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertEqual(repeated.stdout, "")
            self.assertEqual(page_path.read_bytes(), original)
            json_path = Path(directory) / "comparison.json"
            json_result = subprocess.run(
                [sys.executable, program, "--compare-frames", str(first), str(second),
                 "--output", str(json_path)], capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(json_result.returncode, 0, json_result.stderr)
            self.assertEqual(json.loads(json_result.stdout),
                             json.loads(json_path.read_text(encoding="utf-8")))
            invalid_path = Path(directory) / "invalid.html"
            for content in ('[{"gas": true}]', '[{"gas": NaN}]', '[{"gas": 1, "gas": 2}]'):
                with self.subTest(content=content):
                    second.write_text(content, encoding="utf-8")
                    invalid = subprocess.run(
                        [sys.executable, program, "--compare-frames", str(first), str(second),
                         "--html-output", str(invalid_path)], capture_output=True, text=True, timeout=30,
                    )
                    self.assertNotEqual(invalid.returncode, 0)
                    self.assertIn("input 2", invalid.stderr)
                    self.assertEqual(invalid.stdout, "")
                    self.assertFalse(invalid_path.exists())
            for options in (["--compare-frames", str(first)],
                            ["--compare-frames", str(first), str(second),
                             "--scenario", "energy-water"],
                            ["--compare-frames", str(first), str(second), "--team-timeline"]):
                with self.subTest(options=options):
                    invalid = subprocess.run([sys.executable, program] + options,
                                             capture_output=True, text=True, timeout=30)
                    self.assertNotEqual(invalid.returncode, 0)
                    self.assertEqual(invalid.stdout, "")

    def test_included_frame_examples_compare_neutral_return(self):
        examples = [ROOT / "reports" / "example-multi-sector-frames.json",
                    ROOT / "reports" / "example-neutral-return-frames.json"]
        program = ROOT / "application_lattice_simulation.py"
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "comparison.html"
            result = subprocess.run(
                [sys.executable, str(program), "--compare-frames",
                 *(str(path) for path in examples), "--html-output", str(destination)],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            runs = json.loads(result.stdout)["runs"]
            states = [[frame["simulation_state"] for frame in run["scenarios"][0]["timeline"]]
                      for run in runs]
            self.assertEqual(states, [["HOLD", "HOLD", "HOLD", "IDLE"],
                                      ["IDLE", "HOLD", "HOLD", "HOLD", "IDLE"]])
            page = destination.read_text(encoding="utf-8")
            bundled = ROOT / "reports" / "example-frames-comparison.html"
            self.assertEqual(page, bundled.read_text(encoding="utf-8"))
            self.assertIn("example-multi-sector-frames.json", page)
            self.assertIn("example-neutral-return-frames.json", page)
            self.assertIn("Simulated HOLD ticks: 3 of 4", page)
            self.assertIn("Simulated HOLD ticks: 3 of 5", page)

    def test_application_comparison_matches_independent_simulations(self):
        names = ("energy-water", "it-networks")
        report = application_lattice_simulation.build_comparison(names, [0.0, 1.0, 2.0])
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["live_status_available"])
        self.assertFalse(report["control_available"])
        self.assertEqual([run["simulated_value"] for run in report["runs"]], [0.0, 1.0, 2.0])
        for run in report["runs"]:
            self.assertEqual(
                run["scenarios"],
                application_lattice_simulation.build_report(names, run["simulated_value"])["scenarios"],
            )
        self.assertEqual(
            [step["simulation_state"] for step in report["runs"][0]["scenarios"][0]["timeline"]],
            ["IDLE", "HOLD", "HOLD", "HOLD", "IDLE"],
        )
        with self.assertRaises(ValueError):
            application_lattice_simulation.build_comparison(names, [])

    def test_application_comparison_accepts_nonempty_iterators_and_rejects_empty_ones(self):
        names = ("energy-water", "it-networks")
        expected = application_lattice_simulation.build_comparison(names, [0, 2])
        actual = application_lattice_simulation.build_comparison(iter(names), iter([0, 2]))
        self.assertEqual(actual, expected)
        with self.assertRaisesRegex(ValueError, "at least one comparison value"):
            application_lattice_simulation.build_comparison(names, iter(()))

    def test_application_comparison_html_cli_and_failures(self):
        class Inspector(HTMLParser):
            def __init__(self):
                super().__init__()
                self.elements = []

            def handle_starttag(self, tag, attrs):
                self.elements.append((tag, dict(attrs)))

        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comparison.html"
            command = [sys.executable, program, "--scenario", "energy-water",
                       "--compare", "0", "1", "2", "--html-output", str(path)]
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(json.loads(result.stdout)["runs"]), 3)
            page = path.read_text(encoding="utf-8")
            for text in ("Offline, hypothetical simulation only", "IDLE is not operator approval",
                         "Input 0.0", "Input 1.0", "Input 2.0", "Tick 5: IDLE"):
                self.assertIn(text, page)
            inspector = Inspector()
            inspector.feed(page)
            self.assertTrue({tag for tag, _ in inspector.elements}.isdisjoint(
                {"script", "form", "input", "button", "iframe", "img", "link"}))
            for _, attrs in inspector.elements:
                self.assertTrue(set(attrs).isdisjoint({"src", "href", "action", "formaction"}))
            self.assertIn("default-src 'none'", page)
            original = path.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertEqual(repeated.stdout, "")
            self.assertEqual(path.read_bytes(), original)
            bad_path = Path(directory) / "bad.html"
            for options in (["--compare", "1", "nan", "--html-output", str(bad_path)],
                            ["--html-output", str(bad_path)],
                            ["--value", "1", "--compare", "2"]):
                with self.subTest(options=options):
                    bad = subprocess.run([sys.executable, program] + options,
                                         capture_output=True, text=True, timeout=30)
                    self.assertNotEqual(bad.returncode, 0)
                    self.assertEqual(bad.stdout, "")
                    self.assertFalse(bad_path.exists())

    def test_application_comparison_escapes_dynamic_text(self):
        report = application_lattice_simulation.build_comparison(("energy-water",), [1.0])
        report["runs"][0]["scenarios"][0]["label"] = '<script>alert("x")</script>'
        report["runs"][0]["scenarios"][0]["timeline"][0]["modeled_cascades"][
            "<script>_to_water"
        ] = 0.5
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>", page)

    def test_application_comparison_has_labeled_stacked_phone_layout(self):
        report = application_lattice_simulation.build_custom_frames_comparison([
            ('first "test".json', [{"electric": 2}]),
            ("second.json", [{}]),
        ])
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("@media (max-width: 40rem)", page)
        self.assertIn("On narrow screens, results are stacked", page)
        for label in ('Input 1: first &quot;test&quot;.json (1 tick)',
                      "Input 2: second.json (1 tick)"):
            self.assertEqual(page.count(
                '<span class="mobile-label" aria-hidden="true">{}</span>'.format(label)), 2)
        self.assertEqual(page.count('<table class="comparison" role="table">'), 2)
        self.assertIn('scope="col" role="columnheader"', page)
        self.assertIn('scope="row" role="rowheader"', page)
        self.assertIn('<td role="cell">', page)
        self.assertNotIn("<script", page)

    def test_application_comparison_displays_model_cascades_per_tick(self):
        report = application_lattice_simulation.build_comparison(
            ("energy-water", "research-training"), [1.0, 2.0]
        )
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("Tick details show nonzero, unitless cascade deltas", page)
        self.assertIn("No nonzero modeled cascades.", page)
        self.assertIn("electric to water: +0.04", page)
        self.assertIn("electric to hospitals: +0.04", page)
        self.assertIn("rocks to organics: +0.05", page)
        self.assertIn("organics to plants: +0.0025", page)
        self.assertNotIn("electric to water: +0.0;", page)
        self.assertIn("not observations or predictions", page)

    def test_application_hold_explains_trigger_blockers_and_calm_ticks(self):
        report = application_lattice_simulation.build_comparison(("energy-water",), [0.0, 2.0])
        first = report["runs"][1]["scenarios"][0]["timeline"][0]
        self.assertEqual(first["team_display_label"], "Red Team")
        self.assertIn("Peak exceeded the trip limit.", first["last_hold_triggers"])
        self.assertIn("Peak is above the reset limit.", first["release_blockers"])
        self.assertEqual(first["remaining_calm_ticks"], 3)
        recovery = report["runs"][1]["scenarios"][0]["timeline"][1]
        self.assertEqual(recovery["last_hold_triggers"], first["last_hold_triggers"])
        self.assertEqual(recovery["release_blockers"], [])
        self.assertEqual(recovery["remaining_calm_ticks"], 2)
        later_hold = report["runs"][0]["scenarios"][0]["timeline"][1]
        self.assertIn("A rapid increase was detected in electric.", later_hold["last_hold_triggers"])
        self.assertEqual(report["runs"][0]["scenarios"][0]["timeline"][0]["team_display_label"],
                         "Green Team")
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("HOLD / Red Team label", page)
        self.assertIn("IDLE / Green Team label", page)
        self.assertIn("These labels do not report the separate team monitor", page)
        self.assertIn("Last HOLD triggers: Peak exceeded the trip limit.", page)
        self.assertIn("Current release blockers: None", page)
        self.assertIn("Calm ticks remaining: 2", page)
        self.assertIn("A rapid increase was detected in electric.", page)

    def test_application_overview_counts_holds_including_after_initial_idle(self):
        report = application_lattice_simulation.build_comparison(("energy-water",), [0, 1, 2])
        page = application_lattice_simulation.render_comparison(report)
        self.assertIn("Simulation overview", page)
        self.assertIn("Simulated HOLD ticks: 3 of 5", page)
        self.assertIn("Simulated HOLD ticks: 0 of 2", page)
        self.assertIn("Simulated HOLD ticks: 3 of 4", page)
        self.assertIn("Final simulated lattice state: IDLE / Green Team label", page)
        self.assertIn("does not erase earlier HOLD ticks", page)
        scenario = report["runs"][0]["scenarios"][0]
        scenario["timeline"] = scenario["timeline"][:3]
        held_page = application_lattice_simulation.render_comparison(report)
        self.assertIn("Final simulated lattice state: HOLD / Red Team label", held_page)

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"),
                         "Icarus Verilog tools are required for RTL simulation")
    def test_application_comparison_shows_independent_team_timeline(self):
        program = str(ROOT / "application_lattice_simulation.py")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comparison.html"
            result = subprocess.run(
                [sys.executable, program, "--scenario", "energy-water",
                 "--compare", "1", "2", "--team-timeline", "--html-output", str(path)],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            timeline = report["team_timeline"]["timeline"]
            self.assertEqual(len(timeline), 8)
            self.assertEqual(timeline[1]["simulation_checks"], "attention")
            self.assertTrue(timeline[1]["red_team"]["frozen"])
            self.assertTrue(timeline[-1]["red_team"]["all_stop"])
            self.assertEqual(report["runs"][0]["scenarios"][0]["timeline"][0]["simulation_state"],
                             "IDLE")
            page = path.read_text(encoding="utf-8")
            for text in ("Independent Green Team and Red Team demonstration",
                         "ticks do not correspond to the application comparison",
                         "Green Team checks", "Red Team simulated monitor",
                         "Frozen: yes; all-stop: yes; zeroized: yes", "code 4, severity 3",
                         "No event"):
                self.assertIn(text, page)

    def test_application_team_timeline_missing_tools_does_not_create_output(self):
        from contextlib import redirect_stderr, redirect_stdout
        from io import StringIO

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comparison.html"
            error, output = StringIO(), StringIO()
            with patch.object(green_team_simulation, "run_timeline",
                              side_effect=RuntimeError("RTL simulator unavailable")):
                with redirect_stderr(error), redirect_stdout(output):
                    with self.assertRaises(SystemExit) as result:
                        application_lattice_simulation.main(
                            ["--compare", "1", "--team-timeline", "--html-output", str(path)]
                        )
            self.assertEqual(result.exception.code, 2)
            self.assertIn("RTL simulator unavailable", error.getvalue())
            self.assertEqual(output.getvalue(), "")
            self.assertFalse(path.exists())

    def test_green_team_simulation_does_not_claim_live_operation(self):
        result = green_team_simulation.run_simulation()
        self.assertEqual(result["simulation_checks"], "passed")
        self.assertTrue(result["network"]["all_band_routes_match"])
        self.assertTrue(result["network"]["saved_plan_matches_generator"])
        self.assertEqual(result["network"]["evidence"], "paper_plan")
        self.assertEqual(result["lattice"]["state"], "IDLE")
        self.assertEqual(result["red_team"]["evidence"], "scenario_input_not_monitor")
        self.assertEqual(result["live_network"], "unknown")
        self.assertEqual(result["live_lattice"], "unknown")
        self.assertEqual(result["ai_service"], "not_connected")
        self.assertEqual(result["red_team_monitor"], "not_connected")
        self.assertFalse(result["control_available"])

    def test_green_team_attention_for_hold_alert_or_unknown(self):
        for scenario in ("hold", "red-alert", "red-unknown"):
            with self.subTest(scenario=scenario):
                result = green_team_simulation.run_simulation(scenario)
                self.assertEqual(result["simulation_checks"], "attention")
                self.assertTrue(result["reasons"])
                self.assertFalse(result["control_available"])

    def test_green_team_attention_when_paper_route_is_missing(self):
        from unittest.mock import patch
        with patch.object(green_team_simulation.network, "longest_prefix_match", return_value=None):
            result = green_team_simulation.run_simulation()
        self.assertEqual(result["simulation_checks"], "attention")
        self.assertFalse(result["network"]["all_band_routes_match"])

    def test_green_team_attention_when_saved_network_plan_is_outdated(self):
        from unittest.mock import patch
        with patch.object(green_team_simulation.network, "full_plan", return_value={}):
            result = green_team_simulation.run_simulation()
        self.assertEqual(result["simulation_checks"], "attention")
        self.assertFalse(result["network"]["saved_plan_matches_generator"])

    def test_green_team_does_not_hide_unreadable_network_plan(self):
        from unittest.mock import patch
        with patch.object(green_team_simulation, "NETWORK_PLAN", ROOT / "missing-plan.json"):
            with self.assertRaises(FileNotFoundError):
                green_team_simulation.run_simulation()

    def test_green_team_rejects_unknown_scenarios(self):
        with self.assertRaises(ValueError):
            green_team_simulation.run_simulation("live")

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"),
                         "Icarus Verilog tools are required for RTL simulation")
    def test_green_team_timeline_preserves_hold_until_calm_recovery(self):
        result = green_team_simulation.run_timeline()
        timeline = result["timeline"]
        self.assertEqual(result["mode"], "offline_simulation")
        self.assertEqual([step["lattice"]["tick"] for step in timeline], list(range(1, 9)))
        self.assertEqual([step["lattice"]["state"] for step in timeline],
                         ["IDLE", "IDLE", "HOLD", "HOLD", "HOLD", "IDLE", "IDLE", "IDLE"])
        self.assertEqual([step["simulation_checks"] for step in timeline],
                         ["passed", "attention", "attention", "attention",
                          "attention", "passed", "passed", "attention"])
        self.assertTrue(timeline[1]["red_team"]["alert"])
        self.assertEqual(timeline[1]["red_team"]["alert_code"], 5)
        self.assertTrue(timeline[3]["red_team"]["frozen"])
        self.assertFalse(timeline[4]["red_team"]["alert"])
        self.assertEqual(timeline[4]["red_team"]["alert_code"], 12)
        self.assertTrue(timeline[7]["red_team"]["alert"])
        self.assertTrue(timeline[7]["red_team"]["all_stop"])
        self.assertTrue(timeline[7]["red_team"]["zeroized"])
        self.assertEqual(timeline[7]["red_team"]["alert_severity"], 3)
        self.assertTrue(all(step["red_team_monitor"] == "rtl_simulation_only" for step in timeline))
        self.assertTrue(all(step["ai_service"] == "not_connected" for step in timeline))
        self.assertTrue(all(step["live_network"] == "unknown" for step in timeline))
        self.assertTrue(all(not step["control_available"] for step in timeline))

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"),
                         "Icarus Verilog tools are required for RTL simulation")
    def test_green_team_timeline_cli(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "green_team_simulation.py"), "--timeline"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["timeline"]), 8)
        conflicting = subprocess.run(
            [sys.executable, str(ROOT / "green_team_simulation.py"),
             "--timeline", "--scenario", "normal"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(conflicting.returncode, 0)
        self.assertEqual(conflicting.stdout, "")

    def test_green_team_rejects_missing_or_invalid_rtl_output(self):
        with patch.object(green_team_simulation.shutil, "which", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "required on PATH"):
                green_team_simulation.run_timeline()
        for output in ("", "REDTEAM_V1 1 x 5 1 1 0 0", "REDTEAM_V1 2 0 0 0 0 0 0"):
            with self.subTest(output=output):
                with self.assertRaises(ValueError):
                    green_team_simulation._parse_red_trace(output)

    def test_green_team_surfaces_rtl_failure(self):
        error = subprocess.CalledProcessError(1, ["vvp"], output="assertion failed", stderr="")
        with patch.object(green_team_simulation.shutil, "which", return_value="tool"):
            with patch.object(green_team_simulation.subprocess, "run", side_effect=error):
                with self.assertRaisesRegex(RuntimeError, "assertion failed"):
                    green_team_simulation.run_timeline()


if __name__ == "__main__":
    unittest.main()
