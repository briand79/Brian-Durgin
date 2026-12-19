import sys
import numpy as np
from chip_complete import (
    D, UNITS, coin, sum_gate, controlled_phase, apply_two_unit, is_entangled,
    schmidt_coefficients, encode_repetition, shift_unit, correct_single_shift,
    readout_confusion, assignment_fidelity, readout_shots, gaussian_pulse,
    pulse_area, crosstalk_matrix, calibration_sweep, fit_decay, pinout,
    pinout_csv, power_thermal_budget, package_spec, fabrication_flow,
    yield_model, acceptance_gates, full_report,
)

checks = 0

def check(condition):
    global checks
    checks += 1
    assert condition

c9 = coin()
check(np.max(np.abs(c9.conj().T @ c9 - np.eye(D))) < 1e-12)
gate = sum_gate()
check(gate.shape == (81, 81))
check(np.max(np.abs(gate.conj().T @ gate - np.eye(81))) < 1e-12)
phase_gate = controlled_phase([0.1 * i for i in range(D)])
check(np.max(np.abs(phase_gate.conj().T @ phase_gate - np.eye(81))) < 1e-12)
uniform = np.ones(D, dtype=complex) / 3.0
basis0 = np.eye(D, dtype=complex)[0]
joint = apply_two_unit(gate, uniform, basis0)
check(abs(np.linalg.norm(joint) - 1.0) < 1e-12)
check(is_entangled(joint))
check(len([v for v in schmidt_coefficients(joint) if v > 1e-9]) == 9)
product = apply_two_unit(gate, basis0, basis0)
check(not is_entangled(product))
for a in range(D):
    for b in range(D):
        out = apply_two_unit(gate, np.eye(D)[a], np.eye(D)[b])
        check(int(np.argmax(np.abs(out))) == a * D + ((a + b) % D))
for k in range(D):
    encoded = encode_repetition(k)
    check(abs(np.linalg.norm(encoded) - 1.0) < 1e-12)
    for unit in range(3):
        for shift in range(1, D):
            shifted = shift_unit(encoded, unit, shift)
            index = int(np.argmax(np.abs(shifted)))
            triple = (index // 81, (index // 9) % 9, index % 9)
            corrected, where = correct_single_shift(triple)
            check(corrected == (k, k, k))
            check(where == "unit" + str(unit))
matrix = readout_confusion()
check(matrix.shape == (9, 9))
check(np.max(np.abs(np.sum(matrix, axis=0) - 1.0)) < 1e-12)
check(assignment_fidelity(matrix) > 0.90)
shots = readout_shots(4, 2000)
check(len(shots) == 2000)
check(np.mean(shots == 4) > 0.85)
times, envelope, derivative = gaussian_pulse()
check(len(times) == 64)
check(np.argmax(envelope) in (31, 32))
check(pulse_area(envelope) > 0)
check(abs(derivative[0] + derivative[-1]) < 0.01)
crosstalk = crosstalk_matrix()
check(crosstalk.shape == (9, 9))
check(np.max(np.abs(np.sum(crosstalk, axis=1) - 1.0)) < 1e-12)
freqs, response, fitted = calibration_sweep()
check(abs(fitted - 5.25) < 0.005)
decay_times = np.linspace(0, 100, 51)
tau, amp = fit_decay(decay_times, np.exp(-decay_times / 40.0))
check(abs(tau - 40.0) < 0.01)
check(abs(amp - 1.0) < 0.01)
pins = pinout()
check(len(pins) == 64)
check([p["pin"] for p in pins] == list(range(1, 65)))
check(len([p for p in pins if p["signal"] == "drive_rf"]) == 9)
check(len([p for p in pins if p["signal"] == "readout_out"]) == 9)
check("pin,unit,signal,impedance_ohm" in pinout_csv())
for stage in power_thermal_budget():
    check(stage["pass"])
    check(stage["margin_fraction"] > 0.10)
spec = package_spec()
check(spec["pins"] == 64)
check(spec["fabricated"] is False)
flow = fabrication_flow()
check(len(flow) == 14)
check(all(step["done"] is False for step in flow))
check(0.0 < yield_model() < 1.0)
gates = acceptance_gates()
check(gates["pin_count"] == 64)
report = full_report()
check(report["combinations"] == 387420489)
check(report["units"] == UNITS)
sys.stdout.write("Q9_CHIP_COMPLETE_PASS checks=" + str(checks) + "\n")
