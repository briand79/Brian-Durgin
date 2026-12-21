from dataclasses import dataclass, field

@dataclass
class Ops:
    metrics: dict = field(default_factory=dict)
    incidents: dict = field(default_factory=dict)
    nodes: dict = field(default_factory=dict)
    def record(self, name, value):
        self.metrics.setdefault(name, []).append(value)
        return len(self.metrics[name])
    def health(self, checks):
        failed = [name for name, ok in checks.items() if not ok]
        if any(name in failed for name in ("laws_gate", "ledger", "quorum")):
            return {"state": "critical_fail_closed", "failed": failed}
        if failed:
            return {"state": "degraded", "failed": failed}
        return {"state": "healthy", "failed": []}
    def alert(self, metric, value, warn, critical):
        if value >= critical:
            return "critical_page_operator"
        if value >= warn:
            return "warn"
        return "ok"
    def slo(self, good, total, target=0.999):
        if total <= 0 or good < 0 or good > total:
            raise ValueError("slo inputs out of range")
        ratio = good / total
        budget_left = 1.0 - (1.0 - ratio) / (1.0 - target) if target < 1 else 0.0
        return {"ratio": ratio, "error_budget_left": budget_left, "state": "within_slo" if ratio >= target else "slo_breached"}
    def open_incident(self, incident_id, severity):
        if severity not in ("sev1", "sev2", "sev3"):
            raise ValueError("unknown severity")
        self.incidents[incident_id] = {"severity": severity, "state": "open", "steps": []}
        return self.runbook(severity)
    def runbook(self, severity):
        base = ["confirm_health_checks", "check_laws_gate_and_ledger", "preserve_logs_and_ledger_digest"]
        if severity == "sev1":
            return base + ["all_stop_if_laws_or_ledger_unsafe", "page_operator_quorum", "rollback_last_update_if_suspect", "restore_from_verified_backup", "post_incident_review"]
        if severity == "sev2":
            return base + ["shed_noncritical_load", "restart_failed_service_once", "open_repair_ticket"]
        return base + ["monitor_next_window"]
    def close_incident(self, incident_id, verified):
        if incident_id not in self.incidents:
            raise KeyError("unknown incident")
        if not verified:
            return "held_not_verified"
        self.incidents[incident_id]["state"] = "closed"
        return "closed"
    def enroll_node(self, node_id, act, hardware_key_present, quorum_votes):
        if not 1 <= act <= 255:
            return "held_act_out_of_range_sol_0_never_routable"
        if not hardware_key_present:
            return "held_hardware_key_user_supply"
        if quorum_votes < 7:
            return "held_quorum"
        if node_id in self.nodes and self.nodes[node_id]["state"] == "active":
            return "held_duplicate_node"
        self.nodes[node_id] = {"act": act, "state": "active"}
        return "enrolled"
    def decommission_node(self, node_id, quorum_votes, zeroized):
        if node_id not in self.nodes:
            raise KeyError("unknown node")
        if quorum_votes < 7 or not zeroized:
            return "held_quorum_or_zeroize"
        self.nodes[node_id]["state"] = "decommissioned_zeroized"
        return self.nodes[node_id]["state"]
    def backup_drill(self, backup_verified, restore_seconds, target_seconds):
        if not backup_verified:
            return "drill_failed_backup_unverified"
        if restore_seconds > target_seconds:
            return "drill_failed_too_slow"
        return "drill_passed"
