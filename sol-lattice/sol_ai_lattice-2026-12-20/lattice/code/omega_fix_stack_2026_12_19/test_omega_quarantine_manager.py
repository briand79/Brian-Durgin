import pathlib
import tempfile
import unittest
import zipfile
import omega_quarantine_manager as manager
class QuarantineTests(unittest.TestCase):
    def make_root(self, base):
        root = pathlib.Path(base) / "root"
        (root / "sub").mkdir(parents=True)
        (root / "sole.txt").write_text("master\n", encoding="utf-8")
        (root / "dup_a.txt").write_text("same\n", encoding="utf-8")
        (root / "sub" / "dup_b.txt").write_text("same\n", encoding="utf-8")
        return root
    def test_index_verify(self):
        with tempfile.TemporaryDirectory() as base:
            root = self.make_root(base)
            manifest = pathlib.Path(base) / "manifest.json"
            data = manager.index_root(root, manifest)
            self.assertEqual(data["files"], 3)
            self.assertEqual(data["sole_masters"], 1)
            self.assertTrue(manager.verify_manifest(manifest, root)["verified"])
    def test_quarantine_never_sole_and_restore(self):
        with tempfile.TemporaryDirectory() as base:
            root = self.make_root(base)
            manifest = pathlib.Path(base) / "manifest.json"
            qdir = pathlib.Path(base) / "quarantine"
            manager.index_root(root, manifest)
            dry = manager.quarantine(root, manifest, qdir, False)
            self.assertEqual(len(dry["quarantined"]), 1)
            self.assertTrue((root / "sole.txt").exists())
            manager.quarantine(root, manifest, qdir, True)
            self.assertTrue((root / "sole.txt").exists())
            restored = manager.restore(manifest, qdir, root, True)
            self.assertEqual(len(restored["restored"]), 1)
            self.assertTrue(manager.verify_manifest(manifest, root)["verified"])
    def test_archive_and_tamper(self):
        with tempfile.TemporaryDirectory() as base:
            root = self.make_root(base)
            manifest = pathlib.Path(base) / "manifest.json"
            manager.index_root(root, manifest)
            result = manager.archive(manifest, root, pathlib.Path(base) / "a.zip")
            self.assertEqual(result["files_archived"], 3)
            with zipfile.ZipFile(pathlib.Path(base) / "a.zip") as bundle:
                self.assertIn("MANIFEST.json", bundle.namelist())
            (root / "sole.txt").write_text("tampered\n", encoding="utf-8")
            self.assertFalse(manager.verify_manifest(manifest, root)["verified"])
if __name__ == "__main__":
    unittest.main()
