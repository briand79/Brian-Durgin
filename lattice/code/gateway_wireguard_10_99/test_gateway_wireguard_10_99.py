import unittest
from gateway_wireguard_10_99 import *
class T(unittest.TestCase):
    def test_record(self):
        self.assertEqual(check_record(), [])
        self.assertEqual(WG_SUBNET_RECORD, "10.99.0.0/16")
    def test_peer(self):
        c = wg_config_for_peer(255, "HUB", "hub.example", "PEER")
        self.assertEqual(c["interface"]["address"], "10.99.1.255/32")
        self.assertIn("AllowedIPs = 10.99.0.0/16", wg_config_text(1, "H", "e", "P"))
    def test_retired_rejected(self):
        with self.assertRaises(ValueError):
            wg_config_for_peer(1, "H", "e", "P", subnet="10.255.0.0/16")
    def test_bands_all_acts(self):
        for act in range(1, 256):
            self.assertTrue(band_of(act))
            self.assertTrue(lattice_ip(act))
    def test_gateway_conflict_resolved(self):
        self.assertEqual(lattice_gateway(1), "192.168.8.254")
        self.assertEqual(command_anchor(), "192.168.8.1")
        self.assertEqual(lattice_route(255), "10.246.0.255/32")
    def test_sol_zero(self):
        self.assertEqual(lattice_ip(0), "0.0.0.0")
        self.assertEqual(lattice_ip(256), "127.0.0.1")
    def test_se050(self):
        self.assertEqual(se050_apdu_delete_obj(1)[:4], bytes((0x80, 4, 0x0A, 0)))
        self.assertTrue(se050_apdu_create_bin(2, b"p", b"d"))
        self.assertTrue(se050_apdu_set_policy(2, b"p"))
        self.assertTrue(se050_apdu_read_bin(2))
if __name__ == "__main__":
    unittest.main()
