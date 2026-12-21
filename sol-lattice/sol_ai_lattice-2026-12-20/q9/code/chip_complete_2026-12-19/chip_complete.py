import csv
import io
import json
import math
import sys
import numpy as np

def trapezoid(y, x=None, dx=1.0):
    integrate = getattr(np, "trapezoid", None)
    if integrate is None:
        integrate = np.trapz
    return integrate(y, x=x, dx=dx)


D = 9
UNITS = 9

def coin():
    return (2.0 / 9.0) * np.ones((D, D), dtype=complex) - np.eye(D, dtype=complex)

def sum_gate():
    gate = np.zeros((D * D, D * D), dtype=complex)
    for a in range(D):
        for b in range(D):
            gate[a * D + ((a + b) % D), a * D + b] = 1.0
    return gate

def controlled_phase(phases):
    if len(phases) != D:
        raise ValueError("nine phases required")
    gate = np.zeros((D * D, D * D), dtype=complex)
    for a in range(D):
        for b in range(D):
            gate[a * D + b, a * D + b] = np.exp(1j * phases[a] * b)
    return gate

def apply_two_unit(gate, state_a, state_b):
    joint = np.kron(state_a, state_b)
    return gate @ joint

def schmidt_coefficients(joint):
    return np.linalg.svd(joint.reshape(D, D), compute_uv=False)

def is_entangled(joint, tol=1e-9):
    values = schmidt_coefficients(joint)
    return int(np.sum(values > tol)) > 1

def encode_repetition(k):
    if k not in range(D):
        raise ValueError("state out of range")
    state = np.zeros(D ** 3, dtype=complex)
    state[k * D * D + k * D + k] = 1.0
    return state

def shift_unit(state, unit, shift):
    tensor = state.reshape(D, D, D)
    return np.roll(tensor, shift % D, axis=unit).reshape(-1)

def syndrome(triple):
    a, b, c = triple
    return ((b - a) % D, (c - b) % D)

def correct_single_shift(triple):
    a, b, c = triple
    s1, s2 = syndrome(triple)
    if s1 == 0 and s2 == 0:
        return (a, a, a), "none"
    if s2 == 0:
        return (b, b, b), "unit0"
    if s1 == 0:
        return (a, a, a), "unit2"
    if (s1 + s2) % D == 0:
        return (a, a, a), "unit1"
    return triple, "uncorrectable"

def readout_confusion(sigma=0.35):
    matrix = np.zeros((D, D))
    for true_state in range(D):
        for measured in range(D):
            distance = min(abs(measured - true_state), D - abs(measured - true_state))
            matrix[measured, true_state] = math.exp(-(distance ** 2) / (2.0 * sigma ** 2))
        matrix[:, true_state] /= np.sum(matrix[:, true_state])
    return matrix

def assignment_fidelity(matrix):
    return float(np.mean(np.diag(matrix)))

def readout_shots(true_state, shots, seed=19, sigma=0.35):
    rng = np.random.default_rng(seed)
    probabilities = readout_confusion(sigma)[:, true_state]
    return rng.choice(D, size=shots, p=probabilities)

def gaussian_pulse(samples=64, duration_ns=40.0, sigma_ns=8.0, amplitude=1.0):
    times = np.linspace(-duration_ns / 2.0, duration_ns / 2.0, samples)
    envelope = amplitude * np.exp(-(times ** 2) / (2.0 * sigma_ns ** 2))
    derivative = envelope * (-times / (sigma_ns ** 2))
    return times, envelope, derivative

def pulse_area(envelope, duration_ns=40.0):
    return float(trapezoid(envelope, dx=duration_ns / (len(envelope) - 1)))

def crosstalk_matrix(coupling=0.01):
    matrix = np.eye(UNITS) * (1.0 - coupling)
    for i in range(UNITS):
        matrix[i, (i + 1) % UNITS] += coupling / 2.0
        matrix[i, (i - 1) % UNITS] += coupling / 2.0
    return matrix

def fit_resonance(freqs_ghz, response):
    coeff = np.polyfit(freqs_ghz, response, 2)
    peak = -coeff[1] / (2.0 * coeff[0])
    return float(peak), coeff

def fit_decay(times_us, signal):
    clipped = np.clip(signal, 1e-12, None)
    slope, intercept = np.polyfit(times_us, np.log(clipped), 1)
    return float(-1.0 / slope), float(math.exp(intercept))

def calibration_sweep(true_freq_ghz=5.25, seed=19):
    rng = np.random.default_rng(seed)
    freqs = np.linspace(true_freq_ghz - 0.05, true_freq_ghz + 0.05, 41)
    response = 1.0 - 400.0 * (freqs - true_freq_ghz) ** 2 + rng.normal(0.0, 0.002, len(freqs))
    fitted, coeff = fit_resonance(freqs, response)
    return freqs, response, fitted

def pinout():
    pins = []
    number = 1
    for unit in range(UNITS):
        for kind in ("drive_rf", "flux_dc", "readout_out"):
            pins.append({"pin": number, "unit": unit, "signal": kind, "impedance_ohm": 50 if kind != "flux_dc" else 0})
            number += 1
    for kind in ("readout_in", "clock_in", "trigger_in", "spi_clk", "spi_mosi", "spi_miso", "spi_cs", "reset_n", "all_stop"):
        pins.append({"pin": number, "unit": -1, "signal": kind, "impedance_ohm": 50})
        number += 1
    for rail in ("vdd_core", "vdd_io", "vdd_analog"):
        for copy in range(4):
            pins.append({"pin": number, "unit": -1, "signal": rail, "impedance_ohm": 0})
            number += 1
    while number <= 64:
        pins.append({"pin": number, "unit": -1, "signal": "gnd", "impedance_ohm": 0})
        number += 1
    return pins

def pinout_csv():
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["pin", "unit", "signal", "impedance_ohm"])
    writer.writeheader()
    writer.writerows(pinout())
    return output.getvalue()

def power_thermal_budget():
    stages = [
        {"stage": "300K", "load_w": 42.0, "capacity_w": 200.0},
        {"stage": "4K", "load_uw": 9000.0, "capacity_uw": 1500000.0},
        {"stage": "100mK", "load_uw": 6.3, "capacity_uw": 400.0},
        {"stage": "20mK", "load_uw": 1.8, "capacity_uw": 20.0},
    ]
    for stage in stages:
        load = stage.get("load_w", stage.get("load_uw"))
        capacity = stage.get("capacity_w", stage.get("capacity_uw"))
        stage["margin_fraction"] = float((capacity - load) / capacity)
        stage["pass"] = bool(load < capacity)
    return stages

def package_spec():
    return {
        "die_mm": [12.0, 12.0],
        "package": "64-pin hermetic QFN-style carrier, paper only",
        "pins": len(pinout()),
        "bond": "flip-chip bump array plus wirebond ground ring, paper only",
        "shielding": "magnetic shield plus infrared filter plus eccosorb lining, paper only",
        "connector": "SMPM RF plus DC filtered feedthrough, paper only",
        "fabricated": False,
    }

def fabrication_flow():
    steps = [
        "substrate_clean", "superconductor_deposit", "lithography", "etch",
        "dielectric_deposit", "via_open", "bump_form", "dice",
        "flip_chip_bond", "wirebond", "hermetic_seal", "cryogenic_screen",
        "room_temperature_continuity", "Eight_Laws_gate_check",
    ]
    return [{"step": index + 1, "name": name, "done": False, "owner": "USER_SUPPLY_FAB"} for index, name in enumerate(steps)]

def yield_model(defect_density_per_cm2=0.5, die_area_cm2=1.44):
    return float(math.exp(-defect_density_per_cm2 * die_area_cm2))

def acceptance_gates():
    return {
        "coin_unitarity_error_max": 1e-12,
        "sum_gate_unitarity_error_max": 1e-12,
        "readout_assignment_fidelity_min": 0.90,
        "single_shift_correction": "all 9 states x 3 units x 8 shifts",
        "thermal_margin_min_fraction": 0.10,
        "pin_count": 64,
        "eight_laws": "Law 3 last, quorum 7-of-11 plus test, unsigned/replay/expired hold",
        "fabrication": "not done",
        "physical_qudit": "not built, quantum nine level not reached",
    }

def full_report():
    matrix = readout_confusion()
    return {
        "units": UNITS,
        "states_each": D,
        "combinations": D ** UNITS,
        "coin": "C9 = (2/9)J9 - I9",
        "entangling_gate": "SUM mod 9, |a,b> -> |a,a+b mod 9>",
        "error_correction": "3-unit repetition, single shift correction",
        "readout_assignment_fidelity_model": assignment_fidelity(matrix),
        "pinout_pins": len(pinout()),
        "power_thermal": power_thermal_budget(),
        "package": package_spec(),
        "fabrication_steps": len(fabrication_flow()),
        "yield_model_fraction": yield_model(),
        "acceptance": acceptance_gates(),
        "status": "paper/simulation, fabrication next",
    }

if __name__ == "__main__":
    sys.stdout.write(json.dumps(full_report(), indent=2) + "\n")
