import math
import unittest

from startup_shutdown_sim import (
    HBAR,
    Inputs,
    Plant,
    casimir_energy_per_area,
    casimir_pressure,
    casimir_rho,
    cavity_mode_kz,
    ledger_gw,
    orders_short,
    run_scenario,
    seal_log,
    step,
    verify_chain,
    zero_point_energy,
)


class StartupShutdownTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_scenario()
        cls.log = cls.result["log"]
        cls.summary = cls.result["summary"]

    def phases(self):
        return [entry["phase"] for entry in self.log]

    def test_final_safe_off(self):
        self.assertEqual(self.summary["final_phase"], "SAFE_OFF")

    def test_final_gap_retracted(self):
        self.assertEqual(self.summary["final_gap_nm"], 100.0)

    def test_final_ring_stopped(self):
        self.assertEqual(self.summary["final_ring_rpm"], 0.0)

    def test_no_bubble_claim(self):
        self.assertFalse(self.summary["bubble_claim"])
        self.assertFalse(any(entry["bubble_claim"] for entry in self.log))

    def test_startup_sequence_present(self):
        phases = self.phases()
        self.assertLess(phases.index("SELF_TEST"), phases.index("STARTUP_SOLVE"))
        self.assertLess(phases.index("STARTUP_SOLVE"), phases.index("RAMP"))
        self.assertLess(phases.index("RAMP"), phases.index("HOLD_SOURCE_OPEN"))

    def test_ramp_reaches_ring_target(self):
        self.assertEqual(max(entry["ring_rpm"] for entry in self.log), 0.5)

    def test_ramp_reaches_gap_floor(self):
        self.assertEqual(min(entry["gap_nm"] for entry in self.log), 30.0)

    def test_gap_never_below_safe_floor(self):
        self.assertGreaterEqual(min(entry["gap_nm"] for entry in self.log), 30.0)

    def test_sensor_faults_hold(self):
        self.assertEqual(self.summary["sensor_fault_ticks"], 7)

    def test_sensor_fault_power_zero(self):
        for entry in self.log:
            if entry["phase"] == "HOLD_SENSOR_FAULT":
                self.assertEqual(entry["crystal_power_gw"], 0.0)

    def test_recovery_after_faults(self):
        self.assertEqual(self.summary["recovery_ticks"], 10)

    def test_vacuum_hold_present(self):
        self.assertIn("HOLD_VACUUM", self.phases())

    def test_operator_refusal_present(self):
        self.assertIn("HOLD_REFUSED", self.phases())

    def test_crystal_loss_to_19_ledger(self):
        values = [entry["ledger_gw"] for entry in self.log if entry["crystals_alive"] == 19]
        self.assertTrue(values)
        self.assertAlmostEqual(values[0], 53.067062, places=6)

    def test_crystal_loss_to_8_ledger(self):
        values = [entry["ledger_gw"] for entry in self.log if entry["crystals_alive"] == 8]
        self.assertTrue(values)
        self.assertAlmostEqual(values[0], 42.4335, places=6)

    def test_degraded_phase_present(self):
        self.assertIn("DEGRADED_CRYSTAL", self.phases())

    def test_crystals_restored_in_simulation(self):
        self.assertEqual(self.summary["final_crystals_alive"], 20)
        self.assertAlmostEqual(self.summary["ledger_gw"], 54.03375, places=6)

    def test_scram_present_and_latched(self):
        self.assertEqual(self.summary["scram_ticks"], 15)
        latch = [entry for entry in self.log if entry["event"] == "ESTOP_RELEASED_LATCH_HELD"]
        self.assertEqual(latch[0]["phase"], "SCRAM")

    def test_scram_power_zero_and_valve_isolated(self):
        for entry in self.log:
            if entry["phase"] == "SCRAM":
                self.assertEqual(entry["crystal_power_gw"], 0.0)
                self.assertEqual(entry["vacuum_valve"], "ISOLATE")

    def test_restart_after_scram_reset(self):
        phases = self.phases()
        scram_last = max(index for index, phase in enumerate(phases) if phase == "SCRAM")
        self.assertIn("SELF_TEST", phases[scram_last:])
        self.assertIn("HOLD_SOURCE_OPEN", phases[scram_last:])

    def test_normal_shutdown_present(self):
        phases = self.phases()
        self.assertLess(phases.index("SHUTDOWN"), phases.index("SAFE_OFF"))

    def test_log_chain_valid(self):
        self.assertTrue(self.summary["log_chain_valid"])
        self.assertTrue(verify_chain(self.log))

    def test_log_tamper_detected(self):
        tampered = [dict(entry) for entry in self.log]
        tampered[10]["gap_nm"] = 31.0
        self.assertFalse(verify_chain(tampered))

    def test_log_seal_round_trip(self):
        sealed = seal_log([{"tick": 0, "phase": "OFF"}, {"tick": 1, "phase": "SELF_TEST"}])
        self.assertTrue(verify_chain(sealed))

    def test_all_stop_scrams(self):
        plant = Plant(phase="HOLD_SOURCE_OPEN", gap_nm=30.0, ring_rpm=0.5)
        entry = step(plant, Inputs(all_stop=True), 0)
        self.assertEqual(entry["phase"], "SCRAM")
        self.assertEqual(entry["crystal_power_gw"], 0.0)

    def test_law_gate_refuses(self):
        plant = Plant(phase="HOLD_SOURCE_OPEN", gap_nm=30.0, ring_rpm=0.5)
        laws = [True] * 9
        laws[0] = False
        entry = step(plant, Inputs(eight_laws=laws), 0)
        self.assertEqual(entry["phase"], "HOLD_REFUSED")

    def test_future_source_socket_only_ready_path(self):
        plant = Plant(phase="RAMP", gap_nm=30.0, ring_rpm=0.5, extra_negative_rho=1.73e40)
        entry = step(plant, Inputs(), 0)
        self.assertEqual(entry["phase"], "READY")
        self.assertTrue(entry["bubble_claim"])

    def test_ledger_formula(self):
        self.assertAlmostEqual(ledger_gw(20), 54.03375, places=9)
        self.assertAlmostEqual(ledger_gw(0), 34.7, places=9)

    def test_zero_point_energy(self):
        self.assertAlmostEqual(zero_point_energy(2.0), HBAR, places=40)

    def test_cavity_mode_quantisation(self):
        self.assertAlmostEqual(cavity_mode_kz(1, 100.0), math.pi / 100e-9, places=3)
        self.assertAlmostEqual(cavity_mode_kz(2, 100.0), 2.0 * cavity_mode_kz(1, 100.0), places=3)

    def test_casimir_rho_100nm(self):
        self.assertAlmostEqual(casimir_rho(100.0), -4.333753, places=6)

    def test_casimir_rho_30nm(self):
        self.assertAlmostEqual(casimir_rho(30.0), -535.031182, places=6)

    def test_casimir_energy_density_relation(self):
        self.assertAlmostEqual(casimir_energy_per_area(100.0) / 100e-9, casimir_rho(100.0), places=9)

    def test_casimir_pressure_relation(self):
        self.assertAlmostEqual(casimir_pressure(100.0), 3.0 * casimir_rho(100.0), places=9)

    def test_casimir_gap_scaling(self):
        self.assertAlmostEqual(casimir_rho(50.0) / casimir_rho(100.0), 16.0, places=9)

    def test_orders_short_values(self):
        self.assertAlmostEqual(orders_short(100.0), 39.601182, places=6)
        self.assertAlmostEqual(orders_short(30.0), 37.509667, places=6)
        self.assertAlmostEqual(orders_short(10.0), 35.601182, places=6)

    def test_master_safe_floor_held(self):
        self.assertGreaterEqual(min(entry["gap_nm"] for entry in self.log), 30.0)

    def test_classical_solver_holds_source_open_through_tick_70(self):
        for entry in self.log:
            if entry["tick"] in (69, 70):
                self.assertEqual(entry["phase"], "HOLD_SOURCE_OPEN")
                self.assertFalse(entry["bubble_claim"])

    def test_log_has_no_external_advisory_fields(self):
        for entry in self.log:
            self.assertFalse([key for key in entry if "advisory" in key or "authority" in key])


if __name__ == "__main__":
    unittest.main(verbosity=2)
