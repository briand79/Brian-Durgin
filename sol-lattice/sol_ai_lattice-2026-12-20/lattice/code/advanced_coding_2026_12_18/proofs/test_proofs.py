import unittest
from fractions import Fraction

from fuzz import run_fuzz
from proofs import EXAMPLE_VALID_QUORUM_MASK
from proofs import FinalDeniedLatch
from proofs import Ledger
from proofs import act_decision
from proofs import c9
from proofs import c9_exact
from proofs import envelope_decision
from proofs import law_gate
from proofs import quorum_ok
from proofs import run_all_proofs
from proofs import verify_entries


def valid_envelope():
    return {"aead_ok": True, "signature_ok": True, "now": 100, "expires_at": 200, "nonce": "n1", "seen_nonces": set(), "act": 1, "violated": set(), "effects_auth": True, "quorum_mask": EXAMPLE_VALID_QUORUM_MASK, "critical": True, "final_denied": False}


class TestProofs(unittest.TestCase):
    def test_quorum_exact_count(self):
        passed = sum(1 for mask in range(2048) if quorum_ok(mask))
        self.assertEqual(passed, 562)
        self.assertTrue(quorum_ok(EXAMPLE_VALID_QUORUM_MASK))
        self.assertTrue(quorum_ok((1 << 7) - 1))
        self.assertFalse(quorum_ok((1 << 6) - 1))

    def test_law_order_and_law3_last(self):
        self.assertEqual(law_gate({3, 2, 0}, True), (False, 0, "law_violation"))
        self.assertEqual(law_gate({3, 2}, True), (False, 2, "law_violation"))
        self.assertEqual(law_gate({3, 8}, True), (False, 8, "law_violation"))
        self.assertEqual(law_gate({3}, True), (False, 3, "law_violation"))
        self.assertEqual(law_gate(set(), True), (True, None, "accept"))
        self.assertEqual(law_gate(set(), False), (False, None, "effects_auth_required"))

    def test_acts(self):
        self.assertEqual(act_decision(0), "reject")
        self.assertEqual(act_decision(1), "accept")
        self.assertEqual(act_decision(255), "accept")
        self.assertEqual(act_decision(256), "loopback")
        self.assertEqual(act_decision(257), "reject")
        self.assertEqual(act_decision(-1), "reject")

    def test_latch_clear_requires_all_three(self):
        latch = FinalDeniedLatch()
        latch.trip()
        self.assertFalse(latch.clear(EXAMPLE_VALID_QUORUM_MASK, True, False))
        self.assertTrue(latch.latched)
        self.assertFalse(latch.clear(0, True, True))
        self.assertTrue(latch.latched)
        self.assertFalse(latch.clear(EXAMPLE_VALID_QUORUM_MASK, False, True))
        self.assertTrue(latch.latched)
        self.assertTrue(latch.clear(EXAMPLE_VALID_QUORUM_MASK, True, True))
        self.assertFalse(latch.latched)

    def test_ledger_unsigned_replay_rate_and_tamper(self):
        ledger = Ledger()
        before = ledger.snapshot()
        self.assertEqual(ledger.append("alice", "n1", "p1", False, 0), (False, "unsigned"))
        self.assertEqual(ledger.snapshot(), before)
        self.assertEqual(ledger.append("alice", "n1", "p1", True, 0), (True, "accepted"))
        self.assertEqual(ledger.append("alice", "n1", "p2", True, 0), (False, "replay"))
        self.assertEqual(ledger.append("alice", "n2", "p2", True, 0), (True, "accepted"))
        self.assertEqual(ledger.append("alice", "n3", "p3", True, 0), (True, "accepted"))
        before_rate = ledger.snapshot()
        self.assertEqual(ledger.append("alice", "n4", "p4", True, 0), (False, "rate_limited"))
        self.assertEqual(ledger.snapshot(), before_rate)
        self.assertEqual(ledger.append("alice", "n4", "p4", True, 1), (True, "accepted"))
        self.assertTrue(ledger.verify())
        copied = [dict(entry) for entry in ledger.entries]
        copied[1]["payload"] = "tampered"
        self.assertFalse(verify_entries(copied))

    def test_envelope_valid_and_faults(self):
        self.assertEqual(envelope_decision(valid_envelope()), ("accept", "accept"))
        loopback = valid_envelope()
        loopback["act"] = 256
        self.assertEqual(envelope_decision(loopback)[0], "loopback")
        for field, value in (("aead_ok", False), ("signature_ok", False), ("expires_at", 99), ("effects_auth", False), ("final_denied", True), ("act", 0), ("act", 257), ("quorum_mask", 0)):
            envelope = valid_envelope()
            envelope[field] = value
            self.assertEqual(envelope_decision(envelope)[0], "reject")
        for field in ("aead_ok", "signature_ok"):
            envelope = valid_envelope()
            del envelope[field]
            self.assertEqual(envelope_decision(envelope)[0], "reject")
            envelope[field] = 1
            self.assertEqual(envelope_decision(envelope)[0], "reject")
        replay = valid_envelope()
        replay["seen_nonces"] = {"n1"}
        self.assertEqual(envelope_decision(replay)[0], "reject")
        violating = valid_envelope()
        violating["violated"] = {0, 3}
        self.assertEqual(envelope_decision(violating)[0], "reject")

    def test_q9_exact_and_guards(self):
        self.assertEqual(c9_exact(9, 0), Fraction(2, 1))
        self.assertEqual(c9_exact(0, 1), Fraction(-1, 1))
        self.assertEqual(c9_exact(18, 3), Fraction(1, 1))
        self.assertAlmostEqual(c9(9, 0), 2.0)
        for bad in (None, True, "1", float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                c9(bad, 0)

    def test_exhaustive_proofs(self):
        results = run_all_proofs()
        self.assertEqual(results["sections"]["quorum"]["passed"], 562)
        self.assertEqual(results["sections"]["laws"]["checked"], 1024)
        self.assertEqual(results["sections"]["acts"]["range_checked"], 1111)
        self.assertEqual(results["sections"]["latch"]["qualifying_clears"], 562)
        self.assertGreater(results["total_checked"], 100000)

    def test_fuzz_small_seeded(self):
        counts = {"envelope": 200, "laws": 200, "quorum": 200, "acts": 200, "q9": 200, "ledger": 200, "latch": 200}
        first = run_fuzz(seed=7, counts=counts)
        second = run_fuzz(seed=7, counts=counts)
        self.assertEqual(first["total_cases"], 1400)
        self.assertEqual(first, second)
        self.assertGreater(first["sections"]["envelope"]["valid_accepts"], 0)
        self.assertGreater(first["sections"]["ledger"]["operations"], 0)


if __name__ == "__main__":
    unittest.main()
