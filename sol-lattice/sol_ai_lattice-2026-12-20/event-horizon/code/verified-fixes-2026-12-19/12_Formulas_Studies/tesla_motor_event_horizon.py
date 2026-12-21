import math


def _finite(x, name="value"):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be a finite number")
    return float(x)


def synchronous_rpm(frequency_hz, poles):
    frequency_hz = _finite(frequency_hz, "frequency_hz")
    if isinstance(poles, bool) or not isinstance(poles, int) or poles <= 0 or poles % 2:
        raise ValueError("frequency and even pole count required")
    if frequency_hz < 0:
        raise ValueError("frequency and even pole count required")
    return 120.0 * frequency_hz / poles


def frequency_for_rpm(rpm, poles):
    rpm = _finite(rpm, "rpm")
    if isinstance(poles, bool) or not isinstance(poles, int) or poles <= 0 or poles % 2:
        raise ValueError("rpm and even pole count required")
    if rpm < 0:
        raise ValueError("rpm and even pole count required")
    return rpm * poles / 120.0


def slip(synchronous_rpm_value, rotor_rpm):
    synchronous_rpm_value = _finite(synchronous_rpm_value, "synchronous_rpm_value")
    rotor_rpm = _finite(rotor_rpm, "rotor_rpm")
    if synchronous_rpm_value == 0:
        raise ValueError("synchronous speed cannot be zero")
    return (synchronous_rpm_value - rotor_rpm) / synchronous_rpm_value


def rotor_frequency_hz(supply_frequency_hz, slip_value):
    supply_frequency_hz = _finite(supply_frequency_hz, "supply_frequency_hz")
    slip_value = _finite(slip_value, "slip_value")
    return supply_frequency_hz * slip_value


def angular_speed(rpm):
    rpm = _finite(rpm, "rpm")
    return rpm * 2.0 * math.pi / 60.0


def torque_from_power(power_w, rpm):
    power_w = _finite(power_w, "power_w")
    omega = angular_speed(rpm)
    if omega == 0:
        raise ValueError("rpm cannot be zero")
    return power_w / omega


def power_from_torque(torque_nm, rpm):
    torque_nm = _finite(torque_nm, "torque_nm")
    return torque_nm * angular_speed(rpm)


def airgap_power_split(airgap_power_w, slip_value):
    airgap_power_w = _finite(airgap_power_w, "airgap_power_w")
    slip_value = _finite(slip_value, "slip_value")
    rotor_copper_loss_w = slip_value * airgap_power_w
    mechanical_power_w = (1.0 - slip_value) * airgap_power_w
    return mechanical_power_w, rotor_copper_loss_w


def rotating_field_amplitude(phase_amplitude_t):
    phase_amplitude_t = _finite(phase_amplitude_t, "phase_amplitude_t")
    return 1.5 * phase_amplitude_t


def resonant_frequency_hz(inductance_h, capacitance_f):
    inductance_h = _finite(inductance_h, "inductance_h")
    capacitance_f = _finite(capacitance_f, "capacitance_f")
    if inductance_h <= 0 or capacitance_f <= 0:
        raise ValueError("positive inductance and capacitance required")
    denom = 2.0 * math.pi * math.sqrt(inductance_h) * math.sqrt(capacitance_f)
    if denom == 0.0 or not math.isfinite(1.0 / denom):
        raise ValueError("resonant frequency overflow")
    return 1.0 / denom


def quality_factor(resonant_frequency, bandwidth_hz):
    resonant_frequency = _finite(resonant_frequency, "resonant_frequency")
    bandwidth_hz = _finite(bandwidth_hz, "bandwidth_hz")
    if resonant_frequency <= 0 or bandwidth_hz <= 0:
        raise ValueError("positive resonant frequency and bandwidth required")
    return resonant_frequency / bandwidth_hz
