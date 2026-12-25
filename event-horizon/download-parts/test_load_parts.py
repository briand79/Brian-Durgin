import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

import load_parts


class LoadPartsTests(unittest.TestCase):
    def setUp(self):
        self.downloads = pathlib.Path(__file__).resolve().parent / "downloads"

    def test_extracts_verified_parts_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = pathlib.Path(tmp) / "restored"
            files = load_parts._read_package(self.downloads)

            written, unchanged = load_parts.load_parts(self.downloads, destination)
            self.assertEqual((written, unchanged), (len(files), 0))
            for source_path, entry in files.items():
                self.assertEqual(
                    destination.joinpath(*source_path.split("/")).read_bytes(),
                    entry["data"],
                )

            self.assertEqual(
                load_parts.load_parts(self.downloads, destination),
                (0, len(files)),
            )

    def test_repository_checkout_is_idempotent(self):
        script_dir = pathlib.Path(__file__).resolve().parent
        repo_root = pathlib.Path(
            subprocess.check_output(
                ["git", "-C", str(script_dir), "rev-parse", "--show-toplevel"],
                text=True,
            ).strip()
        )
        files = load_parts._read_package(self.downloads)

        self.assertEqual(
            load_parts.load_parts(self.downloads, repo_root),
            (0, len(files)),
        )

    def test_default_command_restores_to_repository_root(self):
        script = pathlib.Path(load_parts.__file__).resolve()
        repo_root = pathlib.Path(
            subprocess.check_output(
                ["git", "-C", str(script.parent), "rev-parse", "--show-toplevel"],
                text=True,
            ).strip()
        ).resolve()
        self.assertEqual(load_parts.DEFAULT_DESTINATION, repo_root)
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(script)],
                cwd=tmp,
                check=True,
                capture_output=True,
                text=True,
            )
        self.assertIn("wrote 0 files", result.stdout)
        self.assertIn(
            f"left {len(load_parts._read_package(self.downloads))} identical files unchanged",
            result.stdout,
        )

    def test_windows_style_checkout_preserves_checksums(self):
        script_dir = pathlib.Path(__file__).resolve().parent
        repo_root = pathlib.Path(
            subprocess.check_output(
                ["git", "-C", str(script_dir), "rev-parse", "--show-toplevel"],
                text=True,
            ).strip()
        )
        downloads_path = self.downloads.relative_to(repo_root).as_posix()
        tracked = subprocess.check_output(
            ["git", "-C", str(repo_root), "ls-files", "-z", "--", downloads_path]
        ).decode("utf-8").split("\0")
        tracked = [path for path in tracked if path]
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                ["git", "-C", str(repo_root), "-c", "core.autocrlf=true",
                 "checkout-index", "--prefix=" + tmp + os.sep, "--"] + tracked,
                check=True,
                capture_output=True,
            )
            package = pathlib.Path(tmp).joinpath(*downloads_path.split("/"))
            self.assertTrue(load_parts._read_package(package))

    def test_conflict_preflight_does_not_partially_extract(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = pathlib.Path(tmp) / "restored"
            files = load_parts._read_package(self.downloads)
            paths = sorted(files)
            conflict = destination.joinpath(*paths[-1].split("/"))
            untouched = destination.joinpath(*paths[0].split("/"))
            conflict.parent.mkdir(parents=True)
            conflict.write_bytes(b"different content")

            with self.assertRaisesRegex(ValueError, "refusing to overwrite different file"):
                load_parts.load_parts(self.downloads, destination)

            self.assertFalse(untouched.exists())

    def test_corrupt_package_is_rejected_before_destination_is_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = pathlib.Path(tmp) / "downloads"
            shutil.copytree(self.downloads, package)
            archive = next(package.glob("event-horizon-part-*.zip"))
            with archive.open("ab") as stream:
                stream.write(b"tampered")
            destination = pathlib.Path(tmp) / "restored"

            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                load_parts.load_parts(package, destination)

            self.assertFalse(destination.exists())

    def test_rejects_traversal_paths(self):
        for path in (
            "../outside.txt",
            "event-horizon/../../outside.txt",
            "event-horizon/research/../../outside.txt",
        ):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "unsafe archive path"):
                    load_parts._safe_parts(path)


if __name__ == "__main__":
    unittest.main()
