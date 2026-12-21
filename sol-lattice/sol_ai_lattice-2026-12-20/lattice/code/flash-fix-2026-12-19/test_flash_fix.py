import os
import pathlib
import subprocess
import sys
import unittest
ROOT = pathlib.Path(__file__).resolve().parent
def run(args, env):
    full = dict(os.environ)
    full.update(env)
    return subprocess.run(args, cwd=ROOT, env=full, capture_output=True, text=True)
class FlashFix(unittest.TestCase):
    def test_lpf_pins(self):
        result = run([sys.executable, "verify_lpf_pins.py", "constraints/ulx3s_v20.lpf"], {})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("LPF_PINS_PASS", result.stdout)
    def test_package_hashes(self):
        result = run([sys.executable, "verify_flash_package.py"], {})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("FLASH_PACKAGE_PASS", result.stdout)
    def test_flash_refused_without_mb1364(self):
        result = run(["sh", "scripts/flash_ulx3s.sh"], {"MB1364_VERIFIED": "0", "BRIAN_FLASH_ORDER": "1", "FLASH_DRY_RUN": "0"})
        self.assertEqual(result.returncode, 42)
        self.assertIn("FLASH_REFUSED MB1364", result.stderr)
    def test_flash_refused_without_brian_order(self):
        result = run(["sh", "scripts/flash_ulx3s.sh"], {"MB1364_VERIFIED": "1", "BRIAN_FLASH_ORDER": "0", "FLASH_DRY_RUN": "0"})
        self.assertEqual(result.returncode, 43)
        self.assertIn("Brian order gate", result.stderr)
    def test_flash_dry_run_touches_no_hardware(self):
        result = run(["sh", "scripts/flash_ulx3s.sh"], {"MB1364_VERIFIED": "1", "BRIAN_FLASH_ORDER": "1", "FLASH_DRY_RUN": "1"})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("no hardware touched", result.stdout)
    def test_bitstream_exists(self):
        bit = ROOT / "build/sol_lattice_255_ulx3s_25mhz.bit"
        self.assertTrue(bit.exists())
        self.assertGreater(bit.stat().st_size, 10000)
if __name__ == "__main__":
    unittest.main()
