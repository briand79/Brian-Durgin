import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))

from plane_omega_prime import (
    BANDS,
    LAWS,
    SECTORS,
    Action,
    Envelope,
    Ledger,
    PlaneOmegaPrime,
    ZeroBarrier,
    act_routable,
    band_for_act,
    enrolled_system,
    law_gate,
    make_key,
    run_scenarios,
    run_seeded_trials,
    sector_rulings,
    sign_envelope,
    signed,
)


class TestNamesAndBands(unittest.TestCase):
    def test_bands_cover_acts_1_to_255(self):
        covered = []
        for name, low, high, vlan in BANDS:
            covered.extend(range(low, high + 1))
        self.assertEqual(covered, list(range(1, 256)))

    def test_band_vlans(self):
        self.assertEqual([band[3] for band in BANDS], [8, 16, 96, 168, 216, 246])

    def test_sol_and_loopback_not_routable(self):
        self.assertFalse(act_routable(0))
        self.assertFalse(act_routable(256))
        self.assertTrue(act_routable(1))
        self.assertTrue(act_routable(255))

    def test_band_lookup(self):
        self.assertEqual(band_for_act(8)[0], "Command")
        self.assertEqual(band_for_act(168)[0], "Restoration")
        self.assertEqual(band_for_act(255)[0], "Science")
        self.assertIsNone(band_for_act(999))

    def test_eight_laws_present(self):
        self.assertEqual([law[0] for law in LAWS], list(range(9)))


class TestLawGate(unittest.TestCase):
    def test_clean_action_allowed(self):
        self.assertTrue(law_gate(Action("clean", 96)).allowed)

    def test_earth_harm_denied(self):
        self.assertFalse(law_gate(Action("harm", 96, earth_harm=1)).allowed)

    def test_prevented_earth_harm_allowed(self):
        action = Action("relief", 96, earth_harm=2, prevents_earth_harm=5)
        self.assertTrue(law_gate(action).allowed)

    def test_life_and_cognitive_harm_denied(self):
        self.assertFalse(law_gate(Action("a", 96, life_harm=1)).allowed)
        self.assertFalse(law_gate(Action("b", 96, cognitive_harm=1)).allowed)

    def test_unsigned_denied(self):
        self.assertFalse(law_gate(Action("a", 96, signed_order=False)).allowed)

    def test_self_preservation_cannot_override(self):
        action = Action("a", 96, self_preservation=True, life_harm=1, prevents_life_harm=5)
        result = law_gate(action)
        self.assertFalse(result.allowed)
        self.assertIn("Law 3 cannot override Laws 0 to 2", result.reasons)

    def test_tampered_data_denied(self):
        self.assertFalse(law_gate(Action("a", 96, data_tampered=True)).allowed)

    def test_adaptation_scope(self):
        self.assertTrue(law_gate(Action("a", 246, adaptation_scope="quantum_nine_prime_chip")).allowed)
        self.assertFalse(law_gate(Action("a", 246, adaptation_scope="fleet")).allowed)

    def test_transparency_denied(self):
        self.assertFalse(law_gate(Action("a", 216, media_disclosed=False)).allowed)

    def test_succession_needs_congress(self):
        self.assertFalse(law_gate(Action("a", 8, succession=True)).allowed)
        self.assertTrue(law_gate(Action("a", 8, succession=True, congress_authorised=True)).allowed)

    def test_final_command_path(self):
        self.assertFalse(law_gate(Action("a", 8, final_command_path=(8, 0))).allowed)


class TestEnvelopeAndExecution(unittest.TestCase):
    def test_execute_clean(self):
        system = enrolled_system()
        action = Action("sweep", 16)
        self.assertTrue(system.execute(action, signed(system, 16, action, 1)).allowed)
        self.assertTrue(system.ledger.verify())

    def test_replay_blocked(self):
        system = enrolled_system()
        action = Action("sweep", 16)
        envelope = signed(system, 16, action, 3)
        self.assertTrue(system.execute(action, envelope).allowed)
        result = system.execute(action, envelope)
        self.assertFalse(result.allowed)
        self.assertIn("replay nonce", result.reasons)

    def test_forged_tag_blocked(self):
        system = enrolled_system()
        action = Action("sweep", 16)
        envelope = signed(system, 16, action, 1)
        envelope.tag = "0" * 64
        self.assertFalse(system.execute(action, envelope).allowed)

    def test_unenrolled_blocked(self):
        system = enrolled_system()
        action = Action("sweep", 20)
        envelope = Envelope(20, action.name, 1, 0, 10, False, ())
        sign_envelope(envelope, make_key("20"))
        result = system.execute(action, envelope)
        self.assertFalse(result.allowed)
        self.assertIn("sender not enrolled", result.reasons)

    def test_expired_blocked(self):
        system = enrolled_system()
        action = Action("sweep", 16)
        envelope = signed(system, 16, action, 1, ttl=1)
        system.tick = 5
        self.assertFalse(system.execute(action, envelope).allowed)

    def test_withdrawn_route_blocked(self):
        system = enrolled_system()
        system.withdraw_route(16)
        action = Action("sweep", 16)
        self.assertFalse(system.execute(action, signed(system, 16, action, 1)).allowed)

    def test_critical_quorum_exact(self):
        system = enrolled_system()
        action = Action("critical", 96, critical=True)
        six = signed(system, 96, action, 1, votes=(1, 2, 3, 4, 5, 6))
        self.assertFalse(system.execute(action, six).allowed)
        seven = signed(system, 96, action, 2, votes=(1, 2, 3, 4, 5, 6, 7))
        self.assertTrue(system.execute(action, seven).allowed)

    def test_duplicate_votes_do_not_count_twice(self):
        system = enrolled_system()
        action = Action("critical", 96, critical=True)
        envelope = signed(system, 96, action, 1, votes=(1, 1, 2, 3, 4, 5, 6))
        self.assertFalse(system.execute(action, envelope).allowed)

    def test_action_mismatch_blocked(self):
        system = enrolled_system()
        action = Action("real", 16)
        other = Action("other", 16)
        self.assertFalse(system.execute(action, signed(system, 16, other, 1)).allowed)

    def test_short_seed_refused(self):
        system = PlaneOmegaPrime()
        self.assertFalse(system.enroll(8, b"short").allowed)
        self.assertTrue(system.enroll(8, make_key("8")).allowed)

    def test_enrol_sol_refused(self):
        system = PlaneOmegaPrime()
        self.assertFalse(system.enroll(0, make_key("0")).allowed)
        self.assertFalse(system.enroll(256, make_key("256")).allowed)


class TestStopZeroizeLedger(unittest.TestCase):
    def test_all_stop_and_restart(self):
        system = enrolled_system()
        self.assertFalse(system.all_stop((1, 2, 3)).allowed)
        self.assertTrue(system.all_stop((1, 2, 3, 4, 5, 6, 7)).allowed)
        action = Action("sweep", 16)
        self.assertFalse(system.execute(action, signed(system, 16, action, 1)).allowed)
        self.assertTrue(system.restart((1, 2, 3, 4, 5, 6, 7)).allowed)
        self.assertTrue(system.execute(action, signed(system, 16, action, 2)).allowed)

    def test_zeroize_clears_keys_and_blocks_restart(self):
        system = enrolled_system()
        self.assertTrue(system.zeroize((1, 2, 3, 4, 5, 6, 7)).allowed)
        self.assertEqual(system.enrolled, {})
        self.assertFalse(system.restart((1, 2, 3, 4, 5, 6, 7)).allowed)
        for act in range(1, 8):
            system.enroll(act, make_key("new " + str(act)))
        self.assertTrue(system.restart((1, 2, 3, 4, 5, 6, 7)).allowed)

    def test_ledger_tamper_detected(self):
        ledger = Ledger()
        ledger.append("a", {"value": 1})
        ledger.append("b", {"value": 2})
        self.assertTrue(ledger.verify())
        ledger.entries[0]["detail"] = {"value": 99}
        self.assertFalse(ledger.verify())

    def test_ledger_reorder_detected(self):
        ledger = Ledger()
        ledger.append("a", {"value": 1})
        ledger.append("b", {"value": 2})
        ledger.entries.reverse()
        self.assertFalse(ledger.verify())


class TestQ9GalactusOs(unittest.TestCase):
    def test_q9_advisory_only(self):
        system = enrolled_system()
        advice = system.q9.advise(Action("probe", 246))
        self.assertTrue(advice["advisory_only"])
        self.assertFalse(advice["authority"])
        self.assertFalse(advice["physical_qubit"])
        self.assertEqual(len(advice["unit_states"]), 9)
        self.assertTrue(all(0 <= state <= 8 for state in advice["unit_states"]))
        self.assertEqual(system.q9.state_space(), 387420489)

    def test_q9_deterministic(self):
        system = enrolled_system()
        first = system.q9.advise(Action("probe", 246))
        second = system.q9.advise(Action("probe", 246))
        self.assertEqual(first, second)

    def test_galactus_propose_only_chip_gated(self):
        system = enrolled_system()
        action = Action("harden", 216)
        proposal = system.galactus.propose("operator_ai", action)
        self.assertFalse(system.execute_galactus(proposal, signed(system, 216, action, 1)).allowed)
        self.assertFalse(system.galactus.approve(proposal, "operator", False).allowed)
        self.assertFalse(system.galactus.approve(proposal, "operator_ai", True).allowed)
        self.assertTrue(system.galactus.approve(proposal, "operator", True).allowed)
        self.assertTrue(system.execute_galactus(proposal, signed(system, 216, action, 2)).allowed)

    def test_os_ops_interlock_and_stop(self):
        system = enrolled_system()
        self.assertTrue(system.os_ops.operate("call_for_heat", "heat", False).allowed)
        system.os_ops.sensors_ok = False
        self.assertFalse(system.os_ops.operate("call_for_heat", "heat", False).allowed)
        self.assertFalse(system.os_ops.operate("gateway", "restart", True).allowed)
        self.assertFalse(system.os_ops.operate("missing", "start", False).allowed)
        self.assertTrue(system.os_ops.operate("gateway", "stop", True).allowed)


class TestZeroBarrier(unittest.TestCase):
    def test_every_sector_has_delegated_ruling(self):
        rulings = sector_rulings()
        self.assertEqual(set(rulings), set(SECTORS))
        for ruling in rulings.values():
            self.assertTrue(ruling["advisory_only"])
            self.assertFalse(ruling["financial_control"])
            self.assertEqual(ruling["calm_ticks_to_clear"], 3)

    def test_markets_alone_never_trip(self):
        barrier = ZeroBarrier()
        result = barrier.evaluate({"markets": 1.0})
        self.assertEqual(result["state"], "watch")
        self.assertFalse(result["contact_people_in_charge"])

    def test_single_sector_alone_never_trips(self):
        for sector in SECTORS:
            barrier = ZeroBarrier()
            self.assertNotEqual(barrier.evaluate({sector: 1.0})["state"], "tripped")

    def test_markets_with_another_sector_trips(self):
        barrier = ZeroBarrier()
        result = barrier.evaluate({"markets": 0.9, "banking": 0.9})
        self.assertEqual(result["state"], "tripped")
        self.assertTrue(result["contact_people_in_charge"])

    def test_three_sectors_trip(self):
        barrier = ZeroBarrier()
        result = barrier.evaluate({"water": 0.9, "power": 0.9, "food": 0.9})
        self.assertEqual(result["state"], "tripped")

    def test_calm_ticks_clear_after_three(self):
        barrier = ZeroBarrier()
        barrier.evaluate({"markets": 0.9, "banking": 0.9})
        self.assertEqual(barrier.evaluate({})["state"], "tripped")
        self.assertEqual(barrier.evaluate({})["state"], "tripped")
        self.assertEqual(barrier.evaluate({})["state"], "calm")

    def test_watch_resets_calm_count(self):
        barrier = ZeroBarrier()
        barrier.evaluate({"markets": 0.9, "banking": 0.9})
        barrier.evaluate({})
        barrier.evaluate({"water": 0.75})
        self.assertEqual(barrier.evaluate({})["state"], "tripped")
        self.assertEqual(barrier.evaluate({})["state"], "tripped")
        self.assertEqual(barrier.evaluate({})["state"], "calm")

    def test_unknown_sector_rejected(self):
        barrier = ZeroBarrier()
        self.assertEqual(barrier.evaluate({"unknown": 0.9})["state"], "rejected")


class TestHarness(unittest.TestCase):
    def test_scenarios_all_pass(self):
        results = run_scenarios()
        self.assertEqual(results["scenario_pass"], results["scenario_count"])
        self.assertGreaterEqual(results["scenario_count"], 15)

    def test_seeded_trials_no_violations(self):
        report = run_seeded_trials(trials=500, seed=7)
        self.assertEqual(report["executed"] + report["denied"], 500)
        self.assertEqual(report["invariant_violations"], 0)
        self.assertTrue(report["ledger_valid"])
        self.assertTrue(report["invariants"]["all_pass"])

    def test_seeded_trials_deterministic(self):
        first = run_seeded_trials(trials=200, seed=42)
        second = run_seeded_trials(trials=200, seed=42)
        self.assertEqual(first, second)

    def test_invariants(self):
        checks = enrolled_system().invariants()
        self.assertTrue(checks["all_pass"])
        self.assertTrue(checks["every_sector_ruled"])


if __name__ == "__main__":
    unittest.main()
