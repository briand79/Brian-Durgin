import hashlib
import unittest
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


DIRECTORY = Path(__file__).resolve().parent
ARCHIVE = DIRECTORY / "event-horizon-cad-exploratory-2026-12-20.zip"


class CadDownloadTests(unittest.TestCase):
    def test_checksum_and_contents(self):
        digest, filename = (DIRECTORY / "SHA256SUMS").read_text(
            encoding="ascii"
        ).strip().split()
        self.assertEqual(filename, ARCHIVE.name)
        self.assertEqual(hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(), digest)

        with ZipFile(ARCHIVE) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertEqual(len(names), len(set(names)))
            for name in names:
                path = PurePosixPath(name)
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)
                self.assertNotIn("\\", name)

            for directory, extension, count in (
                ("step", ".step", 12),
                ("stl", ".stl", 12),
                ("drawings", ".svg", 9),
                ("drawings", ".pdf", 9),
                ("renders", ".png", 12),
            ):
                matching = [
                    name for name in names
                    if PurePosixPath(name).parent == PurePosixPath(directory)
                    and PurePosixPath(name).suffix == extension
                ]
                self.assertEqual(len(matching), count, directory + extension)

            step_names = {PurePosixPath(n).stem for n in names if n.startswith("step/")}
            stl_names = {PurePosixPath(n).stem for n in names if n.startswith("stl/")}
            self.assertEqual(step_names, stl_names)
            self.assertIn(b"not approved fabrication designs", archive.read("README.txt"))
            for report in (
                "build_results.json",
                "clearance_results.json",
                "verification.json",
                "VERIFICATION_CAD_SOLIDS_2026-12-20.txt",
            ):
                self.assertIn(report, names)


if __name__ == "__main__":
    unittest.main()
