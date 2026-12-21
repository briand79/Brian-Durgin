import numpy as np

BUS_VOLTAGE_V = 10000.0
TOTAL_POWER_GW = 54.03375
STORED_MJ = (246.236405, 311.85931)


def bus_current_a():
    return TOTAL_POWER_GW * 1.0e9 / BUS_VOLTAGE_V


def bus_inductance_h():
    current = bus_current_a()
    return tuple(2.0 * e * 1.0e6 / current ** 2 for e in STORED_MJ)


def dump_resistance_ohm():
    return BUS_VOLTAGE_V / bus_current_a()


def dump_tau_s():
    resistance = dump_resistance_ohm()
    return tuple(ind / resistance for ind in bus_inductance_h())


def dump_peak_gw():
    return TOTAL_POWER_GW


def dump_energy_remaining(t_seconds):
    taus = dump_tau_s()
    return tuple(
        e * float(np.exp(-2.0 * t_seconds / tau)) for e, tau in zip(STORED_MJ, taus)
    )


def fault_feed_mj_per_ms():
    return TOTAL_POWER_GW * 1.0e9 * 1.0e-3 / 1.0e6


def stored_dump_time_at_full_feed_ms():
    feed = fault_feed_mj_per_ms()
    return tuple(e / feed for e in STORED_MJ)


def release_scenarios():
    rows = []
    for tau_ms in (1.0, 5.0, 10.0, 50.0, 100.0):
        rows.append({
            "release_time_ms": tau_ms,
            "peak_power_gw_low": STORED_MJ[0] / tau_ms,
            "peak_power_gw_high": STORED_MJ[1] / tau_ms,
            "feed_energy_mj": fault_feed_mj_per_ms() * tau_ms,
            "total_energy_mj_low": STORED_MJ[0] + fault_feed_mj_per_ms() * tau_ms,
            "total_energy_mj_high": STORED_MJ[1] + fault_feed_mj_per_ms() * tau_ms,
        })
    return rows


def summary():
    return {
        "bus_voltage_v": BUS_VOLTAGE_V,
        "total_power_gw": TOTAL_POWER_GW,
        "bus_current_ka": bus_current_a() / 1000.0,
        "stored_mj": list(STORED_MJ),
        "inductance_uh": [ind * 1.0e6 for ind in bus_inductance_h()],
        "dump_resistance_mohm": dump_resistance_ohm() * 1000.0,
        "dump_tau_ms": [tau * 1000.0 for tau in dump_tau_s()],
        "dump_peak_gw": dump_peak_gw(),
        "fault_feed_mj_per_ms": fault_feed_mj_per_ms(),
        "stored_dump_time_at_full_feed_ms": list(stored_dump_time_at_full_feed_ms()),
        "scenarios": release_scenarios(),
    }
