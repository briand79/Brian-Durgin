import pathlib
import subprocess
import sys
import unittest

REPOSITORY_ROOT = pathlib.Path(__file__).resolve().parents[6]
CANONICAL_PACKAGE = (
    REPOSITORY_ROOT
    / "sol-lattice"
    / "sol_ai_lattice-2026-12-20"
    / "lattice"
    / "code"
    / "chip_lattice_plane_q9_audit_2026-12-19"
)


class CanonicalChipLatticeAuditTests(unittest.TestCase):
    def test_canonical_package_suite(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "unittest",
                "-v",
                "test_chip_lattice_plane_q9_audit",
            ],
            cwd=CANONICAL_PACKAGE,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
