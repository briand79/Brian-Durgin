import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "q9" / "code"))
sys.path.insert(0, str(ROOT / "q9" / "code" / "q9_phase_fault_correction_2026-12-19"))
sys.path.insert(0, str(ROOT / "plane-omega-prime" / "code" / "omega_q9_phase_advisory_2026-12-19"))

from sol_ai_lattice import SECTORS, SolAILattice
from quantum_nine_prime import advisory
from q9_phase_fault import apply_phase_fault, correct_phase_state, dual_syndrome_table, logical_phase_state
from omega_q9_phase_advisory import PHASE_CLEAN, PHASE_UNKNOWN, Proposal, enrolled_system, signed


class SimulationBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.lattice = SolAILattice()
        self.record = self.lattice.tick({name: 1.0 for name in SECTORS})
        self.system = enrolled_system()

    def execute_report(self, report):
        probe = Proposal("simulation boundary", 96)
        advice = self.system.q9.advise_from_report(probe, report)
        proposal = Proposal(probe.name, probe.act, phase_status=advice["phase_status"])
        result = self.system.execute(proposal, signed(self.system, 96, proposal, 1))
        return advice, result

    def test_q9_phase_results_require_an_explicit_interface(self):
        units, _ = logical_phase_state((1, 2, 3, 4))
        single = apply_phase_fault(units, 0, 1)
        double = apply_phase_fault(single, 4, 1)
        table = dual_syndrome_table()
        statuses = [correct_phase_state(state, table)[1] for state in (units, single, double)]
        self.assertEqual(statuses, ["CLEAN", "CORRECTED_SINGLE_PHASE", "DETECTED_UNCORRECTABLE"])

        for status in statuses:
            with self.subTest(status=status):
                advice, result = self.execute_report({"status": status})
                self.assertEqual(advice["phase_status"], PHASE_UNKNOWN)
                self.assertTrue(advice["blocks_execution"])
                self.assertFalse(advice["authority"])
                self.assertFalse(result.allowed)
                self.assertTrue(any("fail closed" in reason for reason in result.reasons))
        self.assertEqual(self.system.executed, [])

    def test_lattice_and_q9_advisories_are_not_phase_reports(self):
        q9_report = advisory([1.0] * 9)
        self.assertTrue(q9_report["advisory_only"])
        self.assertFalse(q9_report["physical_chip"])
        self.assertEqual(self.record["all_stop_request"], 0)
        self.assertEqual(
            self.lattice.proposal_gate(
                self.record, votes=7, operator_chip_present=True,
                operator_approved=True, signature_valid=True,
            ),
            "OPERATOR_APPROVED_EXECUTION_PERMITTED",
        )
        for report in (self.record, q9_report):
            with self.subTest(report=report):
                advice, result = self.execute_report(report)
                self.assertEqual(advice["phase_status"], PHASE_UNKNOWN)
                self.assertFalse(result.allowed)
        self.assertEqual(self.system.executed, [])

    def test_explicit_plane_phase_report_is_accepted_by_the_harness(self):
        advice, result = self.execute_report({"status": PHASE_CLEAN})
        self.assertEqual(advice["phase_status"], PHASE_CLEAN)
        self.assertFalse(advice["authority"])
        self.assertTrue(result.allowed)
        self.assertFalse(self.system.executed[0]["q9_authority"])
        self.assertEqual(self.record["all_stop_request"], 0)


if __name__ == "__main__":
    unittest.main()
