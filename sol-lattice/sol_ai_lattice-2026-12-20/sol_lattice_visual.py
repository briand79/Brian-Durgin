"""A small visual interface for the simulation-only lattice demo."""

import json
import subprocess
import sys
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from sol_ai_lattice import SECTORS, validate_ratio

ARTWORK = (
    Path(__file__).resolve().parents[2] / "published-updates"
    / "ec0a2f198aff0e320359109ff7c57787b647b8d9a1856f765768c2ec2bb58ab4"
    / "0-sol-ai-lattice-progress.png"
)


def run_simulation(sector, value_text, simulated_key=False, simulated_approval=False,
                   simulated_stop=False):
    if sector not in SECTORS:
        raise ValueError("Choose a sector from the list.")
    try:
        value = float(value_text)
    except ValueError as error:
        raise ValueError("Enter a number from 0 to 100000.") from error
    _, fault = validate_ratio(value)
    if fault:
        raise ValueError("Enter a finite number from 0 to 100000.")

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
        root.geometry("850x680")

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
        self.sector = ttk.Combobox(inputs, values=SECTORS, state="readonly", width=20)
        self.sector.set("electric")
        self.sector.pack(side="left", padx=(6, 14))
        ttk.Label(inputs, text="Value (1 is neutral)").pack(side="left")
        self.value = ttk.Entry(inputs, width=12)
        self.value.insert(0, "2")
        self.value.pack(side="left", padx=6)
        ttk.Button(inputs, text="Run simulation", command=self.run).pack(side="left", padx=6)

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
        try:
            text, timeline = run_simulation(self.sector.get(), self.value.get().strip(),
                                            self.simulated_key.get(), self.simulated_approval.get(),
                                            self.simulated_stop.get())
            self.show_timeline(timeline)
        except (ValueError, RuntimeError) as error:
            self.show_timeline([])
            text = f"Could not run simulation:\n{error}"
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
