import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
ROOT = pathlib.Path(__file__).resolve().parent
from verify_flash_package import FILES, digest
from verify_lpf_pins import parse

def run(args, env):
    full = dict(os.environ)
    full.update(env)
    return subprocess.run(args, cwd=ROOT, env=full, capture_output=True, text=True)
class FlashFix(unittest.TestCase):
    def test_lpf_pins(self):
        result = run([sys.executable, "verify_lpf_pins.py", "constraints/ulx3s_v20.lpf"], {})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("LPF_PINS_PASS", result.stdout)
    def test_lpf_parser_accepts_aligned_site_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "aligned.lpf"
            path.write_text(
                'LOCATE COMP "tdm_bus[0]"  SITE "T17";\n'
                'LOCATE COMP "tdm_bus[1]" SITE "R16";\n',
                encoding="utf-8",
            )
            pins, sites = parse(path)
        self.assertEqual(pins, {"tdm_bus[0]": "T17", "tdm_bus[1]": "R16"})
        self.assertEqual(sites, ["T17", "R16"])
    def test_package_hashes(self):
        required = ("build/top.json", "build/top.config",
                    "build/sol_lattice_255_ulx3s_25mhz.bit", "build/pnr.log")
        missing = [name for name in required if not (ROOT / name).is_file()]
        if missing:
            self.skipTest("requires completed FPGA build artifacts: " + ", ".join(missing))
        result = run([sys.executable, "verify_flash_package.py"], {})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("FLASH_PACKAGE_PASS", result.stdout)
    def test_source_manifest_hashes(self):
        expected = {}
        for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            checksum, name = line.split(None, 1)
            expected[name.strip()] = checksum
        for name in FILES:
            if not name.startswith("build/") and (ROOT / name).is_file():
                self.assertEqual(digest(ROOT / name), expected[name], name)
    def run_flash_script(self, environment):
        shell = shutil.which("sh")
        if shell is None:
            self.skipTest("POSIX sh is required for flash-script tests")
        return run([shell, "scripts/flash_ulx3s.sh"], environment)
    def test_flash_refused_without_mb1364(self):
        result = self.run_flash_script({"MB1364_VERIFIED": "0", "BRIAN_FLASH_ORDER": "1", "FLASH_DRY_RUN": "0"})
        self.assertEqual(result.returncode, 42)
        self.assertIn("FLASH_REFUSED MB1364", result.stderr)
    def test_flash_refused_without_brian_order(self):
        result = self.run_flash_script({"MB1364_VERIFIED": "1", "BRIAN_FLASH_ORDER": "0", "FLASH_DRY_RUN": "0"})
        self.assertEqual(result.returncode, 43)
        self.assertIn("Brian order gate", result.stderr)
    def test_flash_dry_run_touches_no_hardware(self):
        result = self.run_flash_script({"MB1364_VERIFIED": "1", "BRIAN_FLASH_ORDER": "1", "FLASH_DRY_RUN": "1"})
        if not (ROOT / "build/sol_lattice_255_ulx3s_25mhz.bit").is_file():
            self.assertEqual(result.returncode, 44, result.stdout + result.stderr)
            self.assertIn("bitstream missing", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("no hardware touched", result.stdout)
    def test_bitstream_exists(self):
        bit = ROOT / "build/sol_lattice_255_ulx3s_25mhz.bit"
        if not bit.is_file():
            self.skipTest("FPGA bitstream has not been built")
        self.assertTrue(bit.exists())
        self.assertGreater(bit.stat().st_size, 10000)
if __name__ == "__main__":
    unittest.main()
