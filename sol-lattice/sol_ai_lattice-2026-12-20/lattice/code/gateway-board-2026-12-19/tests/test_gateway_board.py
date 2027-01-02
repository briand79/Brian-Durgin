import csv
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "wireguard"))

import gateway_wireguard as wg
import power_thermal as pt


def read(rel):
    return (ROOT / rel).read_text()


def pinout():
    return list(csv.DictReader((ROOT / "pinout.csv").open()))


class PinoutTests(unittest.TestCase):
    def test_ulx3s_38_unique_sites(self):
        rows = [r for r in pinout() if r["board"].startswith("ULX3S")]
        self.assertEqual(len(rows), 38)
        self.assertEqual(len({r["pin_or_site"] for r in rows}), 38)
        self.assertEqual(len({r["signal"] for r in rows}), 38)

    def test_ulx3s_no_shared_pins(self):
        rows = [r for r in pinout() if r["board"].startswith("ULX3S")]
        headers = {r["header_or_function"] for r in rows}
        for shared in ("GP11", "GN11", "GP12", "GN12", "GP13", "GN13",
                       "GP14", "GN14", "GP15", "GN15", "GP16", "GN16", "GP17", "GN17"):
            self.assertNotIn(shared, headers)

    def test_ulx3s_all_3v3(self):
        rows = [r for r in pinout() if r["board"].startswith("ULX3S")]
        self.assertTrue(all(r["voltage"] == "3.3V LVCMOS33" for r in rows))

    def test_tdm_bus_16_and_interlock(self):
        rows = [r for r in pinout() if r["board"].startswith("ULX3S")]
        signals = {r["signal"] for r in rows}
        self.assertEqual(len([s for s in signals if s.startswith("tdm_bus")]), 16)
        for name in ("dac_valid", "adc_valid", "tdm_oe", "bus_contention_o",
                     "tok_sclk", "tok_mosi", "tok_miso", "tok_cs_n",
                     "glitch_volt", "glitch_clk", "glitch_temp",
                     "mesh_ok", "pwr_ok", "alert_irq"):
            self.assertIn(name, signals)

    def test_nucleo_rmii_and_spi3_avoid_conflict(self):
        rows = {r["signal"]: r for r in pinout() if r["board"].startswith("NUCLEO")}
        self.assertEqual(rows["ETH_RMII_CRS_DV"]["pin_or_site"], "PA7")
        self.assertEqual(rows["TOKEN_SPI_MOSI"]["pin_or_site"], "PB5")
        self.assertEqual(rows["SE050_SCL"]["pin_or_site"], "PB8")
        self.assertEqual(rows["SE050_SDA"]["pin_or_site"], "PB9")
        self.assertEqual(rows["ULX3S_LINK_TX"]["pin_or_site"], "PD8")
        self.assertEqual(rows["ULX3S_LINK_RX"]["pin_or_site"], "PD9")

    def test_se050_20_pins_power_and_ena(self):
        rows = [r for r in pinout() if r["board"].startswith("SE050")]
        self.assertEqual(len(rows), 20)
        signals = {r["signal"] for r in rows}
        for name in ("I2C_SDA", "I2C_SCL", "ENA", "VIN", "VOUT", "VCC", "VSS"):
            self.assertIn(name, signals)


class BomTests(unittest.TestCase):
    def test_bom_lines_and_no_prices(self):
        text = read("BOM.csv")
        rows = list(csv.DictReader((ROOT / "BOM.csv").open()))
        self.assertEqual(len(rows), 19)
        self.assertNotIn("$", text)
        parts = " ".join(r["part"] for r in rows)
        for name in ("ULX3S", "NUCLEO-H753ZI", "SE050", "Nitrokey", "LCMXO2"):
            self.assertIn(name, parts)

    def test_bom_supply_states(self):
        rows = list(csv.DictReader((ROOT / "BOM.csv").open()))
        states = {r["supply"] for r in rows}
        self.assertIn("USER_SUPPLY", states)
        self.assertIn("NOT ORDERED", states)


class PowerThermalTests(unittest.TestCase):
    def test_total_power(self):
        self.assertAlmostEqual(pt.total_power_w(), 6.5627, places=3)

    def test_enclosure_rise(self):
        self.assertAlmostEqual(pt.enclosure_rise_k(pt.total_power_w()), 5.97, places=2)

    def test_headroom_and_cabinet(self):
        self.assertGreater(pt.supply_headroom(), 3.0)
        self.assertAlmostEqual(pt.CABINET_FAN_W - pt.CABINET_TOTAL_W, 3.6, places=3)
        self.assertAlmostEqual(pt.MCU_TJ_LIMIT_C - pt.MCU_TJ_C, 36.7, places=1)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            pt.enclosure_rise_k(1.0, area_m2=0)
        with self.assertRaises(ValueError):
            pt.supply_headroom(0)


class WireGuardTests(unittest.TestCase):
    def test_both_subnets(self):
        for subnet in wg.SUBNETS_OF_RECORD:
            cfg = wg.hub_config([{"act": 1}, {"act": 255}], subnet)
            self.assertIn("ListenPort = 51820", cfg)
            self.assertIn("PrivateKey = USER_SUPPLY", cfg)
            self.assertIn(wg.tunnel_address(subnet, 255) + "/32", cfg)

    def test_subnet_must_be_ruled(self):
        with self.assertRaises(wg.WireGuardError):
            wg.hub_config([], "10.0.0.0/16")
        with self.assertRaises(wg.WireGuardError):
            wg.hub_config([], "10.255.0.0/16")
        with self.assertRaises(wg.WireGuardError):
            wg.peer_config(1, "10.255.0.0/16")

    def test_act_bounds(self):
        for act in (0, 256, -1, True):
            with self.assertRaises(wg.WireGuardError):
                wg.tunnel_address("10.99.0.0/16", act)

    def test_private_key_refused(self):
        with self.assertRaises(wg.WireGuardError):
            wg.hub_config([], "10.99.0.0/16", hub_private_key="real-key-material")
        with self.assertRaises(wg.WireGuardError):
            wg.peer_config(1, "10.99.0.0/16", private_key="real-key-material")

    def test_public_key_validation(self):
        self.assertEqual(wg.validate_public_key("USER_SUPPLY"), "USER_SUPPLY")
        with self.assertRaises(wg.WireGuardError):
            wg.validate_public_key("not-base64!!")
        with self.assertRaises(wg.WireGuardError):
            wg.validate_public_key("AAAA")

    def test_duplicate_act_refused(self):
        with self.assertRaises(wg.WireGuardError):
            wg.hub_config([{"act": 7}, {"act": 7}], "10.99.0.0/16")

    def test_peer_config(self):
        cfg = wg.peer_config(42, "10.99.0.0/16")
        self.assertIn("Address = 10.99.1.42/16", cfg)
        self.assertIn("AllowedIPs = 10.99.0.0/16", cfg)


class PackageTests(unittest.TestCase):
    def test_kicad_nets_and_status(self):
        sch = read("kicad/gateway_interconnect.kicad_sch")
        pcb = read("kicad/gateway_interconnect.kicad_pcb")
        net = read("kicad/gateway_interconnect.net")
        status = read("kicad/ERC_DRC_STATUS.txt")
        rows = [r for r in pinout() if r["direction"] != "nc"]
        self.assertEqual(len(rows), 77)
        for row in rows:
            self.assertIn('"' + row["signal"] + '"', sch)
            self.assertIn('"' + row["signal"] + '"', pcb)
            self.assertIn('"' + row["signal"] + '"', net)
        self.assertIn("NOT RUN", status)
        self.assertIn("NO 5V TO GPIO", pcb)

    def test_audit_corrections(self):
        audit = read("01_AUDIT_HAVE_VS_MISSING.md")
        self.assertIn("FIPS 204", audit)
        self.assertIn("FIPS 203 is", audit)
        self.assertIn("10.99.0.0/16", audit)
        self.assertIn("10.255.0.1/16", audit)
        self.assertIn("USER_SUPPLY", audit)
        self.assertIn("Nothing ordered, manufactured, flashed", audit)

    def test_firmware_gate_present(self):
        code = read("firmware/stm32h753/gateway_board.c")
        for name in ("gw_i2c_write", "gw_spi_transfer", "gw_usart_write",
                     "gw_se050_apdu", "gw_supervisor_gate", "GW_ERR_USER_SUPPLY"):
            self.assertIn(name, code)


if __name__ == "__main__":
    unittest.main(verbosity=2)
