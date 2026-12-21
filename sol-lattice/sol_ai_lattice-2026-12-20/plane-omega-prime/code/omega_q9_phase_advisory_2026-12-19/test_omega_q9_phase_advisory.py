import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from omega_q9_phase_advisory import (
    LAW_ORDER,
    PHASE_BLOCKING,
    PHASE_CLEAN,
    PHASE_CORRECTED,
    PHASE_DETECTED_UNCORRECTABLE,
    PHASE_PASSING,
    PHASE_STATUSES,
    PHASE_UNKNOWN,
    Envelope,
    OmegaQ9PhaseHarness,
    Proposal,
    attempt,
    enrolled_system,
    law_gate,
    make_key,
    normalise_phase_status,
    phase_report_status,
    run_scenarios,
    run_seeded_trials,
    sign_envelope,
    signed,
)


class TestPhaseInterface(unittest.TestCase):
    def test_status_values_exact(self):
        self.assertEqual(PHASE_STATUSES, ("PHASE_CLEAN", "PHASE_CORRECTED", "PHASE_DETECTED_UNCORRECTABLE", "PHASE_UNKNOWN"))

    def test_passing_and_blocking_partition(self):
        self.assertEqual(set(PHASE_PASSING) | set(PHASE_BLOCKING), set(PHASE_STATUSES))
        self.assertEqual(set(PHASE_PASSING) & set(PHASE_BLOCKING), set())

    def test_normalise_valid_statuses_unchanged(self):
        for status in PHASE_STATUSES:
            self.assertEqual(normalise_phase_status(status), status)

    def test_normalise_invalid_becomes_unknown(self):
        self.assertEqual(normalise_phase_status("PHASE_OK"), PHASE_UNKNOWN)
        self.assertEqual(normalise_phase_status(None), PHASE_UNKNOWN)
        self.assertEqual(normalise_phase_status(""), PHASE_UNKNOWN)

    def test_report_status_mapping(self):
        self.assertEqual(phase_report_status({"status": PHASE_CORRECTED}), PHASE_CORRECTED)
        self.assertEqual(phase_report_status({"status": "bogus"}), PHASE_UNKNOWN)
        self.assertEqual(phase_report_status({}), PHASE_UNKNOWN)
        self.assertEqual(phase_report_status(None), PHASE_UNKNOWN)

    def test_advisory_shape(self):
        system = enrolled_system()
        advice = system.q9.advise(Proposal("probe", 246, phase_status=PHASE_CLEAN))
        self.assertTrue(advice["advisory_only"])
        self.assertFalse(advice["authority"])
        self.assertFalse(advice["physical_qubit"])
        self.assertFalse(advice["qkd"])
        self.assertFalse(advice["qrng"])
        self.assertEqual(len(advice["unit_states"]), 9)
        self.assertEqual(system.q9.state_space(), 387420489)

    def test_advisory_blocking_flags(self):
        system = enrolled_system()
        for status in PHASE_PASSING:
            advice = system.q9.advise(Proposal("probe", 246, phase_status=status))
            self.assertFalse(advice["blocks_execution"])
        for status in PHASE_BLOCKING:
            advice = system.q9.advise(Proposal("probe", 246, phase_status=status))
            self.assertTrue(advice["blocks_execution"])


class TestLawOrder(unittest.TestCase):
    def test_law_order_exact(self):
        self.assertEqual(LAW_ORDER, (0, 1, 2, 4, 5, 6, 7, 8, 3))

    def test_law3_evaluated_last(self):
        proposal = Proposal("order", 96, earth_harm=1, life_harm=1, data_tampered=True, self_preservation=True)
        reasons = law_gate(proposal).reasons
        self.assertLess(reasons.index("Law 0 earth harm"), reasons.index("Law 4 information integrity"))
        self.assertLess(reasons.index("Law 4 information integrity"), reasons.index("Law 3 cannot override Laws 0 to 2"))
        self.assertEqual(reasons[-1], "Law 3 cannot override Laws 0 to 2")

    def test_clean_proposal_passes_laws(self):
        self.assertTrue(law_gate(Proposal("clean", 96)).allowed)


class TestPhaseGateMatrix(unittest.TestCase):
    def test_clean_noncritical_executes(self):
        system, proposal, result = attempt(PHASE_CLEAN, False)
        self.assertTrue(result.allowed)
        self.assertEqual(system.executed[0]["phase_status"], PHASE_CLEAN)

    def test_clean_critical_executes_with_quorum(self):
        system, proposal, result = attempt(PHASE_CLEAN, True)
        self.assertTrue(result.allowed)

    def test_corrected_noncritical_executes(self):
        system, proposal, result = attempt(PHASE_CORRECTED, False)
        self.assertTrue(result.allowed)

    def test_corrected_critical_executes_with_quorum(self):
        system, proposal, result = attempt(PHASE_CORRECTED, True)
        self.assertTrue(result.allowed)

    def test_uncorrectable_noncritical_denied(self):
        system, proposal, result = attempt(PHASE_DETECTED_UNCORRECTABLE, False)
        self.assertFalse(result.allowed)
        self.assertEqual(system.executed, [])
        self.assertTrue(any("fail closed" in reason for reason in result.reasons))

    def test_uncorrectable_critical_denied(self):
        system, proposal, result = attempt(PHASE_DETECTED_UNCORRECTABLE, True)
        self.assertFalse(result.allowed)
        self.assertEqual(system.executed, [])

    def test_unknown_noncritical_denied(self):
        system, proposal, result = attempt(PHASE_UNKNOWN, False)
        self.assertFalse(result.allowed)
        self.assertEqual(system.executed, [])

    def test_unknown_critical_denied(self):
        system, proposal, result = attempt(PHASE_UNKNOWN, True)
        self.assertFalse(result.allowed)
        self.assertEqual(system.executed, [])

    def test_blocking_denial_is_ledgered_with_reason(self):
        system, proposal, result = attempt(PHASE_UNKNOWN, False)
        denied_entries = [entry for entry in system.ledger.entries if entry["kind"] == "denied"]
        self.assertEqual(len(denied_entries), 1)
        self.assertEqual(denied_entries[0]["detail"]["phase_status"], PHASE_UNKNOWN)
        self.assertTrue(any("fail closed" in reason for reason in denied_entries[0]["detail"]["reasons"]))
        self.assertTrue(system.ledger.verify())

    def test_invalid_status_string_denied_as_unknown(self):
        system, proposal, result = attempt("PHASE_SOMETHING_ELSE", True)
        self.assertFalse(result.allowed)


class TestFlipAndAdvisoryOnlyProofs(unittest.TestCase):
    def test_flip_only_phase_flips_passing_act_to_denied(self):
        system = enrolled_system()
        base = Proposal("flip case", 96, critical=True, phase_status=PHASE_CLEAN)
        self.assertTrue(system.execute(base, signed(system, 96, base, 1)).allowed)
        other = enrolled_system()
        flipped = Proposal("flip case", 96, critical=True, phase_status=PHASE_DETECTED_UNCORRECTABLE)
        result = other.execute(flipped, signed(other, 96, flipped, 1))
        self.assertFalse(result.allowed)
        self.assertEqual(other.executed, [])

    def test_flip_clean_to_unknown_denies_noncritical(self):
        system, proposal, result = attempt(PHASE_CLEAN, False)
        self.assertTrue(result.allowed)
        other, other_proposal, other_result = attempt(PHASE_UNKNOWN, False)
        self.assertFalse(other_result.allowed)

    def test_clean_phase_alone_law_failure_never_executes(self):
        system, proposal, result = attempt(PHASE_CLEAN, False, extra={"earth_harm": 2})
        self.assertFalse(result.allowed)
        self.assertEqual(system.executed, [])
        system, proposal, result = attempt(PHASE_CORRECTED, False, extra={"data_tampered": True})
        self.assertFalse(result.allowed)
        self.assertEqual(system.executed, [])

    def test_clean_phase_alone_quorum_failure_never_executes(self):
        system = enrolled_system()
        proposal = Proposal("quorum case", 96, critical=True, phase_status=PHASE_CLEAN)
        envelope = signed(system, 96, proposal, 1, votes=(1, 2, 3, 4, 5, 6))
        self.assertFalse(system.execute(proposal, envelope).allowed)
        self.assertEqual(system.executed, [])

    def test_phase_mismatch_between_proposal_and_envelope_denied(self):
        system = enrolled_system()
        proposal = Proposal("mismatch case", 96, phase_status=PHASE_CLEAN)
        envelope = signed(system, 96, proposal, 1)
        envelope.phase_status = PHASE_CORRECTED
        self.assertFalse(system.execute(proposal, envelope).allowed)


class TestEnvelopeStopZeroize(unittest.TestCase):
    def test_missing_user_supply_key_fails_closed(self):
        system = OmegaQ9PhaseHarness()
        self.assertFalse(system.enroll(8, None).allowed)
        self.assertFalse(system.enroll(8, b"short").allowed)
        self.assertTrue(system.enroll(8, make_key("8")).allowed)

    def test_unenrolled_sender_denied(self):
        system = enrolled_system()
        proposal = Proposal("unenrolled case", 20, phase_status=PHASE_CLEAN)
        envelope = Envelope(20, proposal.name, 1, 0, 10, False, (), PHASE_CLEAN)
        sign_envelope(envelope, make_key("20"))
        self.assertFalse(system.execute(proposal, envelope).allowed)

    def test_forged_tag_denied_even_when_phase_clean(self):
        system = enrolled_system()
        proposal = Proposal("forged case", 16, phase_status=PHASE_CLEAN)
        envelope = signed(system, 16, proposal, 1)
        envelope.tag = "0" * 64
        self.assertFalse(system.execute(proposal, envelope).allowed)

    def test_replay_denied(self):
        system = enrolled_system()
        proposal = Proposal("replay case", 16, phase_status=PHASE_CORRECTED)
        envelope = signed(system, 16, proposal, 1)
        self.assertTrue(system.execute(proposal, envelope).allowed)
        self.assertFalse(system.execute(proposal, envelope).allowed)

    def test_all_stop_overrides_every_phase_status(self):
        for status in PHASE_STATUSES:
            system = enrolled_system()
            system.all_stop((1, 2, 3, 4, 5, 6, 7))
            proposal = Proposal("stopped case", 96, phase_status=status)
            self.assertFalse(system.execute(proposal, signed(system, 96, proposal, 1)).allowed)
            self.assertEqual(system.executed, [])

    def test_all_stop_needs_quorum(self):
        system = enrolled_system()
        self.assertFalse(system.all_stop((1, 2, 3)).allowed)
        self.assertFalse(system.stopped)

    def test_zeroize_blocks_and_requires_reenrolment(self):
        system = enrolled_system()
        self.assertTrue(system.zeroize((1, 2, 3, 4, 5, 6, 7)).allowed)
        self.assertEqual(system.enrolled, {})
        proposal = Proposal("zeroized case", 96, phase_status=PHASE_CLEAN)
        envelope = Envelope(96, proposal.name, 1, 0, 10, False, (), PHASE_CLEAN)
        self.assertFalse(system.execute(proposal, envelope).allowed)
        self.assertFalse(system.restart((1, 2, 3, 4, 5, 6, 7)).allowed)
        for act in range(1, 8):
            system.enroll(act, make_key("reenroll " + str(act)))
        self.assertTrue(system.restart((1, 2, 3, 4, 5, 6, 7)).allowed)

    def test_ledger_tamper_detected(self):
        system, proposal, result = attempt(PHASE_CLEAN, False)
        self.assertTrue(system.ledger.verify())
        system.ledger.entries[-1]["detail"] = {"action": "tampered"}
        self.assertFalse(system.ledger.verify())

    def test_zero_barrier_is_advisory_only(self):
        system = enrolled_system()
        barrier = system.zero_barrier.evaluate({"markets": 0.99, "banking": 0.95})
        self.assertTrue(barrier["advisory_only"])
        self.assertFalse(barrier["authority"])
        self.assertEqual(barrier["state"], "tripped")


class TestHarnessRuns(unittest.TestCase):
    def test_scenarios_all_pass(self):
        results = run_scenarios()
        self.assertEqual(results["scenario_pass"], results["scenario_count"])
        self.assertGreaterEqual(results["scenario_count"], 20)

    def test_seeded_trials_no_violations(self):
        report = run_seeded_trials(trials=500, seed=7)
        self.assertEqual(report["executed"] + report["denied"], 500)
        self.assertEqual(report["invariant_violations"], 0)
        self.assertTrue(report["ledger_valid"])
        self.assertTrue(report["invariants"]["all_pass"])
        self.assertEqual(set(report["executed_by_phase"]) - set(PHASE_PASSING), set())

    def test_seeded_trials_deterministic(self):
        first = run_seeded_trials(trials=200, seed=42)
        second = run_seeded_trials(trials=200, seed=42)
        self.assertEqual(first, second)

    def test_full_seeded_batch_accounts_for_every_trial(self):
        report = run_seeded_trials()
        self.assertEqual(report["trials"], 2000)
        self.assertEqual(report["seed"], 20261219)
        self.assertEqual(report["executed"] + report["denied"], 2000)
        self.assertEqual(report["invariant_violations"], 0)

    def test_invariants(self):
        checks = enrolled_system().invariants()
        self.assertTrue(checks["all_pass"])
        self.assertTrue(checks["no_blocking_phase_executed"])
        self.assertTrue(checks["law_order_exact"])


if __name__ == "__main__":
    unittest.main()
