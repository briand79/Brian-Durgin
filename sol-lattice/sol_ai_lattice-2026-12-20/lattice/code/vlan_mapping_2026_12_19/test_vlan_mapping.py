import ipaddress
import unittest
from vlan_mapping import BANDS, act_address, band_for_act, linux_config, mapping_table, switch_config, validate_frame

class VlanMappingTests(unittest.TestCase):
    def test_six_bands_unique_vlans(self):
        self.assertEqual(len(BANDS), 6)
        self.assertEqual(len({b["vlan"] for b in BANDS}), 6)
        for band in BANDS:
            self.assertTrue(1 <= band["vlan"] <= 4094)
    def test_every_act_maps_inside_subnet(self):
        for act in range(1, 256):
            row = act_address(act)
            band = band_for_act(act)
            self.assertEqual(row["vlan"], band["vlan"])
            ip = ipaddress.ip_interface(row["ip"]).ip
            self.assertIn(ip, ipaddress.ip_network(band["subnet"]))
            self.assertEqual(int(str(ip).split(".")[-1]), act)
    def test_sol_and_zero_never_vlan(self):
        for act in (0, 256):
            self.assertIsNone(band_for_act(act)["vlan"])
            self.assertFalse(act_address(act)["routable"])
            self.assertFalse(validate_frame(act, 1, 8, True, 50255)["allow"])
            self.assertFalse(validate_frame(1, act, 8, True, 50255)["allow"])
    def test_out_of_range_rejected(self):
        for act in (-1, 257, 1000):
            with self.assertRaises(ValueError):
                band_for_act(act)
    def test_no_renumber(self):
        self.assertEqual([b["lo"] for b in BANDS], [1, 16, 96, 166, 216, 246])
        self.assertEqual([b["hi"] for b in BANDS], [15, 95, 165, 215, 245, 255])
    def test_cross_vlan_rules(self):
        self.assertTrue(validate_frame(1, 2, 8, False, 50255)["allow"])
        self.assertFalse(validate_frame(1, 16, 8, False, 50255)["allow"])
        self.assertTrue(validate_frame(1, 16, 8, True, 50255)["allow"])
        self.assertFalse(validate_frame(1, 16, 16, True, 50255)["allow"])
        self.assertFalse(validate_frame(1, 2, 8, True, 53)["allow"])
    def test_reserved_science_overlay(self):
        for act in (254, 255):
            row = act_address(act)
            self.assertTrue(row["overlay"])
            self.assertTrue(row["ip"].endswith("/32"))
    def test_configs_cover_all_vlans(self):
        linux = "\n".join(linux_config("eth0"))
        switch = "\n".join(switch_config())
        for band in BANDS:
            self.assertIn("vlan id " + str(band["vlan"]), linux)
            self.assertIn("vlan " + str(band["vlan"]), switch)
        self.assertEqual(len(mapping_table()), 6)

if __name__ == "__main__":
    unittest.main(verbosity=2)
