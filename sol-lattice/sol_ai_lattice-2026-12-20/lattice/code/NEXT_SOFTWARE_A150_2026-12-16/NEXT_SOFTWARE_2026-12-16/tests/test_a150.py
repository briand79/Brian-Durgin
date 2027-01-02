import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml_dsa"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hil"))

from hil_sim import HilRefused, SimulatedBoard, band_for_act, run_soak
from ml_dsa87_provider import (
    MlDsa87Provider, ProviderRefused, PUBLIC_KEY_BYTES,
    SECRET_KEY_BYTES, SIGNATURE_BYTES, USER_SUPPLY)


class TestMlDsa87Provider(unittest.TestCase):
    def test_sizes_and_ephemeral_self_test(self):
        try:
            provider = MlDsa87Provider()
        except ProviderRefused as exc:
            if str(exc).startswith("liboqs not loadable:"):
                self.skipTest("optional liboqs provider is not installed")
            raise
        try:
            report = provider.report()
            self.assertTrue(report.available)
            self.assertEqual(report.public_key_bytes, 2592)
            self.assertEqual(report.secret_key_bytes, 4896)
            self.assertEqual(report.signature_bytes, 4627)
            result = provider.ephemeral_self_test()
            self.assertTrue(result["verify_ok"])
            self.assertTrue(result["tamper_rejected"])
            self.assertFalse(result["secret_key_saved"])
            self.assertEqual(result["enrolled_key_source"], USER_SUPPLY)
        finally:
            provider.close()

    def test_enrolled_signing_refused(self):
        provider = MlDsa87Provider.__new__(MlDsa87Provider)
        with self.assertRaises(ProviderRefused):
            provider.sign_enrolled(USER_SUPPLY, b"order")
        with self.assertRaises(ProviderRefused):
            provider.verify(b"x", b"m", b"y")


class TestHilSim(unittest.TestCase):
    def test_bands_and_sol_refused(self):
        self.assertEqual(band_for_act(1), "Command")
        self.assertEqual(band_for_act(168), "Restoration")
        self.assertEqual(band_for_act(255), "Science")
        self.assertEqual(band_for_act(256), "Loopback")
        with self.assertRaises(HilRefused):
            band_for_act(0)

    def test_route_gate(self):
        board = SimulatedBoard(act=1)
        self.assertFalse(board.route(0 + 8, True, False, 11)["allow"])
        self.assertFalse(board.route(8, True, True, 6)["allow"])
        self.assertTrue(board.route(8, True, True, 7)["allow"])
        self.assertFalse(board.route(256, True, True, 11)["allow"])

    def test_route_requires_both_aead_and_signature(self):
        board = SimulatedBoard(act=1)
        aead_only = board.route(8, True, False, 11)
        self.assertFalse(aead_only["allow"])
        self.assertEqual(aead_only["reason"], "signature required")
        signature_only = board.route(8, False, True, 11)
        self.assertFalse(signature_only["allow"])
        self.assertEqual(signature_only["reason"], "AEAD required")
        self.assertFalse(board.route(8, False, False, 11)["allow"])

    def test_power_loss_keeps_committed(self):
        board = SimulatedBoard(act=168)
        board.tick({"a": 1})
        board.commit()
        board.tick({"b": 2})
        result = board.inject_power_loss()
        self.assertEqual(result["volatile_lost"], 1)
        self.assertEqual(result["committed_kept"], 1)
        board.restore_power()
        self.assertEqual(board.state()["committed"], 1)

    def test_tamper_and_zeroize_gates(self):
        board = SimulatedBoard(act=1)
        board.inject_tamper()
        with self.assertRaises(HilRefused):
            board.tick()
        with self.assertRaises(HilRefused):
            board.clear_tamper()
        board.clear_tamper(operator_permission=True)
        board.tick()
        with self.assertRaises(HilRefused):
            board.zeroize()
        board.zeroize(operator_permission=True)
        with self.assertRaises(HilRefused):
            board.tick()

    def test_soak_1000(self):
        result = run_soak(1000)
        self.assertEqual(result["ticks"], 1000)
        self.assertEqual(result["committed"], 1000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
