import importlib.util
import ipaddress
import os
import unittest
from act_overlay import BANDS, gateway_for_act, gateway_for_band, host_address, overlay_route, overlay_table, resolve_address, route_for_act, validate_overlay

ALL_ACTS = frozenset(range(1, 256))


def load_networking_complete():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = (
        os.path.join(here, "..", "networking_complete_2026_12_19", "networking_complete.py"),
        os.path.join(os.path.expanduser("~"), "workspace", "Brian-Durgin", "lattice", "code", "networking_complete_2026_12_19", "networking_complete.py"),
    )
    for path in candidates:
        if os.path.exists(path):
            spec = importlib.util.spec_from_file_location("networking_complete", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    return None


class TestGatewaysA153(unittest.TestCase):
    def test_science_gateway_is_dot_1(self):
        self.assertEqual(gateway_for_band("Science"), "10.246.0.1")
        self.assertEqual(gateway_for_act(254), "10.246.0.1")
        self.assertEqual(gateway_for_act(246), "10.246.0.1")

    def test_other_bands_keep_dot_254_gateway(self):
        expected = {"Command": "192.168.8.254", "Monitoring": "192.168.16.254", "Intervention": "192.168.96.254", "Restoration": "10.168.0.254", "Protection": "10.216.0.254"}
        for name, gateway in expected.items():
            self.assertEqual(gateway_for_band(name), gateway)

    def test_science_act_254_owns_dot_254(self):
        self.assertEqual(host_address(254), "10.246.0.254")
        self.assertNotEqual(host_address(254), gateway_for_band("Science"))

    def test_no_gateway_for_sol_or_zero(self):
        self.assertIsNone(gateway_for_act(0))
        self.assertIsNone(gateway_for_act(256))


class TestOverlayRoutes(unittest.TestCase):
    def test_overlay_routes_are_slash32_in_science(self):
        for act, address in ((254, "10.246.0.254"), (255, "10.246.0.255")):
            route = overlay_route(act)
            self.assertEqual(route["destination"], address + "/32")
            self.assertEqual(route["prefixlen"], 32)
            self.assertEqual(route["band"], "Science")
            self.assertEqual(route["vlan"], 246)
            self.assertEqual(route["gateway"], "10.246.0.1")
            self.assertIn(ipaddress.ip_address(address), ipaddress.ip_network("10.246.0.0/24"))

    def test_no_overlay_for_other_acts(self):
        for act in (0, 1, 100, 245, 246, 253, 256):
            self.assertIsNone(overlay_route(act))

    def test_overlay_table_only_for_enrolled(self):
        self.assertEqual(overlay_table(ALL_ACTS), [overlay_route(254), overlay_route(255)])
        self.assertEqual(overlay_table(frozenset((254,))), [overlay_route(254)])
        self.assertEqual(overlay_table(frozenset()), [])

    def test_validate_overlay(self):
        self.assertTrue(validate_overlay())


class TestFailClosed(unittest.TestCase):
    def test_enrolled_overlay_act_routes_via_overlay(self):
        result = route_for_act(254, ALL_ACTS)
        self.assertTrue(result["allow"])
        self.assertEqual(result["via"], "overlay")
        self.assertEqual(result["destination"], "10.246.0.254/32")
        result = route_for_act(255, ALL_ACTS)
        self.assertTrue(result["allow"])
        self.assertEqual(result["destination"], "10.246.0.255/32")

    def test_unenrolled_overlay_act_fails_closed(self):
        enrolled = frozenset(act for act in range(1, 254))
        for act in (254, 255):
            result = route_for_act(act, enrolled)
            self.assertFalse(result["allow"])
            self.assertFalse(result["routable"])
            self.assertIn("fail closed", result["reason"])

    def test_resolve_overlay_address_enrolled(self):
        result = resolve_address("10.246.0.254", ALL_ACTS)
        self.assertTrue(result["allow"])
        self.assertEqual(result["via"], "overlay")
        self.assertEqual(result["prefixlen"], 32)
        result = resolve_address("10.246.0.255", ALL_ACTS)
        self.assertTrue(result["allow"])
        self.assertEqual(result["via"], "overlay")

    def test_resolve_overlay_address_unenrolled_never_falls_back_to_subnet(self):
        enrolled = frozenset(act for act in range(1, 254))
        for address in ("10.246.0.254", "10.246.0.255"):
            result = resolve_address(address, enrolled)
            self.assertFalse(result["allow"])
            self.assertNotEqual(result.get("via"), "subnet")

    def test_resolve_plain_science_host_uses_subnet_and_dot_1_gateway(self):
        result = resolve_address("10.246.0.250", ALL_ACTS)
        self.assertTrue(result["allow"])
        self.assertEqual(result["via"], "subnet")
        self.assertEqual(result["gateway"], "10.246.0.1")
        result = resolve_address("10.246.0.1", ALL_ACTS)
        self.assertTrue(result["allow"])
        self.assertEqual(result["via"], "gateway")

    def test_resolve_outside_subnets_fails_closed(self):
        result = resolve_address("8.8.8.8", ALL_ACTS)
        self.assertFalse(result["allow"])
        result = resolve_address("10.99.0.1", ALL_ACTS)
        self.assertFalse(result["allow"])


class TestSolAndZero(unittest.TestCase):
    def test_sol_never_routable(self):
        result = route_for_act(0, ALL_ACTS)
        self.assertFalse(result["allow"])
        self.assertFalse(result["routable"])
        self.assertIsNone(host_address(0))

    def test_zero_is_loopback_only(self):
        result = route_for_act(256, ALL_ACTS)
        self.assertFalse(result["allow"])
        self.assertFalse(result["routable"])
        self.assertTrue(result["local_only"])
        self.assertEqual(result["address"], "127.0.0.1")

    def test_regular_act_routes_on_subnet(self):
        result = route_for_act(253, ALL_ACTS)
        self.assertTrue(result["allow"])
        self.assertEqual(result["via"], "subnet")
        self.assertEqual(result["address"], "10.246.0.253")
        self.assertEqual(result["gateway"], "10.246.0.1")
        result = route_for_act(1, ALL_ACTS)
        self.assertEqual(result["address"], "192.168.8.1")
        self.assertEqual(result["gateway"], "192.168.8.254")


class TestConsistencyWithNetworkingComplete(unittest.TestCase):
    def test_band_subnets_and_host_addresses_match(self):
        module = load_networking_complete()
        if module is None:
            self.skipTest("networking_complete_2026_12_19 not present in this layout")
        mine = {band["name"]: band["subnet"] for band in BANDS}
        theirs = {band["name"]: band["subnet"] for band in module.BANDS}
        self.assertEqual(mine, theirs)
        for act in range(1, 256):
            self.assertEqual(host_address(act), str(module.act_ipv4(act)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
