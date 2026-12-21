import unittest
from act_lifecycle import Lattice, Reject, SimulatedSigner


def small():
    lattice = Lattice()
    for act in (1, 8, 16, 96, 168, 216, 246, 255):
        lattice.enrol(act, SimulatedSigner("test-act-" + str(act)))
    return lattice


class TestStickyFaultLatch(unittest.TestCase):
    def test_register_fault_latches_and_blocks_act(self):
        lattice = small()
        result = lattice.register_fault(8, 1)
        self.assertEqual(result["sticky_faults"], [1])
        self.assertEqual(lattice.sticky_faults[8], (1,))
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "f1", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)
        other = lattice.make_envelope(16, 96, "STATUS", "x", "f2", 0, 5)
        self.assertEqual(lattice.submit(other, 1)["payload"], "x")

    def test_register_fault_accumulates_laws_0_and_1(self):
        lattice = small()
        lattice.register_fault(8, 1)
        lattice.register_fault(8, 0)
        self.assertEqual(lattice.sticky_faults[8], (0, 1))

    def test_register_fault_rejects_non_sticky_laws(self):
        lattice = small()
        for law in (2, 3, 4, 5, 6, 7, 8):
            with self.assertRaises(Reject):
                lattice.register_fault(8, law)
        self.assertEqual(lattice.sticky_faults, {})

    def test_register_fault_rejects_unenrolled_act(self):
        lattice = small()
        with self.assertRaises(Reject):
            lattice.register_fault(42, 0)
        with self.assertRaises(Reject):
            lattice.register_fault(0, 0)

    def test_envelope_law_violation_gate_does_not_latch_fault(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "g1", 0, 5, law_violations=(1,))
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)
        self.assertEqual(lattice.sticky_faults, {})
        good = lattice.make_envelope(8, 16, "STATUS", "x", "g1", 0, 5)
        self.assertEqual(lattice.submit(good, 1)["payload"], "x")


class TestOperatorReset(unittest.TestCase):
    def test_operator_reset_fails_to_clear_sticky_fault(self):
        lattice = small()
        lattice.register_fault(8, 0)
        result = lattice.operator_reset()
        self.assertEqual(result["sticky_faults_held"], {8: [0]})
        self.assertEqual(lattice.sticky_faults[8], (0,))
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "o1", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)

    def test_operator_reset_clears_transient_state_only(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "o2", 0, 5)
        lattice.submit(envelope, 1)
        lattice.barrier.tick(("markets", "banking"))
        self.assertTrue(lattice.barrier.tripped)
        self.assertEqual(lattice.session[8], 1)
        result = lattice.operator_reset()
        self.assertEqual(result["cleared_transient"]["session_acts"], 1)
        self.assertTrue(result["cleared_transient"]["barrier_tripped"])
        self.assertEqual(lattice.session, {})
        self.assertFalse(lattice.barrier.tripped)
        self.assertEqual(len(lattice.ledger), 1)
        replay = lattice.make_envelope(8, 16, "STATUS", "x", "o2", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(replay, 1)

    def test_operator_reset_holds_all_stop_and_zeroize(self):
        lattice = small()
        stop = lattice.make_envelope(8, 16, "ALL_STOP", "stop", "o3", 0, 5)
        lattice.submit(stop, 1, quorum_votes=7)
        self.assertTrue(lattice.stopped)
        self.assertTrue(lattice.zeroized)
        result = lattice.operator_reset()
        self.assertTrue(result["all_stop_held"])
        self.assertTrue(result["zeroized_held"])
        self.assertTrue(lattice.stopped)
        self.assertTrue(all(signer.zeroized for signer in lattice.enrolled.values()))
        with self.assertRaises(Reject):
            envelope = lattice.make_envelope(16, 96, "STATUS", "x", "o4", 0, 5)
            lattice.submit(envelope, 1)


class TestQuorumReset(unittest.TestCase):
    def test_quorum_reset_clears_sticky_fault(self):
        lattice = small()
        lattice.register_fault(8, 1)
        result = lattice.quorum_reset([1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(result["cleared_sticky_faults"], {8: [1]})
        self.assertEqual(lattice.sticky_faults, {})
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "q1", 0, 5)
        self.assertEqual(lattice.submit(envelope, 1)["payload"], "x")

    def test_quorum_reset_short_of_seven_rejected(self):
        lattice = small()
        lattice.register_fault(8, 0)
        with self.assertRaises(Reject):
            lattice.quorum_reset([1, 2, 3, 4, 5, 6])
        self.assertEqual(lattice.sticky_faults[8], (0,))
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "q2", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)

    def test_quorum_reset_counts_distinct_stewards_only(self):
        lattice = small()
        lattice.register_fault(8, 0)
        with self.assertRaises(Reject):
            lattice.quorum_reset([1, 1, 2, 3, 4, 5, 6])
        self.assertEqual(lattice.sticky_faults[8], (0,))
        result = lattice.quorum_reset([11, 10, 9, 8, 7, 6, 5, 5])
        self.assertEqual(result["approvals"], 7)
        self.assertEqual(lattice.sticky_faults, {})

    def test_quorum_reset_rejects_invalid_steward_ids(self):
        lattice = small()
        for approvals in ([0, 1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6, 12], [1, 2, 3, 4, 5, 6, True], [1, 2, 3, 4, 5, 6, "7"]):
            with self.assertRaises(Reject):
                lattice.quorum_reset(approvals)

    def test_quorum_reset_clears_all_stop_and_reprovisions(self):
        lattice = small()
        stop = lattice.make_envelope(8, 16, "ALL_STOP", "stop", "q3", 0, 5)
        lattice.submit(stop, 1, quorum_votes=11)
        self.assertTrue(lattice.stopped)
        self.assertTrue(all(signer.zeroized for signer in lattice.enrolled.values()))
        result = lattice.quorum_reset([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
        self.assertTrue(result["all_stop_cleared"])
        self.assertTrue(result["zeroize_cleared"])
        self.assertFalse(lattice.stopped)
        self.assertFalse(lattice.zeroized)
        self.assertTrue(all(not signer.zeroized for signer in lattice.enrolled.values()))
        self.assertEqual(result["ledger_entries_held"], 1)
        envelope = lattice.make_envelope(16, 96, "STATUS", "back", "q4", 0, 5)
        self.assertEqual(lattice.submit(envelope, 1)["payload"], "back")

    def test_quorum_reset_preserves_ledger_and_replay_protection(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "q5", 0, 5)
        lattice.submit(envelope, 1)
        lattice.register_fault(16, 1)
        lattice.quorum_reset([1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(len(lattice.ledger), 1)
        self.assertTrue(lattice.verify_ledger())
        replay = lattice.make_envelope(8, 16, "STATUS", "x", "q5", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(replay, 1)

    def test_full_reset_split_sequence(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "run", "s1", 0, 5)
        self.assertEqual(lattice.submit(envelope, 1)["payload"], "run")
        lattice.register_fault(8, 0)
        blocked = lattice.make_envelope(8, 16, "STATUS", "x", "s2", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(blocked, 1)
        lattice.operator_reset()
        with self.assertRaises(Reject):
            lattice.submit(blocked, 1)
        with self.assertRaises(Reject):
            lattice.quorum_reset([1, 2, 3])
        lattice.quorum_reset([1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(lattice.submit(blocked, 1)["payload"], "x")


if __name__ == "__main__":
    unittest.main(verbosity=2)
