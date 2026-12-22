import hashlib
import pathlib
import tempfile
import unittest
import outline_bom

BOM_PATH = pathlib.Path(__file__).resolve().with_name("BOM_NO_PRICING.csv")

class OutlineBomTests(unittest.TestCase):
    def test_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = outline_bom.build(BOM_PATH, tmp)
            self.assertEqual(report["bom_lines"], 19)
            self.assertEqual(report["pricing_columns"], 0)
            self.assertEqual(report["orders_placed"], 0)
            self.assertTrue((pathlib.Path(tmp) / "OUTLINE.md").exists())
            actual = hashlib.sha256((pathlib.Path(tmp) / "OUTLINE.md").read_bytes()).hexdigest()
            self.assertEqual(report["outline_sha256"], actual)
    def test_pricing_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = pathlib.Path(tmp) / "bad.csv"
            bad.write_text("line,item,part,qty,price\n1,x,y,1,9\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                outline_bom.load_bom(bad)
    def test_record(self):
        text = BOM_PATH.read_text(encoding="utf-8")
        self.assertIn("LCMXO2-4000HC-4TG144C", text)
        self.assertIn("MB1364", text)
if __name__ == "__main__":
    unittest.main()
