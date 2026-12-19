import hashlib
import unittest
from laws_galactus import Effects, Galactus, evaluate, law_version_migration
from ops import Ops
from os_core import MessageBus, Service, Supervisor
from power import PowerManager
from storage import Journal, Store, partition_plan
from updates import Manifest, UpdateManager, promotion_gate, rollout_ring

class LawsGalactusTests(unittest.TestCase):
    def test_clean_allowed(self):
        self.assertTrue(evaluate(Effects(True)).allowed)
    def test_unauthenticated_holds(self):
        decision = evaluate(Effects(False))
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.held_by, (2,))
    def test_law3_last_never_overrides(self):
        decision = evaluate(Effects(True, harms_earth_or_human=True, threatens_self=True, sensor_sources=3, sensor_agreement=1.0))
        self.assertEqual(decision.held_by, (0, 3))
        self.assertIn("never overrides", decision.explanation)
    def test_single_sensor_law1_escalates(self):
        decision = evaluate(Effects(True, harms_plant_animal_environment=True, sensor_sources=1))
        self.assertEqual(decision.escalation, "escalate_law0_law1")
    def test_two_sensors_law1_holds(self):
        decision = evaluate(Effects(True, harms_plant_animal_environment=True, sensor_sources=2, sensor_agreement=0.9))
        self.assertEqual(decision.held_by, (1,))
    def test_cognitive_harm_three_axis(self):
        bad = evaluate(Effects(True, cognitive_harm=True, cognitive_authorized=True))
        good = evaluate(Effects(True, cognitive_harm=True, cognitive_authorized=True, cognitive_preserves_wellbeing=True, cognitive_proportionate=True))
        self.assertFalse(bad.allowed)
        self.assertTrue(good.allowed)
    def test_all_laws_named_in_order(self):
        decision = evaluate(Effects(True, harms_earth_or_human=True, harms_plant_animal_environment=True, unsigned_or_disobedient=True, harms_information_integrity=True, unsafe_adaptation=True, hides_information=True, breaks_succession=True, breaks_final_command=True, threatens_self=True, sensor_sources=2))
        self.assertEqual(decision.held_by, (0, 1, 2, 4, 5, 6, 7, 8, 3))
    def test_galactus_proposes_only(self):
        galactus = Galactus()
        proposal = galactus.propose("patch wifi", Effects(True), "apply patch")
        self.assertEqual(galactus.execute(proposal["id"]), "refused_galactus_proposes_only")
        self.assertEqual(galactus.approve(proposal["id"], False, True), "waiting_operator_chip")
        self.assertEqual(galactus.approve(proposal["id"], True, True), "approved_by_operator")
        self.assertEqual(galactus.execute(proposal["id"]), "executed_after_operator_approval")
    def test_galactus_held_proposal_cannot_approve(self):
        galactus = Galactus()
        proposal = galactus.propose("hide logs", Effects(True, hides_information=True), "hide")
        self.assertEqual(galactus.approve(proposal["id"], True, True), "held")
    def test_law_migration_gates(self):
        self.assertEqual(law_version_migration(1, 2, 7, True, True, False), "migration_allowed")
        self.assertEqual(law_version_migration(1, 2, 7, True, True, True), "held_weaker_laws")
        self.assertEqual(law_version_migration(1, 2, 6, True, True, False), "held_quorum_or_tests")
        self.assertEqual(law_version_migration(2, 2, 7, True, True, False), "held_not_newer")

class OsTests(unittest.TestCase):
    def make(self):
        supervisor = Supervisor()
        supervisor.register(Service("ledger", 10, frozenset(["write_ledger"]), 100, 512))
        supervisor.register(Service("laws_gate", 5, frozenset(["evaluate"]), 100, 256))
        supervisor.register(Service("telemetry", 100, frozenset(["send_telemetry"]), 50, 128))
        return supervisor
    def test_start_stop_order(self):
        supervisor = self.make()
        self.assertEqual(supervisor.start_all(), ["laws_gate", "ledger", "telemetry"])
        self.assertEqual(supervisor.stop_all(), ["telemetry", "ledger", "laws_gate"])
    def test_crash_restart_then_fail_closed(self):
        supervisor = self.make()
        supervisor.start_all()
        for _ in range(3):
            self.assertEqual(supervisor.crash("telemetry"), "restarted")
        self.assertEqual(supervisor.crash("telemetry"), "failed_closed")
    def test_quotas(self):
        supervisor = self.make()
        self.assertEqual(supervisor.use_resources("ledger", 101, 1), "cpu_quota_exceeded")
        self.assertEqual(supervisor.use_resources("ledger", 10, 999), "memory_quota_exceeded")
        self.assertEqual(supervisor.use_resources("ledger", 10, 10), "ok")
    def test_config_and_clock_gates(self):
        supervisor = self.make()
        self.assertEqual(supervisor.apply_config(2, {"a": 1}, 6), "held_quorum")
        self.assertEqual(supervisor.apply_config(2, {"a": 1}, 7), "applied")
        self.assertEqual(supervisor.apply_config(2, {"a": 2}, 7), "held_not_newer")
        self.assertEqual(supervisor.sync_clock(100, False), "held_unauthenticated_time")
        self.assertEqual(supervisor.sync_clock(9000, True), "held_offset_too_large_step_requires_operator")
        self.assertEqual(supervisor.sync_clock(100, True), "synced")
    def test_message_bus_capability_and_laws(self):
        supervisor = self.make()
        supervisor.start_all()
        bus = MessageBus()
        self.assertEqual(bus.send(supervisor, "telemetry", "ledger", "write_ledger", Effects(True), "x"), "held_missing_capability")
        self.assertEqual(bus.send(supervisor, "ledger", "telemetry", "write_ledger", Effects(True, hides_information=True), "x"), "held_by_laws_6")
        self.assertEqual(bus.send(supervisor, "ledger", "telemetry", "write_ledger", Effects(True), "x"), "delivered")

class UpdateTests(unittest.TestCase):
    def manager_with_image(self):
        manager = UpdateManager()
        image = b"plane-base-omega-v2"
        manifest = Manifest(2, hashlib.sha256(image).hexdigest(), "signer-a", 1, 1)
        return manager, image, manifest
    def test_stage_commit_ab(self):
        manager, image, manifest = self.manager_with_image()
        self.assertEqual(manager.enroll_signer("signer-a", 6), "held_quorum")
        self.assertEqual(manager.enroll_signer("signer-a", 7), "enrolled")
        self.assertEqual(manager.stage(manifest, image, True, 7, True), "staged_to_B")
        self.assertEqual(manager.boot_pending(True), "committed_B")
        self.assertEqual(manager.active_version, 2)
        self.assertEqual(manager.anti_rollback_counter, 2)
    def test_rollback_on_bad_health(self):
        manager, image, manifest = self.manager_with_image()
        manager.enroll_signer("signer-a", 7)
        manager.stage(manifest, image, True, 7, True)
        self.assertEqual(manager.boot_pending(False), "rolled_back_to_A")
        self.assertEqual(manager.active_version, 1)
    def test_rejections(self):
        manager, image, manifest = self.manager_with_image()
        self.assertEqual(manager.stage(manifest, image, False, 7, True), "held_signature_not_verified")
        self.assertEqual(manager.stage(manifest, image, True, 7, True), "held_signer_not_enrolled")
        manager.enroll_signer("signer-a", 7)
        self.assertEqual(manager.stage(manifest, b"tampered", True, 7, True), "held_image_hash_mismatch")
        old = Manifest(1, hashlib.sha256(image).hexdigest(), "signer-a", 1, 1)
        self.assertEqual(manager.stage(old, image, True, 7, True), "held_anti_rollback")
        downgrade = Manifest(3, hashlib.sha256(image).hexdigest(), "signer-a", 0, 1)
        manager.law_version = 1
        self.assertEqual(manager.stage(downgrade, image, True, 7, True), "held_law_downgrade")
    def test_revocation(self):
        manager, image, manifest = self.manager_with_image()
        manager.enroll_signer("signer-a", 7)
        self.assertEqual(manager.revoke_signer("signer-a", 7), "revoked")
        self.assertEqual(manager.stage(manifest, image, True, 7, True), "held_signer_not_enrolled")
    def test_rollout_and_promotion(self):
        self.assertFalse(rollout_ring("node-1", 0))
        self.assertTrue(rollout_ring("node-1", 100))
        self.assertEqual(promotion_gate(0, 0, 1.0), "hold_no_canary")
        self.assertEqual(promotion_gate(100, 2, 1.0), "halt_failure_rate")
        self.assertEqual(promotion_gate(100, 0, 0.98), "hold_health")
        self.assertEqual(promotion_gate(100, 1, 0.995), "promote_next_ring")

class StorageTests(unittest.TestCase):
    def test_partition_plan_standard_only(self):
        self.assertEqual(partition_plan(65536, "quantum_drive")["state"], "held_storage_medium_not_standard")
        plan = partition_plan(65536, "nvme")
        self.assertEqual(plan["state"], "ok")
        self.assertEqual(sum(plan["partitions"].values()), 65536)
        self.assertEqual(partition_plan(1024, "emmc")["state"], "held_too_small")
    def test_journal_crash_recovery(self):
        journal = Journal()
        journal.append("a", 1)
        journal.append("b", 2)
        journal.entries.append({"seq": 3, "key": "c", "value": 3, "crc": 0})
        recovered = journal.recover()
        self.assertEqual(recovered["state"], {"a": 1, "b": 2})
        self.assertEqual(recovered["discarded_tail"], 1)
    def test_store_quota_backup_restore_scrub(self):
        store = Store(100)
        self.assertEqual(store.put("big", b"x" * 101), "held_quota")
        store.put("ledger", b"abc")
        backup = store.backup()
        store.put("ledger", b"changed")
        self.assertEqual(store.restore(backup), "restored")
        self.assertEqual(store.objects["ledger"], b"abc")
        expected = store.snapshot()
        store.objects["ledger"] = b"corrupt"
        result = store.scrub(expected)
        self.assertEqual(result["bad"], ["ledger"])
        self.assertEqual(store.put("ledger", b"new"), "held_quarantined")
    def test_tampered_backup_held(self):
        store = Store(100)
        store.put("a", b"1")
        backup = store.backup()
        backup["objects"]["a"] = b"2"
        self.assertTrue(store.restore(backup).startswith("held_backup_hash_mismatch"))
    def test_smart_health(self):
        store = Store(100)
        self.assertEqual(store.smart_health(90, 0, 40), "healthy")
        self.assertEqual(store.smart_health(20, 0, 40), "watch")
        self.assertEqual(store.smart_health(5, 0, 40), "replace_soon")
        self.assertEqual(store.smart_health(90, 1, 40), "replace_soon")

class PowerOpsTests(unittest.TestCase):
    def test_power(self):
        power = PowerManager()
        self.assertAlmostEqual(power.ups_runtime_minutes(100, 50), 108.0)
        self.assertEqual(power.on_voltage(9.0), "brownout_shed_noncritical")
        self.assertEqual(power.on_voltage(14.0), "overvoltage_disconnect_load")
        self.assertEqual(power.on_voltage(12.0), "normal")
        self.assertEqual(power.thermal(7.0, 80.0), "derate_fan_or_separate_enclosure")
        self.assertEqual(power.thermal(3.0, 130.0), "shutdown_junction_limit")
        self.assertEqual(power.thermal(3.0, 80.0), "thermal_ok")
    def test_budget_never_sheds_critical(self):
        power = PowerManager()
        result = power.budget({"command": 40, "laws_gate": 20, "ledger": 20, "telemetry": 50, "display": 30}, 100)
        self.assertNotIn("command", result["shed"])
        self.assertEqual(result["state"], "shed_load")
    def test_shutdown_and_wake(self):
        power = PowerManager()
        steps = power.graceful_shutdown(["laws_gate", "ledger"])
        self.assertLess(steps.index("flush_ledger_journal"), steps.index("stop_ledger"))
        self.assertEqual(steps[-1], "power_off")
        self.assertEqual(power.wake("network", True), "held_wake_source")
        self.assertEqual(power.wake("operator_chip", True), "woke")
    def test_ops_health_alert_slo(self):
        ops = Ops()
        self.assertEqual(ops.health({"laws_gate": True, "ledger": True})["state"], "healthy")
        self.assertEqual(ops.health({"laws_gate": False})["state"], "critical_fail_closed")
        self.assertEqual(ops.health({"telemetry": False})["state"], "degraded")
        self.assertEqual(ops.alert("temp", 95, 80, 90), "critical_page_operator")
        self.assertEqual(ops.slo(999, 1000)["state"], "within_slo")
        self.assertEqual(ops.slo(900, 1000)["state"], "slo_breached")
    def test_incident_and_lifecycle(self):
        ops = Ops()
        runbook = ops.open_incident("inc-1", "sev1")
        self.assertIn("all_stop_if_laws_or_ledger_unsafe", runbook)
        self.assertEqual(ops.close_incident("inc-1", False), "held_not_verified")
        self.assertEqual(ops.close_incident("inc-1", True), "closed")
        self.assertEqual(ops.enroll_node("n1", 0, True, 7), "held_act_out_of_range_sol_0_never_routable")
        self.assertEqual(ops.enroll_node("n1", 168, False, 7), "held_hardware_key_user_supply")
        self.assertEqual(ops.enroll_node("n1", 168, True, 7), "enrolled")
        self.assertEqual(ops.decommission_node("n1", 7, False), "held_quorum_or_zeroize")
        self.assertEqual(ops.decommission_node("n1", 7, True), "decommissioned_zeroized")
        self.assertEqual(ops.backup_drill(True, 60, 300), "drill_passed")
        self.assertEqual(ops.backup_drill(False, 60, 300), "drill_failed_backup_unverified")

if __name__ == "__main__":
    unittest.main(verbosity=2)
