from dataclasses import dataclass

@dataclass
class PowerManager:
    state: str = "on"
    battery_percent: float = 100.0
    def ups_runtime_minutes(self, battery_wh, load_w, efficiency=0.9):
        if battery_wh <= 0 or load_w <= 0 or not 0 < efficiency <= 1:
            raise ValueError("power inputs out of range")
        return battery_wh * efficiency / load_w * 60.0
    def on_voltage(self, volts, nominal=12.0):
        if volts < nominal * 0.85:
            self.state = "brownout_safe_state"
            return "brownout_shed_noncritical"
        if volts > nominal * 1.15:
            self.state = "overvoltage_disconnect"
            return "overvoltage_disconnect_load"
        self.state = "on"
        return "normal"
    def thermal(self, cabinet_rise_k, junction_c):
        if junction_c > 125.0:
            return "shutdown_junction_limit"
        if cabinet_rise_k > 6.0 or junction_c > 88.3:
            return "derate_fan_or_separate_enclosure"
        return "thermal_ok"
    def budget(self, loads_w, supply_w):
        if supply_w <= 0 or any(value < 0 for value in loads_w.values()):
            raise ValueError("budget inputs out of range")
        total = sum(loads_w.values())
        if total <= supply_w:
            return {"state": "within_budget", "total_w": total, "headroom_w": supply_w - total, "shed": []}
        shed = []
        remaining = total
        for name, watts in sorted(loads_w.items(), key=lambda item: item[1], reverse=True):
            if remaining <= supply_w:
                break
            if name in ("command", "laws_gate", "ledger"):
                continue
            shed.append(name)
            remaining -= watts
        return {"state": "shed_load" if remaining <= supply_w else "over_budget_critical", "total_w": total, "headroom_w": supply_w - remaining, "shed": shed}
    def graceful_shutdown(self, services_in_start_order):
        steps = ["stop_accepting_orders", "flush_ledger_journal", "snapshot_storage"]
        steps.extend("stop_" + name for name in reversed(services_in_start_order))
        steps.extend(["zeroize_session_keys", "power_off"])
        self.state = "off"
        return steps
    def wake(self, source, authenticated):
        if source in ("operator_chip", "scheduled") and authenticated:
            self.state = "on"
            return "woke"
        return "held_wake_source"
