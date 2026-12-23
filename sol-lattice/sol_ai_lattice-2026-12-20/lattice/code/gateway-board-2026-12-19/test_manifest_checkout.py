import hashlib
import json
import os
import pathlib
import subprocess
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parent


class ManifestCheckoutTests(unittest.TestCase):
    def test_checkouts_preserve_recorded_tracked_file_bytes(self):
        manifest = json.loads((ROOT / "MANIFEST.json").read_text(encoding="utf-8"))
        entries = {entry["path"]: entry for entry in manifest["files"]}
        repo = pathlib.Path(subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "--show-toplevel"], text=True
        ).strip())
        package = ROOT.relative_to(repo)
        tracked = set(subprocess.check_output(
            ["git", "-C", str(repo), "ls-files", "-z", "--", package.as_posix()]
        ).decode("utf-8").split("\0"))
        names = [
            name for name in entries
            if (package / pathlib.PurePosixPath(name)).as_posix() in tracked
        ]
        self.assertTrue(names)
        paths = [(package / pathlib.PurePosixPath(name)).as_posix() for name in names]
        for autocrlf in ("true", "input"):
            with self.subTest(autocrlf=autocrlf), tempfile.TemporaryDirectory() as tmp:
                subprocess.run(
                    ["git", "-C", str(repo), "-c", "core.autocrlf=" + autocrlf,
                     "checkout-index", "--prefix=" + tmp + os.sep, "--"] + paths,
                    check=True, capture_output=True,
                )
                for name in names:
                    content = (pathlib.Path(tmp) / package / pathlib.PurePosixPath(name)).read_bytes()
                    self.assertEqual(len(content), entries[name]["bytes"], name)
                    self.assertEqual(
                        hashlib.sha256(content).hexdigest(), entries[name]["sha256"], name
                    )


if __name__ == "__main__":
    unittest.main()
