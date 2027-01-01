import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SUBSYSTEM = ROOT / "sol-lattice" / "sol_ai_lattice-2026-12-20"
LAUNCHERS = ROOT / "tools" / "launchers"


class CheatSheetLauncherTests(unittest.TestCase):
    def test_launchers_propagate_failures(self):
        launchers = (
            ("event-horizon", ROOT / "event-horizon" / "research" / "cheat-sheets" / "RUN_ME.py"),
            *(
                (area, SUBSYSTEM / area / "cheat-sheets" / "RUN_ME.py")
                for area in ("lattice", "plane-omega-prime", "q9")
            ),
        )
        for area, path in launchers:
            with self.subTest(area=area):
                spec = importlib.util.spec_from_file_location("launcher", path)
                launcher = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(launcher)
                result = subprocess.CompletedProcess([], 3)
                with mock.patch.object(launcher.subprocess, "run", return_value=result) as run:
                    self.assertEqual(launcher.main(), 3)
                self.assertEqual(run.call_count, 1)


class SimulatedGateTests(unittest.TestCase):
    def test_gate_requires_simulated_key_and_approval_after_hold_clears(self):
        demo = SUBSYSTEM / "sol_lattice_demo.py"
        for flags, expected in (
            ([], "HOLD_NO_OPERATOR_CHIP"),
            (["--simulate-approval"], "HOLD_NO_OPERATOR_CHIP"),
            (["--simulate-key"], "PROPOSAL_ONLY_AWAITING_OPERATOR"),
            (["--simulate-key", "--simulate-approval"], "OPERATOR_APPROVED_EXECUTION_PERMITTED"),
        ):
            with self.subTest(flags=flags), tempfile.TemporaryDirectory() as directory:
                report_path = Path(directory) / "report.json"
                result = subprocess.run(
                    [sys.executable, str(demo), "--output", str(report_path), *flags],
                    capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(report_path.read_text(encoding="utf-8"))
                timeline = report["timeline"]
                self.assertEqual(timeline[0]["simulated_proposal_gate"], "HOLD_LATTICE_ALERT")
                self.assertEqual(timeline[-1]["status"]["state"], "IDLE")
                self.assertEqual(timeline[-1]["simulated_proposal_gate"], expected)
                self.assertIn("no real key or VPN is checked", result.stdout)
                self.assertEqual(report["simulated_authorization"]["key_present"], "--simulate-key" in flags)
                self.assertEqual(report["simulated_authorization"]["operator_approved"], "--simulate-approval" in flags)

    def test_simulated_stop_denies_every_tick_even_with_key_and_approval(self):
        demo = SUBSYSTEM / "sol_lattice_demo.py"
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "report.json"
            result = subprocess.run(
                [sys.executable, str(demo), "--simulate-stop", "--simulate-key",
                 "--simulate-approval", "--output", str(report_path)],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertTrue(report["simulated_authorization"]["emergency_stop"])
            self.assertEqual(report["timeline"][-1]["status"]["state"], "IDLE")
            self.assertTrue(all(entry["simulated_proposal_gate"] == "DENIED_ALL_STOP"
                                for entry in report["timeline"]))
            self.assertIn("LOCKED (DENIED_ALL_STOP)", result.stdout)
            self.assertNotIn("Simulated proposal gate: PASSED", result.stdout)


@unittest.skipUnless(
    importlib.util.find_spec("tkinter") and importlib.util.find_spec("_tkinter"),
    "Tkinter is not installed",
)
class VisualSimulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.object(sys, "path", [str(SUBSYSTEM)] + sys.path):
            spec = importlib.util.spec_from_file_location("sol_lattice_visual", SUBSYSTEM / "sol_lattice_visual.py")
            cls.visual = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.visual)

    def setUp(self):
        self.settings_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.settings_directory.cleanup)
        patcher = mock.patch.object(
            self.visual, "SETTINGS_PATH", Path(self.settings_directory.name) / "visual-inputs.json")
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_selected_inputs_produce_different_simulated_states(self):
        for value, expected in (("2", "HOLD"), ("1", "IDLE")):
            with self.subTest(value=value):
                result, timeline = self.visual.run_simulation("water", value)
                self.assertIn(f"Tick 1 - simulated input: {expected}", result)
                self.assertIn("no hardware control", result)
                self.assertEqual(timeline[0]["status"]["state"], expected)
                self.assertEqual(timeline[-1]["simulated_proposal_gate"], "HOLD_NO_OPERATOR_CHIP")
                self.assertNotIn("Saved simulation report:", result)

    def test_timeline_reports_emergency_stop(self):
        _, timeline = self.visual.run_simulation("water", "2", True, True, True)
        self.assertEqual([entry["status"]["state"] for entry in timeline],
                         ["HOLD", "HOLD", "HOLD", "IDLE"])
        self.assertTrue(all(entry["simulated_proposal_gate"] == "DENIED_ALL_STOP"
                            for entry in timeline))

    def test_invalid_inputs_are_reported(self):
        for sector, value in (("unknown", "1"), ("water", "nan"), ("water", "-1"), ("water", "bad")):
            with self.subTest(sector=sector, value=value):
                with self.assertRaises(ValueError):
                    self.visual.run_simulation(sector, value)

    def test_simulation_failure_is_reported(self):
        failure = subprocess.CompletedProcess([], 7, stdout="", stderr="Demo failed")
        with mock.patch.object(self.visual.subprocess, "run", return_value=failure):
            with self.assertRaisesRegex(RuntimeError, "Demo failed"):
                self.visual.run_simulation("water", "2")

    def test_missing_simulation_report_is_reported(self):
        success = subprocess.CompletedProcess([], 0, stdout="", stderr="")
        with mock.patch.object(self.visual.subprocess, "run", return_value=success):
            with self.assertRaisesRegex(RuntimeError, "Could not read simulation results"):
                self.visual.run_simulation("water", "2")

    def test_artwork_is_available_in_sol_lattice(self):
        self.assertTrue(self.visual.ARTWORK.is_relative_to(SUBSYSTEM))
        with self.visual.ARTWORK.open("rb") as artwork:
            self.assertEqual(artwork.read(8), b"\x89PNG\r\n\x1a\n")

    @unittest.skipUnless(os.name == "nt", "Windows visual interface")
    def test_remember_copy_save_and_forget(self):
        root = self.visual.tk.Tk()
        root.withdraw()
        try:
            app = self.visual.SimulationWindow(root)
            self.assertEqual(str(app.copy_button["state"]), "disabled")
            app.sector.set("water")
            app.value.delete(0, "end")
            app.value.insert(0, "2")
            saved = json.loads(self.visual.SETTINGS_PATH.read_text(encoding="utf-8"))
            self.assertEqual(saved, {"sector": "water", "value": "2"})
            app.value.delete(0, "end")
            self.assertEqual(json.loads(self.visual.SETTINGS_PATH.read_text(encoding="utf-8")), saved)
            app.value.insert(0, "2")
            app.run()
            self.assertEqual(str(app.copy_button["state"]), "normal")
            with mock.patch.object(root, "clipboard_clear") as clear, \
                    mock.patch.object(root, "clipboard_append") as append:
                app.copy_results()
                clear.assert_called_once()
                append.assert_called_once_with(app.report)
            with mock.patch.object(root, "clipboard_clear",
                                   side_effect=self.visual.tk.TclError("clipboard unavailable")):
                app.copy_results()
            self.assertIn("clipboard unavailable", app.action_status.cget("text"))
            output = Path(self.settings_directory.name) / "report.txt"
            with mock.patch.object(self.visual.filedialog, "asksaveasfilename", return_value=str(output)):
                app.save_results()
            self.assertEqual(output.read_text(encoding="utf-8"), app.report)
            with mock.patch.object(self.visual.filedialog, "asksaveasfilename",
                                   return_value=str(self.settings_directory.name)):
                app.save_results()
            self.assertIn("Could not save results", app.action_status.cget("text"))
            app.forget_inputs()
            self.assertFalse(self.visual.SETTINGS_PATH.exists())
            self.assertFalse(app.remember.get())
            self.assertEqual(app.value.get(), "2")
            app.value.delete(0, "end")
            app.value.insert(0, "3")
            self.assertFalse(self.visual.SETTINGS_PATH.exists())
            app.remember.set(True)
            app.remember_inputs()
            app2 = self.visual.SimulationWindow(self.visual.tk.Toplevel(root))
            self.assertEqual((app2.sector.get(), app2.value.get()), ("water", "3"))
            self.assertFalse(app2.simulated_key.get())
            self.assertFalse(app2.simulated_approval.get())
            self.assertFalse(app2.simulated_stop.get())
            app2.root.destroy()
        finally:
            root.destroy()

    @unittest.skipUnless(os.name == "nt", "Windows visual interface")
    def test_bad_remembered_inputs_are_not_applied_or_overwritten(self):
        self.visual.SETTINGS_PATH.write_text('{"sector":"water","value":"nan"}', encoding="utf-8")
        root = self.visual.tk.Tk()
        root.withdraw()
        try:
            app = self.visual.SimulationWindow(root)
            self.assertEqual((app.sector.get(), app.value.get()), ("electric", "2"))
            self.assertIn("Could not restore", app.settings_status.cget("text"))
            self.assertEqual(json.loads(self.visual.SETTINGS_PATH.read_text(encoding="utf-8"))["value"], "nan")
        finally:
            root.destroy()

    @unittest.skipUnless(os.name == "nt", "Windows visual interface")
    def test_scenario_copy_and_paste_without_files(self):
        root = self.visual.tk.Tk()
        root.withdraw()
        try:
            app = self.visual.SimulationWindow(root)
            app.sector.set("water")
            app.value_var.set("3")
            with mock.patch.object(root, "clipboard_clear"), \
                    mock.patch.object(root, "clipboard_append") as append:
                app.copy_scenario()
                app.copy_scenario(as_link=True)
            scenario = append.call_args_list[0].args[0]
            link = append.call_args_list[1].args[0]
            self.assertEqual(json.loads(scenario)["sector"], "water")
            app.sector.set("electric")
            app.value_var.set("1")
            app.simulated_key.set(True)
            app.simulated_approval.set(True)
            app.simulated_stop.set(True)
            with mock.patch.object(self.visual.simpledialog, "askstring", return_value=link):
                app.paste_scenario()
            self.assertEqual((app.sector.get(), app.value.get()), ("water", "3"))
            self.assertFalse(app.simulated_key.get())
            self.assertFalse(app.simulated_approval.get())
            self.assertTrue(app.simulated_stop.get())
            for bad in ("not json", scenario.replace('"3"', '"nan"'), "x" * 4097,
                        scenario.replace('"version": 1', '"version": true')):
                with self.subTest(bad=bad[:40]), \
                        mock.patch.object(self.visual.simpledialog, "askstring", return_value=bad):
                    app.paste_scenario()
                    self.assertIn("Could not load scenario", app.action_status.cget("text"))
                    self.assertEqual((app.sector.get(), app.value.get()), ("water", "3"))
        finally:
            root.destroy()

    @unittest.skipUnless(os.name == "nt", "Windows visual interface")
    def test_value_slider_controls_the_selected_sector(self):
        root = self.visual.tk.Tk()
        root.withdraw()
        try:
            app = self.visual.SimulationWindow(root)
            app.sector.set("water")
            app.value_scale.set(2.5)
            self.assertEqual(app.value_var.get(), "2.5")
            app.run()
            self.assertIn("Tick 1 - simulated input: HOLD", app.output.get("1.0", "end"))
            app.value_var.set("42")
            self.assertEqual(app.value_var.get(), "42")
            self.assertAlmostEqual(app.value_scale.get(), 10)
            app.value_var.set("0.5")
            self.assertAlmostEqual(app.value_scale.get(), 0.5)
            self.assertEqual(json.loads(self.visual.SETTINGS_PATH.read_text())["value"], "0.5")
        finally:
            root.destroy()

    @unittest.skipUnless(os.name == "nt", "Windows visual interface")
    def test_window_runs_and_displays_errors(self):
        root = self.visual.tk.Tk()
        try:
            root.withdraw()
            app = self.visual.SimulationWindow(root)
            app.sector.set("water")
            app.value.delete(0, "end")
            app.value.insert(0, "2")
            app.run()
            self.assertTrue(hasattr(app, "artwork_image"))
            self.assertIn("Tick 1 - simulated input: HOLD", app.output.get("1.0", "end"))
            self.assertIn("LOCKED (HOLD_NO_OPERATOR_CHIP)", app.output.get("1.0", "end"))
            self.assertEqual([child.cget("text") for child in app.timeline_frame.winfo_children()],
                             ["Tick 1\nHOLD", "Tick 2\nHOLD", "Tick 3\nHOLD", "Tick 4\nIDLE"])
            self.assertIn("LOCKED (HOLD_NO_OPERATOR_CHIP)", app.gate_summary.cget("text"))
            app.simulated_key.set(True)
            app.run()
            self.assertIn("LOCKED (PROPOSAL_ONLY_AWAITING_OPERATOR)", app.output.get("1.0", "end"))
            app.simulated_approval.set(True)
            app.run()
            self.assertIn("PASSED (OPERATOR_APPROVED_EXECUTION_PERMITTED)", app.output.get("1.0", "end"))
            app.simulated_stop.set(True)
            app.run()
            self.assertIn("LOCKED (DENIED_ALL_STOP)", app.output.get("1.0", "end"))
            self.assertIn("LOCKED (DENIED_ALL_STOP)", app.gate_summary.cget("text"))
            self.assertNotIn("Simulated proposal gate: PASSED", app.output.get("1.0", "end"))
            app.simulated_stop.set(False)
            app.run()
            self.assertIn("PASSED (OPERATOR_APPROVED_EXECUTION_PERMITTED)", app.output.get("1.0", "end"))
            app.simulated_key.set(False)
            app.run()
            self.assertIn("LOCKED (HOLD_NO_OPERATOR_CHIP)", app.output.get("1.0", "end"))
            app.value.delete(0, "end")
            app.value.insert(0, "1")
            app.run()
            self.assertIn("Tick 1 - simulated input: IDLE", app.output.get("1.0", "end"))
            self.assertEqual([child.cget("text") for child in app.timeline_frame.winfo_children()],
                             ["Tick 1\nIDLE", "Tick 2\nIDLE"])
            app.value.delete(0, "end")
            app.value.insert(0, "bad")
            app.run()
            self.assertIn("Enter a number", app.output.get("1.0", "end"))
            self.assertFalse(app.timeline_frame.winfo_children())
            self.assertIn("No simulation results", app.gate_summary.cget("text"))
        finally:
            root.destroy()


@unittest.skipUnless(
    importlib.util.find_spec("tkinter") and importlib.util.find_spec("_tkinter"),
    "Tkinter is not installed",
)
class SimulationWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.object(sys, "path", [str(SUBSYSTEM)] + sys.path):
            spec = importlib.util.spec_from_file_location("simulation_workbench", SUBSYSTEM / "simulation_workbench.py")
            cls.workbench = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.workbench)

    def test_each_profile_runs_its_distinct_model(self):
        expected = {
            "Application lattice": '"simulation_only": true',
            "Green team": '"control_available": false',
            "Q9 advisory": '"advisory_only": true',
            "Plane Omega Prime": '"paper and simulation only"',
            "Event Horizon Gate 07": '"equatorial_density_J_per_m3"',
        }
        for profile, marker in expected.items():
            with self.subTest(profile=profile):
                inputs = {key: item[1] for key, item in self.workbench.PROFILES[profile].items()}
                report = self.workbench.run_model(profile, inputs)
                self.assertIn(marker, report)

    def test_invalid_scenarios_are_rejected(self):
        for profile, inputs in (
            ("Q9 advisory", {"amplitudes": "1,2"}),
            ("Event Horizon Gate 07", {"radius": "nan", "wall_scale": "4", "speed": "0.1"}),
            ("Application lattice", {"scenario": "energy-water", "value": "-1"}),
        ):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                self.workbench.validate_inputs(profile, inputs)
        with self.assertRaises(ValueError):
            self.workbench.parse_scenario('{"type":"other","version":1,"simulator":"Q9 advisory","inputs":{}}')

    def test_scenario_link_roundtrip_and_untrusted_url(self):
        inputs = {"scenario": "hold"}
        text = json.dumps({"type": "sol-lattice-workbench-scenario", "version": 1,
                           "simulator": "Green team", "inputs": inputs})
        link = self.workbench.scenario_sharing.create_link(text)
        self.assertEqual(self.workbench.parse_scenario(link), ("Green team", inputs))
        with self.assertRaises(ValueError):
            self.workbench.parse_scenario(link.replace("briand79.github.io", "example.com"))

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_scenario_page_shows_and_shares_without_running(self):
        text = json.dumps({"type": "sol-lattice-workbench-scenario", "version": 1,
                           "simulator": "Green team", "inputs": {"scenario": "hold"}})
        link = self.workbench.scenario_sharing.create_link(text)
        script = r"""
const vm = require("vm"), assert = require("assert"), fs = require("fs");
const source = fs.readFileSync(0, "utf8").match(/<script>([\s\S]*?)<\/script>/)[1];
function load(url) {
  const elements = {};
  for (const id of ["scenario", "status", "copy", "share"])
    elements[id] = {value: "", textContent: "", disabled: true,
                    addEventListener: function (_, f) { this.click = f; }};
  let copied, shared;
  const navigator = {clipboard: {writeText: async value => { copied = value; }},
                     share: async value => { shared = value; }};
  const listeners = {};
  const window = {addEventListener: (name, f) => { listeners[name] = f; }};
  const location = {hash: new URL(url).hash, href: url};
  vm.runInNewContext(source, {document: {getElementById: id => elements[id]},
    window, location, navigator, decodeURIComponent, JSON, Error});
  return {elements, getCopied: () => copied, getShared: () => shared,
          changeHash: hash => { location.hash = hash; listeners.hashchange(); }};
}
(async () => {
  const page = load(process.argv[1]);
  assert.equal(page.elements.copy.disabled, false);
  assert.equal(JSON.parse(page.elements.scenario.value).simulator, "Green team");
  await page.elements.copy.click();
  assert.equal(page.getCopied(), page.elements.scenario.value);
  await page.elements.share.click();
  assert.equal(page.getShared().url, process.argv[1]);
  page.changeHash("#scenario=%7B%7D");
  assert.equal(page.elements.scenario.value, "");
  assert.equal(page.elements.copy.disabled, true);
  assert.equal(page.elements.share.disabled, true);
  assert.match(page.elements.status.textContent, /Could not read/);
  page.changeHash(new URL(process.argv[1]).hash);
  assert.equal(JSON.parse(page.elements.scenario.value).simulator, "Green team");
  assert.equal(page.elements.copy.disabled, false);
  const bad = load("https://example.com/#scenario=%7B%7D");
  assert.equal(bad.elements.copy.disabled, true);
  assert.match(bad.elements.status.textContent, /Could not read/);
})().catch(error => { console.error(error); process.exitCode = 1; });
"""
        result = subprocess.run(
            ["node", "-e", script, link], input=(SUBSYSTEM / "laptop_scenario.html").read_text(encoding="utf-8"),
            capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(os.name == "nt", "Windows visual interface")
    def test_copy_save_scenario_and_remember(self):
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(
                self.workbench, "SETTINGS", Path(directory) / "inputs.json"):
            root = self.workbench.tk.Tk()
            root.withdraw()
            try:
                app = self.workbench.Workbench(root)
                app.variables["value"].set("3")
                app.persist_changed()
                self.assertEqual(json.loads(self.workbench.SETTINGS.read_text())["Application lattice"]["value"], "3")
                app.run()
                with mock.patch.object(root, "clipboard_clear"), \
                        mock.patch.object(root, "clipboard_append") as append:
                    app.copy_results()
                    self.assertEqual(append.call_args.args[0], app.report)
                    app.copy_scenario()
                    scenario = append.call_args.args[0]
                    app.copy_scenario(as_link=True)
                    link = append.call_args.args[0]
                report_path = Path(directory) / "report.txt"
                with mock.patch.object(self.workbench.filedialog, "asksaveasfilename", return_value=str(report_path)):
                    app.save_results()
                self.assertEqual(report_path.read_text(encoding="utf-8"), app.report)
                app.profile.set("Q9 advisory")
                app.select_profile()
                with mock.patch.object(self.workbench.simpledialog, "askstring", return_value=link):
                    app.paste_scenario()
                self.assertEqual(app.profile.get(), "Application lattice")
                self.assertEqual(app.current_inputs()["value"], "3")
                with mock.patch.object(self.workbench.simpledialog, "askstring", return_value="bad"):
                    app.paste_scenario()
                self.assertIn("Could not load scenario", app.status.cget("text"))
                app.variables["value"].set("4")
                app.profile.set("Q9 advisory")
                app.select_profile()
                self.assertEqual(json.loads(self.workbench.SETTINGS.read_text())["Application lattice"]["value"], "4")
                app.variables["amplitudes"].set("2,1,1,1,1,1,1,1,1")
                app.persist_changed()
                app2 = self.workbench.Workbench(self.workbench.tk.Toplevel(root))
                self.assertEqual(app2.current_inputs()["value"], "4")
                app2.profile.set("Q9 advisory")
                app2.select_profile()
                self.assertEqual(app2.current_inputs()["amplitudes"], "2,1,1,1,1,1,1,1,1")
                app2.root.destroy()
                app.profile.set("Application lattice")
                app.select_profile()
                app.variables["value"].set("bad")
                app.persist_changed()
                self.assertEqual(json.loads(self.workbench.SETTINGS.read_text())["Application lattice"]["value"], "4")
                app.run()
                self.assertIsNone(app.report)
                self.assertEqual(str(app.copy_button["state"]), "disabled")
                app.forget()
                self.assertFalse(self.workbench.SETTINGS.exists())
                self.assertFalse(app.remember.get())
            finally:
                root.destroy()


@unittest.skipUnless(
    importlib.util.find_spec("tkinter") and importlib.util.find_spec("_tkinter"),
    "Tkinter is not installed",
)
class VisualFileBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            "browse_sol_lattice", LAUNCHERS / "browse_sol_lattice.py"
        )
        cls.browser = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.browser)

    def test_preview_text_binary_and_large_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            text = root / "notes.md"
            text.write_text("Test notes", encoding="utf-8")
            self.assertEqual(self.browser.preview_file(root, text), "Test notes")
            text.write_bytes(b"binary\0data")
            self.assertIn("Binary file", self.browser.preview_file(root, text))
            text.write_bytes(b"a" * (self.browser.PREVIEW_LIMIT - 1) + "é".encode("utf-8"))
            self.assertIn("Preview limited", self.browser.preview_file(root, text))

    def test_rejects_files_outside_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            other = Path(directory) / "other.txt"
            other.write_text("outside")
            with self.assertRaisesRegex(ValueError, "outside the repository"):
                self.browser.preview_file(root, other)

    def test_subsystem_shortcuts_point_to_existing_folders(self):
        for name, path in self.browser.SUBSYSTEMS.items():
            with self.subTest(name=name):
                self.assertTrue((ROOT / path).is_dir())

    @unittest.skipUnless(os.name == "nt", "Windows visual interface")
    def test_window_navigates_and_previews_without_executing_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root_dir = Path(directory).resolve()
            folder = root_dir / "example"
            folder.mkdir()
            (folder / "test.cmd").write_text("echo do not run", encoding="utf-8")
            window = self.browser.tk.Tk()
            try:
                window.withdraw()
                app = self.browser.BrowserWindow(window, root_dir)
                app.files.selection_set(0)
                app.open_item()
                self.assertEqual(app.current, folder)
                app.files.selection_set(0)
                app.select_item()
                self.assertIn("echo do not run", app.preview.get("1.0", "end"))
                app.open_item()
                self.assertEqual(app.current, folder)
                app.go_up()
                self.assertEqual(app.current, root_dir)
            finally:
                window.destroy()


@unittest.skipUnless(os.name == "nt", "Windows launcher")
class WindowsDemoLauncherTests(unittest.TestCase):
    def run_launcher(self, launcher, input_text="\n", **kwargs):
        return subprocess.run(
            f'"{os.environ["COMSPEC"]}" /d /c call "{launcher}"',
            input=input_text, capture_output=True, text=True, timeout=30, **kwargs,
        )

    def test_interactive_launcher_uses_selected_input_and_reports_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project with spaces"
            launchers = root / "tools" / "launchers"
            target = root / "sol-lattice" / "sol_ai_lattice-2026-12-20"
            launchers.mkdir(parents=True)
            target.mkdir(parents=True)
            for name in ("RUN_SOL_LATTICE.cmd", "TRY_SOL_LATTICE.cmd"):
                shutil.copy(LAUNCHERS / name, launchers)
            for name in ("sol_lattice_demo.py", "sol_ai_lattice.py"):
                shutil.copy(SUBSYSTEM / name, target)
            launcher = launchers / "TRY_SOL_LATTICE.cmd"
            for input_text, sample, first_state in (
                ("water\n2\n\n", "water = 2", "HOLD"),
                ("water\n1\n\n", "water = 1", "IDLE"),
                ("\n\n\n", "electric = 2", "HOLD"),
            ):
                with self.subTest(sample=sample):
                    result = self.run_launcher(launcher, input_text=input_text, cwd=directory)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn(f"Sample input: {sample}", result.stdout)
                    self.assertIn(f"Tick 1 - simulated input: {first_state}", result.stdout)
                    self.assertIn("Press any key to close", result.stdout)
            result = self.run_launcher(launcher, input_text="unknown\n\n", cwd=directory)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unknown sector", result.stderr)
            self.assertIn("Press any key to close", result.stdout)

    def test_interactive_launcher_reports_missing_base_launcher(self):
        with tempfile.TemporaryDirectory() as directory:
            launchers = Path(directory) / "tools" / "launchers"
            launchers.mkdir(parents=True)
            launcher = launchers / "TRY_SOL_LATTICE.cmd"
            shutil.copy(LAUNCHERS / launcher.name, launcher)
            result = self.run_launcher(launcher)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Launcher not found", result.stdout)
            self.assertIn("Press any key to close", result.stdout)

    def test_visual_launcher_invokes_visual_script(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project with spaces"
            launchers = root / "tools" / "launchers"
            target = root / "sol-lattice" / "sol_ai_lattice-2026-12-20"
            launchers.mkdir(parents=True)
            target.mkdir(parents=True)
            for name in ("RUN_SOL_LATTICE.cmd", "VISUAL_SOL_LATTICE.cmd"):
                shutil.copy(LAUNCHERS / name, launchers)
            (target / "sol_lattice_visual.py").write_text("print('VISUAL STARTED')\n")
            result = self.run_launcher(launchers / "VISUAL_SOL_LATTICE.cmd", cwd=directory)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("VISUAL STARTED", result.stdout)
            self.assertIn("Press any key to close", result.stdout)

    def test_browser_launcher_invokes_browser_script(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project with spaces"
            launchers = root / "tools" / "launchers"
            launchers.mkdir(parents=True)
            for name in ("RUN_SOL_LATTICE.cmd", "BROWSE_SOL_LATTICE.cmd"):
                shutil.copy(LAUNCHERS / name, launchers)
            (launchers / "browse_sol_lattice.py").write_text("print('BROWSER STARTED')\n")
            result = self.run_launcher(launchers / "BROWSE_SOL_LATTICE.cmd", cwd=directory)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("BROWSER STARTED", result.stdout)

    def test_runs_from_another_directory_and_keeps_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project with spaces"
            launchers = root / "tools" / "launchers"
            target = root / "sol-lattice" / "sol_ai_lattice-2026-12-20"
            launchers.mkdir(parents=True)
            target.mkdir(parents=True)
            shutil.copy(LAUNCHERS / "RUN_SOL_LATTICE.cmd", launchers)
            for name in ("sol_lattice_demo.py", "sol_ai_lattice.py"):
                shutil.copy(SUBSYSTEM / name, target)
            result = self.run_launcher(launchers / "RUN_SOL_LATTICE.cmd", cwd=directory)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("simulated inputs only", result.stdout)
            self.assertIn("Press any key to close", result.stdout)

    def test_missing_simulation_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            launchers = Path(directory) / "tools" / "launchers"
            launchers.mkdir(parents=True)
            launcher = launchers / "RUN_SOL_LATTICE.cmd"
            shutil.copy(LAUNCHERS / launcher.name, launcher)
            result = self.run_launcher(launcher)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Simulation file not found", result.stdout)
            self.assertIn("Press any key to close", result.stdout)

    def test_missing_python_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            launchers = root / "tools" / "launchers"
            launchers.mkdir(parents=True)
            target = root / "sol-lattice" / "sol_ai_lattice-2026-12-20"
            target.mkdir(parents=True)
            (target / "sol_lattice_demo.py").touch()
            shutil.copy(LAUNCHERS / "RUN_SOL_LATTICE.cmd", launchers)
            shutil.copy(Path(os.environ["SystemRoot"]) / "System32" / "where.exe", root)
            env = os.environ.copy()
            env["PATH"] = str(root)
            result = self.run_launcher(launchers / "RUN_SOL_LATTICE.cmd", cwd=root, env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Python was not found", result.stdout)
            self.assertIn("Press any key to close", result.stdout)

    def test_simulation_failure_preserves_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            launchers = root / "tools" / "launchers"
            launchers.mkdir(parents=True)
            target = root / "sol-lattice" / "sol_ai_lattice-2026-12-20"
            target.mkdir(parents=True)
            (target / "sol_lattice_demo.py").write_text("raise SystemExit(7)\n")
            shutil.copy(LAUNCHERS / "RUN_SOL_LATTICE.cmd", launchers)
            result = self.run_launcher(launchers / "RUN_SOL_LATTICE.cmd")
            self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
            self.assertIn("did not finish successfully", result.stdout)


if __name__ == "__main__":
    unittest.main()
