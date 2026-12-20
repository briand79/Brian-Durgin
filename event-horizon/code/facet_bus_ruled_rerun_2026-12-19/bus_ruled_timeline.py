import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "EVENT_HORIZON_KERR_SUPERRADIANCE_TAILS_BUS_2026-12-19"))

import bus_fault_dump as bus

CLEAR_MS = 1.0
SEGMENT_COUNTS = (1, 2, 4, 8, 20)
ONE_PCT_FACTOR = float(np.log(100.0) / 2.0)


def feed_before_clear_mj():
    return bus.fault_feed_mj_per_ms() * CLEAR_MS


def total_at_clear_mj():
    feed = feed_before_clear_mj()
    return tuple(e + feed for e in bus.STORED_MJ)


def feed_fraction_at_clear():
    feed = feed_before_clear_mj()
    return tuple(feed / total for total in total_at_clear_mj())


def dump_peak_voltage_v():
    return bus.bus_current_a() * bus.dump_resistance_ohm()


def dump_initial_power_gw():
    taus = bus.dump_tau_s()
    return tuple(2.0 * e * 1.0e6 / tau / 1.0e9 for e, tau in zip(bus.STORED_MJ, taus))


def dump_curve(times_ms):
    rows = []
    for t_ms in times_ms:
        remaining = bus.dump_energy_remaining(t_ms / 1000.0)
        rows.append({
            "t_ms": float(t_ms),
            "energy_mj_low": float(remaining[0]),
            "energy_mj_high": float(remaining[1]),
        })
    return rows


def dump_one_pct_times_ms():
    return tuple(tau * 1000.0 * ONE_PCT_FACTOR for tau in bus.dump_tau_s())


def segment_table():
    feed = feed_before_clear_mj()
    rows = []
    for count in SEGMENT_COUNTS:
        rows.append({
            "segments": int(count),
            "segment_event_mj_low": float(bus.STORED_MJ[0] / count + feed),
            "segment_event_mj_high": float(bus.STORED_MJ[1] / count + feed),
        })
    return rows


def stored_window_edge_total_mj():
    times = bus.stored_dump_time_at_full_feed_ms()
    return tuple(
        e + bus.fault_feed_mj_per_ms() * t for e, t in zip(bus.STORED_MJ, times)
    )


def scenario_100ms_total_mj():
    rows = bus.release_scenarios()
    row = [r for r in rows if r["release_time_ms"] == 100.0][0]
    return (float(row["total_energy_mj_low"]), float(row["total_energy_mj_high"]))


def checks():
    feed = feed_before_clear_mj()
    totals = total_at_clear_mj()
    edge = stored_window_edge_total_mj()
    scen = scenario_100ms_total_mj()
    return {
        "clear_inside_stored_window": bool(feed < bus.STORED_MJ[0]),
        "feed_fraction_below_half": bool(max(feed_fraction_at_clear()) < 0.5),
        "dump_peak_at_bus_voltage": bool(abs(dump_peak_voltage_v() - bus.BUS_VOLTAGE_V) < 1.0),
        "containment_within_stored_window_envelope": bool(totals[1] < edge[1]),
        "reduction_vs_100ms_low": float(scen[0] / totals[0]),
        "reduction_vs_100ms_high": float(scen[1] / totals[1]),
    }


def summary():
    taus_ms = [tau * 1000.0 for tau in bus.dump_tau_s()]
    return {
        "clear_ms": CLEAR_MS,
        "bus_voltage_v": bus.BUS_VOLTAGE_V,
        "total_power_gw": bus.TOTAL_POWER_GW,
        "fault_feed_mj_per_ms": bus.fault_feed_mj_per_ms(),
        "feed_before_clear_mj": feed_before_clear_mj(),
        "stored_mj": list(bus.STORED_MJ),
        "total_at_clear_mj": list(total_at_clear_mj()),
        "feed_fraction_at_clear": list(feed_fraction_at_clear()),
        "dump_resistance_mohm": bus.dump_resistance_ohm() * 1000.0,
        "dump_tau_ms": taus_ms,
        "dump_peak_voltage_v": dump_peak_voltage_v(),
        "dump_initial_power_gw": list(dump_initial_power_gw()),
        "dump_one_pct_times_ms": list(dump_one_pct_times_ms()),
        "segment_table": segment_table(),
        "stored_window_edge_total_mj": list(stored_window_edge_total_mj()),
        "scenario_100ms_total_mj": list(scenario_100ms_total_mj()),
        "checks": checks(),
    }
