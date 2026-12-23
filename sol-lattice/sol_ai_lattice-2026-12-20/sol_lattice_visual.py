"""A small visual interface for the simulation-only lattice demo."""

import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from sol_ai_lattice import SECTORS, validate_ratio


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
        result = subprocess.run(
            command,
            input=f"{sector}\n{value}\n",
            capture_output=True,
            text=True,
            timeout=30,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError(f"Could not run the simulation: {error}") from error
    if result.returncode:
        raise RuntimeError(
            f"Simulation failed (exit {result.returncode}):\n"
            + (result.stderr.strip() or result.stdout.strip() or "No error details were returned.")
        )
    return result.stdout


class SimulationWindow:
    def __init__(self, root):
        self.root = root
        root.title("Sol AI Lattice simulation")
        root.geometry("780x600")

        frame = ttk.Frame(root, padding=12)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Simulation only - no hardware is controlled.").pack(anchor="w")
        ttk.Label(frame, text="IDLE is not operator approval.").pack(anchor="w", pady=(0, 10))
        ttk.Label(frame, text="Key and approval below are simulated; no real key or VPN is checked.").pack(anchor="w")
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

        ttk.Label(frame, text="Results").pack(anchor="w", pady=(12, 4))
        output_frame = ttk.Frame(frame)
        output_frame.pack(fill="both", expand=True)
        self.output = tk.Text(output_frame, wrap="word", state="disabled")
        scrollbar = ttk.Scrollbar(output_frame, orient="vertical", command=self.output.yview)
        self.output.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.output.pack(side="left", fill="both", expand=True)

    def run(self):
        try:
            text = run_simulation(self.sector.get(), self.value.get().strip(),
                                  self.simulated_key.get(), self.simulated_approval.get(),
                                  self.simulated_stop.get())
        except (ValueError, RuntimeError) as error:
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
