import unittest
from gateway_wireguard_10_99 import AUDIT_RULINGS, WG_RETIRED_CONFLICT, WG_SUBNET_RECORD, check_record, command_anchor, lattice_gateway, lattice_route, wg_config_for_peer
class OmegaRulings(unittest.TestCase):
    def test_wg_record(self):
        self.assertEqual(WG_SUBNET_RECORD, "10.99.0.0/16")
        self.assertEqual(WG_RETIRED_CONFLICT, "10.255.0.0/16")
        self.assertEqual(check_record(), [])
    def test_retired_rejected(self):
        with self.assertRaises(ValueError):
            wg_config_for_peer(1, "H", "e", "P", subnet=WG_RETIRED_CONFLICT)
    def test_gateway_overlay(self):
        self.assertEqual(lattice_gateway(200), "10.168.0.254")
        self.assertEqual(command_anchor(), "192.168.8.1")
        self.assertEqual(lattice_route(254), "10.246.0.254/32")
        self.assertEqual(lattice_route(255), "10.246.0.255/32")
    def test_audit_rulings(self):
        self.assertEqual(AUDIT_RULINGS["quorum"], "7_of_11_nitrokey")
        self.assertEqual(AUDIT_RULINGS["keys_and_endpoints"], "USER_SUPPLY")
        self.assertEqual(AUDIT_RULINGS["ml_dsa_87_fips"], "FIPS 204")
if __name__ == "__main__":
    unittest.main()
