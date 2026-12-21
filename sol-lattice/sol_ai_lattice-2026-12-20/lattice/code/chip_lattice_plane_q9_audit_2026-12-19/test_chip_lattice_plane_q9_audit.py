import os
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
STAGED_ROOT = pathlib.Path(
    os.environ.get(
        "SOL_LATTICE_STAGED_ROOT",
        str(pathlib.Path(__file__).resolve().parent / "staged-packages"),
    )
)
PACKAGES = (
    "SOL_LATTICE_VLAN_MAPPING_2026-12-19",
    "SOL_LATTICE_NETWORKING_COMPLETE_2026-12-19",
    "SOL_LATTICE_CRYPTO_COMPLETE_2026-12-19",
    "Q9_NINE_UNITS_2026-12-19",
    "Q9_CHIP_COMPLETE_2026-12-19",
    "PLANE_BASE_OMEGA_OS_OPS_AUDIT_2026-12-19",
    "SOC2_SECURITY_OPS_INTEGRATION_2026-12-19",
    "GATEWAY_WIREGUARD_10_99_2026-12-19",
    "PAPER_BUILD_PACKAGE_2026-12-19",
)


class TestChipLatticePlaneQ9Audit(unittest.TestCase):
    def test_audit_mentions_required_topics(self):
        audit = (HERE / "CHIP_LATTICE_PLANE_Q9_AUDIT_2026-12-19.md").read_text(
            encoding="utf-8"
        )
        for term in (
            "SOL Lattice", "Plane", "Quantum Nine Prime", "Plane Base Omega",
            "Plane Omega Prime", "Eight Laws Rev B", "ML-DSA-87",
            "AES-256-GCM", "7-of-11", "10.99.0.0/16",
            "10.255.0.0/16 retired", "USER_SUPPLY", "NOT compliant",
            "387,420,489", "Brian ruling", "paper-default",
            "blocked-hardware", "never routable",
        ):
            with self.subTest(term=term):
                self.assertIn(term, audit)

    def test_core_arithmetic(self):
        self.assertEqual(15 + 80 + 70 + 50 + 30 + 10, 255)
        self.assertEqual(9 ** 9, 387420489)
        self.assertEqual(32 * 8, 256)

    def test_staged_package_bundle(self):
        if not STAGED_ROOT.is_dir():
            self.skipTest("external package staging directory is not present")

        for name in PACKAGES:
            with self.subTest(package=name):
                self.assertTrue((STAGED_ROOT / name).is_dir())
                self.assertTrue((STAGED_ROOT / (name + ".zip")).is_file())

        vlan = (
            STAGED_ROOT / PACKAGES[0] /
            "SOL_LATTICE_VLAN_CHEAT_SHEET_2026-12-19.md"
        ).read_text(encoding="utf-8")
        for vlan_id in ("| 8 |", "| 16 |", "| 96 |", "| 168 |", "| 216 |", "| 246 |"):
            self.assertIn(vlan_id, vlan)

        wireguard = (
            STAGED_ROOT / PACKAGES[7] /
            "GATEWAY_WIREGUARD_10_99_REPORT_2026-12-19.md"
        ).read_text(encoding="utf-8")
        self.assertIn("10.99.0.0/16 is the record", wireguard)
        self.assertIn("10.255.0.0/16 is retired", wireguard)

        q9 = (
            STAGED_ROOT / PACKAGES[3] /
            "QUANTUM_NINE_NINE_UNITS_2026-12-19.md"
        ).read_text(encoding="utf-8")
        self.assertIn("nine separate nine-state units", q9)
        self.assertIn("6,043 checks", q9)

        chip = (
            STAGED_ROOT / PACKAGES[4] /
            "Q9_CHIP_AUDIT_2026-12-19.md"
        ).read_text(encoding="utf-8")
        self.assertIn("SUM mod 9", chip)
        self.assertIn("not measured", chip)

        soc = (
            STAGED_ROOT / PACKAGES[6] /
            "SOC2_SECURITY_OPS_INTEGRATION_AUDIT_2026-12-19.md"
        ).read_text(encoding="utf-8")
        self.assertIn("NOT SOC 2 compliant", soc)

        master = (STAGED_ROOT / "MASTER_FILE_COMPLETE.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Eight Laws", master)
        self.assertNotIn("10.99", master)
        self.assertNotIn("Plane Omega Prime", master)

    def test_audit_image_if_staged(self):
        image = HERE / "CHEAT_SHEET_CHIP_LATTICE_PLANE_Q9_AUDIT_2026-12-19.png"
        if not image.is_file():
            self.skipTest("optional audit image is not included")


if __name__ == "__main__":
    unittest.main()
