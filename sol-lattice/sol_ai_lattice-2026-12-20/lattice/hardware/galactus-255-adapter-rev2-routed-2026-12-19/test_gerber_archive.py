import unittest
import zipfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "galactus255_adapter_rev2_gerbers_2026-12-19.zip"
GERBERS = HERE / "gerbers"


class GerberArchiveTests(unittest.TestCase):
    def test_extracted_files_match_archive(self):
        with zipfile.ZipFile(ARCHIVE) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertTrue(names)
            self.assertEqual(len(names), len(set(names)))
            self.assertTrue(all(
                name not in {".", ".."} and "/" not in name and "\\" not in name
                for name in names
            ))
            extracted = {
                path.name for path in GERBERS.iterdir()
                if path.is_file() and path.name not in {".gitattributes", "README.md"}
            }
            self.assertTrue((GERBERS / "README.md").is_file())
            self.assertNotIn("README.md", names)
            self.assertEqual(extracted, set(names))
            for name in names:
                with self.subTest(name=name):
                    self.assertEqual((GERBERS / name).read_bytes(), archive.read(name))


if __name__ == "__main__":
    unittest.main()
