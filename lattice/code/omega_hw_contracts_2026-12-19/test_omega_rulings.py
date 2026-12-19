import unittest
import omega_rulings as r
class TestOmegaRulings(unittest.TestCase):
    def test_check_rulings(self):
        self.assertTrue(r.check_rulings())
    def test_wireguard_record(self):
        self.assertEqual(r.WG_SUBNET_RECORD, "10.99.0.0/16")
        self.assertEqual(r.wg_peer_ip(1), "10.99.1.1/32")
    def test_sol_and_loopback(self):
        self.assertEqual(r.lattice_ip(0), "0.0.0.0")
        self.assertEqual(r.lattice_ip(256), "127.0.0.1")
    def test_refused_actions(self):
        self.assertIn("flash", r.REFUSED_ACTIONS)
        self.assertIn("keygen", r.REFUSED_ACTIONS)
if __name__ == "__main__":
    unittest.main()
