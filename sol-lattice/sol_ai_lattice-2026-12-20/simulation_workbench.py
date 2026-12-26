"""Local, simulation-only workbench for selected repository models."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import filedialog, simpledialog, ttk

import application_lattice_simulation as application
import green_team_simulation as green_team
import scenario_sharing


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
SETTINGS = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share") / "sol-ai-lattice" / "workbench-inputs.json"

PROFILES = {
    "Application lattice": {
        "scenario": ("Scenario", "energy-water", tuple(application.SCENARIOS)),
        "value": ("Value (1 is neutral)", "2", ()),
    },
    "Green team": {
        "scenario": ("Scenario", "normal", ("normal", "hold", "red-alert", "red-unknown")),
    },
    "Q9 advisory": {
        "amplitudes": ("Nine amplitudes, comma separated", "1,1,1,1,1,1,1,1,1", ()),
    },
    "Plane Omega Prime": {},
    "Event Horizon Gate 07": {
        "radius": ("Radius (m)", "23", ()),
        "wall_scale": ("Wall scale (m)", "4.166666666666667", ()),
        "speed": ("Speed as fraction of light speed", "0.1", ()),
    },
}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError("Cannot load simulation: " + str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


Q9 = load_module("workbench_q9", ROOT / "q9" / "code" / "quantum_nine_prime.py")
GATE_DIR = REPO / "event-horizon" / "research" / "audits" / "gate07-research-2026-12-20"
sys.path.insert(0, str(GATE_DIR))
import gate07_calculator as gate07


def validate_inputs(profile, inputs):
    if profile not in PROFILES or not isinstance(inputs, dict) or set(inputs) != set(PROFILES[profile]):
        raise ValueError("Unsupported simulator or scenario fields.")
    if any(not isinstance(value, str) or len(value) > 1024 for value in inputs.values()):
        raise ValueError("Scenario values must be short text.")
    for key, (_, _, choices) in PROFILES[profile].items():
        if choices and inputs[key] not in choices:
            raise ValueError("Choose a listed " + key + ".")
    if profile == "Application lattice":
        application.simulate_scenario(inputs["scenario"], float(inputs["value"]))
    elif profile == "Q9 advisory":
        Q9.advisory([float(part.strip()) for part in inputs["amplitudes"].split(",")])
    elif profile == "Event Horizon Gate 07":
        gate07.calculate(float(inputs["radius"]), float(inputs["wall_scale"]), float(inputs["speed"]))


def run_model(profile, inputs):
    validate_inputs(profile, inputs)
    if profile == "Application lattice":
        result = application.simulate_scenario(inputs["scenario"], float(inputs["value"]))
        notice = application.NOTICE
    elif profile == "Green team":
        result = green_team.run_simulation(inputs["scenario"])
        notice = result["notice"]
    elif profile == "Q9 advisory":
        result = Q9.advisory([float(part.strip()) for part in inputs["amplitudes"].split(",")])
        notice = "Q9 is a mathematical advisory simulation, not a physical chip or fabrication approval."
    elif profile == "Event Horizon Gate 07":
        result = {"equatorial_density_J_per_m3": gate07.calculate(
            float(inputs["radius"]), float(inputs["wall_scale"]), float(inputs["speed"]))}
        notice = ("Theoretical reference model only; not power, total energy, stability, "
                  "a physical source, or a working drive.")
    else:
        runner = ROOT / "plane-omega-prime" / "code" / "run_plane_omega_prime.py"
        process = subprocess.run([sys.executable, str(runner)], capture_output=True, text=True,
                                 timeout=30, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
        if process.returncode:
            raise RuntimeError("Plane Omega simulation failed: " + (process.stderr or process.stdout).strip())
        result = json.loads(process.stdout)
        notice = ("Paper and simulation only; simulated tags are not security. "
                  "No hardware, deployment, or physical safety is established.")
    return profile + "\n" + notice + "\n\nInputs:\n" + json.dumps(inputs, indent=2) + "\n\nResults:\n" + json.dumps(result, indent=2)


def parse_scenario(text):
    text = scenario_sharing.scenario_text(text)
    if len(text) > 8192:
        raise ValueError("Scenario is too long.")
    data = json.loads(text)
    if (not isinstance(data, dict) or set(data) != {"type", "version", "simulator", "inputs"}
            or data["type"] != "sol-lattice-workbench-scenario"
            or type(data["version"]) is not int or data["version"] != 1
            or not isinstance(data["simulator"], str)):
        raise ValueError("Not a supported workbench scenario.")
    validate_inputs(data["simulator"], data["inputs"])
    return data["simulator"], data["inputs"]


class Workbench:
    def __init__(self, root):
        self.root = root
        root.title("Sol AI Lattice simulation workbench")
        root.geometry("850x700")
        frame = ttk.Frame(root, padding=12)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Simulation workbench", font=("TkDefaultFont", 16, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Hypothetical and advisory only. No live hardware is controlled.").pack(anchor="w")
        self.profile = tk.StringVar(value=next(iter(PROFILES)))
        selector = ttk.Combobox(frame, textvariable=self.profile, values=tuple(PROFILES), state="readonly")
        selector.pack(fill="x", pady=6)
        selector.bind("<<ComboboxSelected>>", self.select_profile)
        self.fields = ttk.Frame(frame)
        self.fields.pack(fill="x")
        controls = ttk.Frame(frame)
        controls.pack(fill="x", pady=6)
        ttk.Button(controls, text="Run simulation", command=self.run).pack(side="left")
        self.remember = tk.BooleanVar(value=True)
        ttk.Checkbutton(controls, text="Remember inputs on this laptop", variable=self.remember).pack(side="left", padx=8)
        ttk.Button(controls, text="Forget saved inputs", command=self.forget).pack(side="left")
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=4)
        self.copy_button = ttk.Button(actions, text="Copy results", command=self.copy_results, state="disabled")
        self.copy_button.pack(side="left")
        self.save_button = ttk.Button(actions, text="Save results (.txt)", command=self.save_results, state="disabled")
        self.save_button.pack(side="left", padx=4)
        scenario_actions = ttk.Frame(frame)
        scenario_actions.pack(fill="x", pady=4)
        ttk.Button(scenario_actions, text="Copy scenario", command=self.copy_scenario).pack(side="left")
        ttk.Button(scenario_actions, text="Copy scenario link",
                   command=lambda: self.copy_scenario(as_link=True)).pack(side="left", padx=4)
        ttk.Button(scenario_actions, text="Paste scenario or link", command=self.paste_scenario).pack(side="left")
        self.status = ttk.Label(frame, text="")
        self.status.pack(anchor="w")
        ttk.Label(frame, text="Last run (changes apply on the next run)").pack(anchor="w")
        self.output = tk.Text(frame, wrap="word", state="disabled")
        self.output.pack(fill="both", expand=True)
        self.report = None
        self.saved = {}
        self.pending_save = None
        self.rendered_profile = None
        self.restore()
        self.select_profile()

    def restore(self):
        try:
            data = json.loads(SETTINGS.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Invalid saved inputs.")
            for profile, inputs in data.items():
                validate_inputs(profile, inputs)
            self.saved = data
            self.status.configure(text="Saved inputs restored on this laptop.")
        except FileNotFoundError:
            pass
        except (OSError, ValueError, UnicodeError, TypeError) as error:
            self.status.configure(text=f"Could not restore saved inputs: {error}")

    def select_profile(self, event=None, inputs=None):
        if self.pending_save is not None:
            self.root.after_cancel(self.pending_save)
            self.pending_save = None
            self.persist_changed()
        for widget in self.fields.winfo_children():
            widget.destroy()
        profile = self.profile.get()
        self.rendered_profile = profile
        values = inputs if inputs is not None else self.saved.get(profile, {})
        self.variables = {}
        for key, (label, default, choices) in PROFILES[profile].items():
            row = ttk.Frame(self.fields)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=label, width=35).pack(side="left")
            variable = tk.StringVar(value=values.get(key, default))
            self.variables[key] = variable
            variable.trace_add("write", self.inputs_changed)
            widget = (ttk.Combobox(row, textvariable=variable, values=choices, state="readonly")
                      if choices else ttk.Entry(row, textvariable=variable))
            widget.pack(side="left", fill="x", expand=True)

    def current_inputs(self):
        return {key: value.get().strip() for key, value in self.variables.items()}

    def inputs_changed(self, *args):
        if self.pending_save is not None:
            self.root.after_cancel(self.pending_save)
        self.pending_save = self.root.after(300, self.persist_changed)

    def persist_changed(self):
        self.pending_save = None
        if not self.remember.get():
            return
        profile, inputs = self.rendered_profile, self.current_inputs()
        try:
            validate_inputs(profile, inputs)
            self.remember_inputs(profile, inputs)
        except ValueError:
            self.status.configure(text="Invalid or incomplete input; saved inputs are unchanged.")
        except OSError as error:
            self.status.configure(text=f"Could not remember inputs: {error}")
        else:
            self.status.configure(text="Inputs remembered on this laptop.")

    def remember_inputs(self, profile, inputs):
        if not self.remember.get():
            return
        data = dict(self.saved)
        data[profile] = inputs
        temporary = None
        try:
            SETTINGS.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=SETTINGS.parent, delete=False) as handle:
                temporary = Path(handle.name)
                json.dump(data, handle)
            temporary.replace(SETTINGS)
            self.saved = data
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def forget(self):
        try:
            SETTINGS.unlink(missing_ok=True)
            self.saved = {}
            self.remember.set(False)
            self.status.configure(text="Saved workbench inputs forgotten; current inputs remain.")
        except OSError as error:
            self.status.configure(text=f"Could not forget inputs: {error}")

    def run(self):
        profile, inputs = self.profile.get(), self.current_inputs()
        try:
            report = run_model(profile, inputs)
        except (ValueError, OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            self.report = None
            self.status.configure(text=f"Could not run simulation: {error}")
        else:
            self.report = report
            try:
                self.remember_inputs(profile, inputs)
            except OSError as error:
                self.status.configure(text=f"Results ready, but could not remember inputs: {error}")
            else:
                self.status.configure(text="Results ready. Inputs remembered on this laptop." if self.remember.get()
                                      else "Results ready. Remembering is off.")
        state = "normal" if self.report is not None else "disabled"
        self.copy_button.configure(state=state)
        self.save_button.configure(state=state)
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", self.report or self.status.cget("text"))
        self.output.configure(state="disabled")

    def copy_text(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def copy_results(self):
        if self.report is None:
            return
        try:
            self.copy_text(self.report)
            self.status.configure(text="Results copied. Paste into another app to share; no file saved.")
        except tk.TclError as error:
            self.status.configure(text=f"Could not copy results: {error}")

    def save_results(self):
        if self.report is None:
            return
        path = filedialog.asksaveasfilename(parent=self.root, title="Save simulation results",
                                            defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if path:
            try:
                Path(path).write_text(self.report, encoding="utf-8")
                self.status.configure(text=f"Results saved to {path}")
            except OSError as error:
                self.status.configure(text=f"Could not save results: {error}")

    def copy_scenario(self, as_link=False):
        try:
            profile, inputs = self.profile.get(), self.current_inputs()
            validate_inputs(profile, inputs)
            text = json.dumps({"type": "sol-lattice-workbench-scenario", "version": 1,
                               "simulator": profile, "inputs": inputs})
            if as_link:
                text = scenario_sharing.create_link(text)
            self.copy_text(text)
            self.status.configure(text="Scenario link copied; share it only with people you trust." if as_link
                                  else "Scenario copied as text; no file saved.")
        except (ValueError, tk.TclError) as error:
            self.status.configure(text=f"Could not copy scenario: {error}")

    def paste_scenario(self):
        text = simpledialog.askstring("Paste scenario", "Paste a workbench scenario or link:", parent=self.root)
        if text is None:
            return
        try:
            profile, inputs = parse_scenario(text)
        except (ValueError, TypeError) as error:
            self.status.configure(text=f"Could not load scenario: {error}")
            return
        self.profile.set(profile)
        self.select_profile(inputs=inputs)
        self.inputs_changed()
        self.status.configure(text="Scenario loaded. Run to see results.")


def main():
    root = tk.Tk()
    Workbench(root)
    root.mainloop()


if __name__ == "__main__":
    main()
