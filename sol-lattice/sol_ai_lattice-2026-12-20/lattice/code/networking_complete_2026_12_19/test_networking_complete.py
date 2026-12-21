import ipaddress
import unittest
from networking_complete import BANDS, act_ipv4, act_ipv6, audit, dhcp_reservation, dns_name, dns_records, firewall_decision, longest_prefix_match, nat_policy, qos_for_act, redundancy, routing_table, services, wireguard_peer

class NetworkingCompleteTest(unittest.TestCase):
    def test_all_acts_ipv4_ipv6_dns_dhcp(self):
        seen4 = set()
        seen6 = set()
        for act in range(1, 256):
            band = [b for b in BANDS if b["lo"] <= act <= b["hi"]][0]
            self.assertIn(act_ipv4(act), ipaddress.ip_network(band["subnet"]))
            seen4.add(str(act_ipv4(act)))
            seen6.add(str(act_ipv6(act)))
            self.assertTrue(dns_name(act).endswith(".sol.lattice"))
            reservation = dhcp_reservation(act)
            self.assertEqual(reservation["fixed_address"], str(act_ipv4(act)))
            self.assertIsNone(reservation["dynamic_pool"])
        self.assertEqual(len(seen4), 255)
        self.assertEqual(len(seen6), 255)
    def test_sol_zero_never(self):
        for act in (0, 256):
            self.assertIsNone(act_ipv4(act))
            self.assertIsNone(act_ipv6(act))
            self.assertIsNone(dhcp_reservation(act))
            self.assertIsNone(wireguard_peer(act))
    def test_dns_records(self):
        records = dns_records()
        self.assertEqual(len(records), 255 * 2 + 6)
    def test_routing_no_default(self):
        self.assertEqual(longest_prefix_match("192.168.8.1")["band"], "Command")
        self.assertEqual(longest_prefix_match("10.246.0.250")["band"], "Science")
        self.assertIsNone(longest_prefix_match("8.8.8.8"))
        defaults = [r for r in routing_table() if r["destination"] in ("0.0.0.0/0", "::/0")]
        self.assertTrue(all(r["via"] is None for r in defaults))
    def test_firewall_matrix(self):
        self.assertTrue(firewall_decision(1, 2, 50255, False, False, True)["allow"])
        self.assertFalse(firewall_decision(16, 1, 50255, True, False, True)["allow"])
        self.assertTrue(firewall_decision(16, 1, 50255, True, True, True)["allow"])
        self.assertFalse(firewall_decision(16, 250, 50255, False, True, True)["allow"])
        self.assertFalse(firewall_decision(16, 250, 53, True, True, True)["allow"])
        self.assertFalse(firewall_decision(0, 1, 50255, True, True, True)["allow"])
        self.assertFalse(firewall_decision(1, 2, 50255, True, True, False)["allow"])
    def test_qos_nat_wireguard_services(self):
        self.assertEqual(qos_for_act(1)["dscp"], 46)
        self.assertEqual(nat_policy()["nat"], "none")
        peer = wireguard_peer(1)
        self.assertIn("USER_SUPPLY", peer["private_key"])
        self.assertEqual(services()["mtu"], 1500)
        self.assertEqual(len(redundancy()), 6)
    def test_audit_named(self):
        result = audit()
        self.assertGreaterEqual(len(result["have_before"]), 10)
        self.assertGreaterEqual(len(result["added_now"]), 10)
        self.assertIn("real nodes hardware", result["still_next"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
