"""A small visual interface for the simulation-only lattice demo."""

import json
import os
import subprocess
import sys
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, simpledialog, ttk

from sol_ai_lattice import SECTORS, validate_ratio
import scenario_sharing

ARTWORK = Path(__file__).resolve().parent / "images" / "sol-ai-lattice-progress.png"
SETTINGS_PATH = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share") / "sol-ai-lattice" / "visual-inputs.json"


def valid_inputs(sector, value_text):
    if sector not in SECTORS:
        raise ValueError("Choose a sector from the list.")
    try:
        value = float(value_text)
    except ValueError as error:
        raise ValueError("Enter a number from 0 to 100000.") from error
    _, fault = validate_ratio(value)
    if fault:
        raise ValueError("Enter a finite number from 0 to 100000.")
    return value


def run_simulation(sector, value_text, simulated_key=False, simulated_approval=False,
                   simulated_stop=False):
    value = valid_inputs(sector, value_text)

    demo = Path(__file__).with_name("sol_lattice_demo.py")
    command = [sys.executable, str(demo), "--interactive"]
    if simulated_key:
        command.append("--simulate-key")
    if simulated_approval:
        command.append("--simulate-approval")
    if simulated_stop:
        command.append("--simulate-stop")
    try:
        with tempfile.TemporaryDirectory(prefix="sol-lattice-") as directory:
            report_path = Path(directory) / "simulation.json"
            result = subprocess.run(
                command + ["--output", str(report_path)],
                input=f"{sector}\n{value}\n",
                capture_output=True,
                text=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            if result.returncode:
                raise RuntimeError(
                    f"Simulation failed (exit {result.returncode}):\n"
                    + (result.stderr.strip() or result.stdout.strip() or "No error details were returned.")
                )
            report = json.loads(report_path.read_text(encoding="utf-8"))
            timeline = report["timeline"]
            if not isinstance(timeline, list) or not timeline:
                raise ValueError("Simulation timeline is empty or invalid.")
            for entry in timeline:
                if entry["status"]["state"] not in ("HOLD", "IDLE"):
                    raise ValueError("Simulation timeline has an unknown state.")
                if not isinstance(entry["record"]["tick_number"], int):
                    raise ValueError("Simulation timeline has an invalid tick number.")
                if not isinstance(entry["simulated_proposal_gate"], str):
                    raise ValueError("Simulation timeline has an invalid gate result.")
            output = result.stdout.replace(f"Saved simulation report: {report_path}\n", "")
            return output, timeline
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError) as error:
        raise RuntimeError(f"Could not read simulation results: {error}") from error


class SimulationWindow:
    def __init__(self, root):
        self.root = root
        root.title("Sol AI Lattice simulation")
        root.geometry("850x740")

        frame = ttk.Frame(root, padding=12)
        frame.pack(fill="both", expand=True)
        header = ttk.Frame(frame)
        header.pack(fill="x")
        notice = ttk.Frame(header)
        notice.pack(side="left", fill="x", expand=True)
        ttk.Label(notice, text="Sol AI Lattice", font=("TkDefaultFont", 16, "bold")).pack(anchor="w")
        ttk.Label(notice, text="Simulation only - no hardware is controlled.").pack(anchor="w")
        ttk.Label(notice, text="IDLE is not operator approval.").pack(anchor="w")
        ttk.Label(notice, text="Key and approval are simulated; no real key or VPN is checked.").pack(anchor="w")
        artwork = ttk.Frame(header)
        artwork.pack(side="right")
        try:
            source = tk.PhotoImage(file=str(ARTWORK))
            scale = max(1, (max(source.width(), source.height()) + 129) // 130)
            self.artwork_image = source.subsample(scale, scale)
            ttk.Label(artwork, image=self.artwork_image).pack()
            ttk.Label(artwork, text="Concept illustration").pack()
        except (tk.TclError, OSError) as error:
            ttk.Label(artwork, text=f"Concept image unavailable: {error}", wraplength=220).pack()
        simulated = ttk.Frame(frame)
        simulated.pack(fill="x", pady=(0, 8))
        self.simulated_key = tk.BooleanVar(value=False)
        self.simulated_approval = tk.BooleanVar(value=False)
        ttk.Checkbutton(simulated, text="Simulate key present", variable=self.simulated_key).pack(side="left")
        ttk.Checkbutton(simulated, text="Simulate operator approval", variable=self.simulated_approval).pack(side="left", padx=12)
        self.simulated_stop = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="Simulate emergency stop (applies when you run)",
                        variable=self.simulated_stop).pack(anchor="w", pady=(0, 8))

        inputs = ttk.Frame(frame)
        inputs.pack(fill="x")
        ttk.Label(inputs, text="Sector").pack(side="left")
        self.sector_var = tk.StringVar()
        self.sector = ttk.Combobox(inputs, values=SECTORS, state="readonly", width=20,
                                   textvariable=self.sector_var)
        self.sector.set("electric")
        self.sector.pack(side="left", padx=(6, 14))
        ttk.Label(inputs, text="Value (1 is neutral)").pack(side="left")
        self.value_var = tk.StringVar()
        self.value = ttk.Entry(inputs, width=12, textvariable=self.value_var)
        self.value.insert(0, "2")
        self.value.pack(side="left", padx=6)
        ttk.Button(inputs, text="Run simulation", command=self.run).pack(side="left", padx=6)

        adjuster = ttk.Frame(frame)
        adjuster.pack(fill="x", pady=(6, 0))
        ttk.Label(adjuster, text="Simulated value slider: 0 to 10 (type larger values above)").pack(side="left")
        self.updating_slider = False
        self.value_scale = ttk.Scale(adjuster, from_=0, to=10, command=self.slider_changed)
        self.value_scale.pack(side="left", fill="x", expand=True, padx=8)
        self.sync_slider()

        preferences = ttk.Frame(frame)
        preferences.pack(fill="x", pady=(6, 0))
        self.remember = tk.BooleanVar(value=True)
        ttk.Checkbutton(preferences, text="Remember sector and value on this laptop",
                        variable=self.remember, command=self.remember_inputs).pack(side="left")
        ttk.Button(preferences, text="Forget saved inputs", command=self.forget_inputs).pack(side="left", padx=6)
        self.settings_status = ttk.Label(frame, text="")
        self.settings_status.pack(anchor="w")
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=(4, 0))
        self.copy_button = ttk.Button(actions, text="Copy results", command=self.copy_results, state="disabled")
        self.copy_button.pack(side="left")
        self.save_button = ttk.Button(actions, text="Save results (.txt)", command=self.save_results, state="disabled")
        self.save_button.pack(side="left", padx=6)
        scenario_actions = ttk.Frame(frame)
        scenario_actions.pack(fill="x", pady=4)
        ttk.Button(scenario_actions, text="Copy scenario", command=self.copy_scenario).pack(side="left")
        ttk.Button(scenario_actions, text="Copy scenario link",
                   command=lambda: self.copy_scenario(as_link=True)).pack(side="left", padx=6)
        ttk.Button(scenario_actions, text="Paste scenario or link", command=self.paste_scenario).pack(side="left")
        self.action_status = ttk.Label(frame, text="Run a simulation to copy or save results.")
        self.action_status.pack(anchor="w")
        self.report = None

        ttk.Label(frame, text="Last run: simulated timeline (controls apply on next run)",
                  font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(10, 4))
        self.timeline_frame = ttk.Frame(frame)
        self.timeline_frame.pack(fill="x")
        self.gate_summary = ttk.Label(frame, text="Run a simulation to see its results.")
        self.gate_summary.pack(anchor="w", pady=(4, 0))
        ttk.Label(frame, text="Results").pack(anchor="w", pady=(12, 4))
        output_frame = ttk.Frame(frame)
        output_frame.pack(fill="both", expand=True)
        self.output = tk.Text(output_frame, wrap="word", state="disabled")
        scrollbar = ttk.Scrollbar(output_frame, orient="vertical", command=self.output.yview)
        self.output.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.output.pack(side="left", fill="both", expand=True)
        self.restore_inputs()
        self.sync_slider()
        self.sector_var.trace_add("write", self.inputs_changed)
        self.value_var.trace_add("write", self.inputs_changed)

    def restore_inputs(self):
        try:
            data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.keys() != {"sector", "value"}:
                raise ValueError("Invalid saved inputs.")
            if not isinstance(data["sector"], str) or not isinstance(data["value"], str):
                raise ValueError("Invalid saved inputs.")
            valid_inputs(data["sector"], data["value"])
            self.sector.set(data["sector"])
            self.value.delete(0, "end")
            self.value.insert(0, data["value"])
            self.settings_status.configure(text="Restored sector and value on this laptop.")
        except FileNotFoundError:
            self.settings_status.configure(text="Valid sector and value will be remembered on this laptop.")
        except (OSError, ValueError, UnicodeError) as error:
            self.settings_status.configure(text=f"Could not restore saved inputs: {error}")

    def inputs_changed(self, *args):
        self.sync_slider()
        self.remember_inputs()

    def sync_slider(self):
        try:
            value = valid_inputs(self.sector_var.get(), self.value_var.get().strip())
        except ValueError:
            return
        self.updating_slider = True
        try:
            self.value_scale.set(min(value, 10))
        finally:
            self.updating_slider = False

    def slider_changed(self, value):
        if not self.updating_slider:
            self.value_var.set(format(round(float(value), 2), "g"))

    def remember_inputs(self):
        if not self.remember.get():
            self.settings_status.configure(text="Remembering is off; saved inputs remain until forgotten.")
            return
        sector, value = self.sector_var.get(), self.value_var.get().strip()
        try:
            valid_inputs(sector, value)
        except ValueError:
            self.settings_status.configure(text="Invalid or incomplete input; saved inputs are unchanged.")
            return
        temporary = None
        try:
            SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=SETTINGS_PATH.parent,
                                             delete=False) as handle:
                temporary = Path(handle.name)
                json.dump({"sector": sector, "value": value}, handle)
            temporary.replace(SETTINGS_PATH)
            self.settings_status.configure(text="Sector and value remembered on this laptop.")
        except OSError as error:
            self.settings_status.configure(text=f"Could not remember inputs: {error}")
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError as error:
                    self.settings_status.configure(text=f"Could not clean up temporary settings: {error}")

    def forget_inputs(self):
        try:
            SETTINGS_PATH.unlink(missing_ok=True)
            self.remember.set(False)
            self.settings_status.configure(text="Saved inputs forgotten. Current inputs are unchanged.")
        except OSError as error:
            self.settings_status.configure(text=f"Could not forget saved inputs: {error}")

    def copy_results(self):
        if self.report is None:
            return
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.report)
            self.action_status.configure(text="Results copied. Paste them into an app to share; no file was saved.")
        except tk.TclError as error:
            self.action_status.configure(text=f"Could not copy results: {error}. Select the text below to copy manually.")

    def save_results(self):
        if self.report is None:
            return
        path = filedialog.asksaveasfilename(
            parent=self.root, title="Save simulation results", defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            Path(path).write_text(self.report, encoding="utf-8")
            self.action_status.configure(text=f"Results saved to {path}")
        except OSError as error:
            self.action_status.configure(text=f"Could not save results: {error}")

    def copy_scenario(self, as_link=False):
        sector, value = self.sector.get(), self.value.get().strip()
        try:
            valid_inputs(sector, value)
            scenario = json.dumps({"type": "sol-lattice-desktop-scenario", "version": 1,
                                   "sector": sector, "value": value})
            if as_link:
                scenario = scenario_sharing.create_link(scenario)
            self.root.clipboard_clear()
            self.root.clipboard_append(scenario)
            self.action_status.configure(text="Scenario link copied; share it only with people you trust." if as_link
                                         else "Scenario copied. Paste it into the desktop simulator; no file was saved.")
        except (ValueError, tk.TclError) as error:
            self.action_status.configure(text=f"Could not copy scenario: {error}")

    def paste_scenario(self):
        text = simpledialog.askstring("Paste scenario", "Paste a desktop simulator scenario or link:",
                                      parent=self.root)
        if text is None:
            return
        try:
            text = scenario_sharing.scenario_text(text)
            if len(text) > 4096:
                raise ValueError("Scenario is too long.")
            data = json.loads(text)
            if (not isinstance(data, dict)
                    or set(data) != {"type", "version", "sector", "value"}
                    or data["type"] != "sol-lattice-desktop-scenario"
                    or type(data["version"]) is not int or data["version"] != 1
                    or not isinstance(data["sector"], str) or not isinstance(data["value"], str)):
                raise ValueError("Not a supported desktop scenario.")
            valid_inputs(data["sector"], data["value"])
        except (ValueError, TypeError) as error:
            self.action_status.configure(text=f"Could not load scenario: {error}")
            return
        self.simulated_key.set(False)
        self.simulated_approval.set(False)
        self.sector_var.set(data["sector"])
        self.value_var.set(data["value"])
        self.action_status.configure(text="Scenario loaded. Simulated key and approval reset; stop unchanged. Run to see results.")

    def show_timeline(self, timeline):
        for child in self.timeline_frame.winfo_children():
            child.destroy()
        for entry in timeline:
            state = entry["status"]["state"]
            color = "#a62e22" if state == "HOLD" else "#17643b"
            tick = entry["record"]["tick_number"]
            tk.Label(self.timeline_frame, text=f"Tick {tick}\n{state}", bg=color, fg="white",
                     padx=14, pady=6).pack(side="left", padx=(0, 4))
        if timeline:
            gate = timeline[-1]["simulated_proposal_gate"]
            result = "PASSED" if gate == "OPERATOR_APPROVED_EXECUTION_PERMITTED" else "LOCKED"
            self.gate_summary.configure(text=f"Last run simulated gate: {result} ({gate})")
        else:
            self.gate_summary.configure(text="No simulation results to display.")

    def run(self):
        self.remember_inputs()
        try:
            text, timeline = run_simulation(self.sector.get(), self.value.get().strip(),
                                            self.simulated_key.get(), self.simulated_approval.get(),
                                            self.simulated_stop.get())
            self.show_timeline(timeline)
        except (ValueError, RuntimeError) as error:
            self.show_timeline([])
            text = f"Could not run simulation:\n{error}"
            self.report = None
        else:
            self.report = text
        state = "normal" if self.report is not None else "disabled"
        self.copy_button.configure(state=state)
        self.save_button.configure(state=state)
        self.action_status.configure(text="Results are ready to copy or save." if self.report is not None
                                     else "Run a valid simulation to copy or save results.")
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")


def main():
    root = tk.Tk()
    SimulationWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
