import json
import pathlib
import tempfile
import unittest
import fix_omega_stack
class FixOmegaStackTests(unittest.TestCase):
    def make_root(self, base):
        root = pathlib.Path(base) / "root"
        root.mkdir()
        (root / "a.py").write_text('WG_RECORD = "10.255.0.0/16"\nWG_RETIRED = "10.255.0.0/16"  # retired\n', encoding="utf-8")
        (root / "b.md").write_text("ML-DSA-87 FIPS 203\nadapter track 0.127 mm adapter\n50 MHz timing pass\n", encoding="utf-8")
        (root / "dup1.txt").write_text("same\n", encoding="utf-8")
        (root / "dup2.txt").write_text("same\n", encoding="utf-8")
        return root
    def test_dry_changes_nothing(self):
        with tempfile.TemporaryDirectory() as base:
            root = self.make_root(base)
            before = (root / "a.py").read_text(encoding="utf-8")
            summary = fix_omega_stack.scan(root, pathlib.Path(base) / "dry", False)
            self.assertEqual((root / "a.py").read_text(encoding="utf-8"), before)
            self.assertEqual(summary["mode"], "dry")
            self.assertGreaterEqual(summary["edits"], 4)
            self.assertEqual(summary["deletions"], 0)
    def test_apply_fixes_live_keeps_retired(self):
        with tempfile.TemporaryDirectory() as base:
            root = self.make_root(base)
            out = pathlib.Path(base) / "applied"
            summary = fix_omega_stack.scan(root, out, True)
            text = (root / "a.py").read_text(encoding="utf-8")
            self.assertIn('WG_RECORD = "10.99.0.0/16"', text)
            self.assertIn('WG_RETIRED = "10.255.0.0/16"', text)
            self.assertIn("FIPS 204", (root / "b.md").read_text(encoding="utf-8"))
            self.assertTrue((out / "backups" / "a.py").exists())
            self.assertEqual(summary["duplicate_content_groups"], 1)
    def test_second_apply_is_clean(self):
        with tempfile.TemporaryDirectory() as base:
            root = self.make_root(base)
            fix_omega_stack.scan(root, pathlib.Path(base) / "one", True)
            summary = fix_omega_stack.scan(root, pathlib.Path(base) / "two", True)
            self.assertEqual(summary["edits"], 0)
    def test_report_written(self):
        with tempfile.TemporaryDirectory() as base:
            root = self.make_root(base)
            summary = fix_omega_stack.scan(root, pathlib.Path(base) / "out", False)
            report = json.loads(pathlib.Path(summary["report"]).read_text(encoding="utf-8"))
            self.assertEqual(report["wireguard_record"], "10.99.0.0/16")
            self.assertFalse(report["soc2_compliant"])
if __name__ == "__main__":
    unittest.main()
