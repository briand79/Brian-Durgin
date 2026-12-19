import pathlib
import tempfile
import unittest
import omega_non_ship_bundle as bundle
class NonShipBundleTests(unittest.TestCase):
    def test_record_locked(self):
        self.assertEqual(bundle.RECORD["wireguard_record"], "10.99.0.0/16")
        self.assertEqual(bundle.RECORD["q9_combinations"], 387420489)
        self.assertFalse(bundle.RECORD["soc2_compliant"])
    def test_excludes_ship_and_engine(self):
        self.assertTrue(bundle.is_excluded(pathlib.Path("EVENT_HORIZON/x.md")))
        self.assertTrue(bundle.is_excluded(pathlib.Path("a/ship_picture.png")))
        self.assertFalse(bundle.is_excluded(pathlib.Path("OMEGA_NEXT_2026-12-19/omega_next.py")))
    def test_collect_verify_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "root"
            staged = pathlib.Path(tmp) / "staged"
            source = root / bundle.SOURCE_DIRS[0]
            source.mkdir(parents=True)
            (source / "a.py").write_text("x = 1\n", encoding="utf-8")
            (source / "event_horizon_note.md").write_text("skip\n", encoding="utf-8")
            manifest, missing, excluded = bundle.collect(root, staged)
            self.assertEqual(len(manifest), 1)
            self.assertTrue(bundle.verify_manifest(manifest, staged)["passed"])
            archive = bundle.write_archive(manifest, staged, pathlib.Path(tmp) / "a.zip")
            self.assertTrue(bundle.verify_archive(pathlib.Path(archive["path"]), manifest)["passed"])
            (staged / manifest[0]["path"]).write_text("tamper\n", encoding="utf-8")
            self.assertFalse(bundle.verify_manifest(manifest, staged)["passed"])
if __name__ == "__main__":
    unittest.main()
