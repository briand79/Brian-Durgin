import unittest

from rulings_2026_12_19 import RULINGS, assert_all, check_all, require_wireguard_network, wireguard_peer_address


class RulingsTests(unittest.TestCase):
    def test_all_21_checks(self):
        self.assertEqual(check_all(RULINGS), [])
        self.assertEqual(assert_all(), 21)

    def test_wireguard_ruling(self):
        self.assertEqual(str(require_wireguard_network("10.255.0.0/16")), "10.255.0.0/16")
        self.assertEqual(wireguard_peer_address(1), "10.255.1.1")
        self.assertEqual(wireguard_peer_address(255), "10.255.1.255")
        with self.assertRaises(ValueError):
            require_wireguard_network("10.99.0.0/16")
        with self.assertRaises(ValueError):
            wireguard_peer_address(0)
        with self.assertRaises(ValueError):
            wireguard_peer_address(256)


if __name__ == "__main__":
    unittest.main(verbosity=2)
