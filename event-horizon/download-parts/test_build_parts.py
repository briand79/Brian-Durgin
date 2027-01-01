import pathlib
import subprocess
import tempfile
import unittest
import zipfile
from unittest import mock

import build_parts


class DownloadPartsTests(unittest.TestCase):
    def test_featured_links_follow_the_generated_part_assignment(self):
        source = "audits/gate07-research-2026-12-20/gate07_calculator.py"
        entries = {
            "a.txt": {"data": b"first", "mode": 0o100644},
            source: {"data": b"calculator", "mode": 0o100644},
        }
        with tempfile.TemporaryDirectory() as tmp:
            summaries = build_parts.create_archives(entries, tmp, max_part_bytes=10)
            build_parts.write_package_metadata(tmp, entries, summaries, 10)
            readme = (pathlib.Path(tmp) / "README.md").read_text(encoding="utf-8")
            assigned = next(part["name"] for part in summaries if source in part["paths"])
            self.assertIn(
                "[Gate 07 calculator](../../research/" + source + ")"
                " — [" + assigned + "](" + assigned + ")",
                readme,
            )
            self.assertNotIn("[Gate 07 cheat sheet]", readme)
            self.assertIn("use **all** parts", readme)
            for heading in ("Start here", "Overview", "Index", "Manifest", "Notes"):
                self.assertIn("## " + heading, readme)
            self.assertIn("[MANIFEST.csv](MANIFEST.csv)", readme)

    def test_partition_keeps_groups_and_caps_source_bytes(self):
        sizes = {
            "audits/gate07/a.md": 4,
            "audits/gate07/b.md": 4,
            "code/full_cad/part_a/a.svg": 6,
            "code/full_cad/part_a/b.svg": 3,
            "code/physics/result.json": 5,
        }
        parts = build_parts.partition_files(sizes, max_part_bytes=10)
        flattened = [path for part in parts for path in part]
        self.assertEqual(sorted(flattened), sorted(sizes))
        self.assertEqual(len(flattened), len(set(flattened)))
        for part in parts:
            self.assertLessEqual(sum(sizes[path] for path in part), 10)
        self.assertTrue(
            any(
                set(part) == {"audits/gate07/a.md", "audits/gate07/b.md"}
                for part in parts
            )
        )

    def test_zip_parts_preserve_paths_and_contents(self):
        file_entries = {
            "audits/gate07/a.md": {"data": b"alpha", "mode": 0o100644},
            "code/run_tests.sh": {"data": b"#!/bin/sh\nexit 0\n", "mode": 0o100755},
            "code/sub/result.json": {"data": b'{"ok":true}\n', "mode": 0o100644},
        }
        with tempfile.TemporaryDirectory() as tmp:
            output = pathlib.Path(tmp) / "downloads"
            summaries = build_parts.create_archives(
                file_entries, output, max_part_bytes=20
            )
            seen = {}
            for summary in summaries:
                archive_path = output / summary["name"]
                with zipfile.ZipFile(archive_path) as archive:
                    for name in archive.namelist():
                        self.assertTrue(name.startswith("event-horizon/research/"))
                        source_path = name.removeprefix("event-horizon/research/")
                        seen[source_path] = archive.read(name)
            self.assertEqual(
                seen,
                {path: entry["data"] for path, entry in file_entries.items()},
            )

    def test_rejects_a_single_file_over_the_limit(self):
        with self.assertRaisesRegex(ValueError, "exceeds the part-size limit"):
            build_parts.partition_files({"one/file.bin": 11}, max_part_bytes=10)

    def test_default_limit_preserves_large_research_document_intact(self):
        entries = {
            "complete.md": {"data": b"x" * 2615020, "mode": 0o100644},
            "notes.md": {"data": b"notes\n", "mode": 0o100644},
        }
        with tempfile.TemporaryDirectory() as tmp:
            parts = build_parts.create_archives(entries, tmp)
            self.assertEqual(len(parts), 1)
            self.assertLessEqual(parts[0]["source_bytes"], build_parts.MAX_PART_BYTES)
            with zipfile.ZipFile(pathlib.Path(tmp) / parts[0]["name"]) as archive:
                self.assertEqual(
                    archive.read(build_parts.ARCHIVE_ROOT + "/complete.md"),
                    entries["complete.md"]["data"],
                )

    def test_failed_zip_write_preserves_existing_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = pathlib.Path(tmp) / "part.zip"
            archive.write_bytes(b"existing")
            entries = {"file.txt": {"data": b"data", "mode": 0o100644}}
            with mock.patch.object(zipfile.ZipFile, "writestr", side_effect=OSError("write failed")):
                with self.assertRaisesRegex(OSError, "write failed"):
                    build_parts._write_zip(archive, entries, ["file.txt"])
            self.assertEqual(archive.read_bytes(), b"existing")
            self.assertEqual(list(pathlib.Path(tmp).iterdir()), [archive])

    def test_generated_parts_reconstruct_all_tracked_files(self):
        script_dir = pathlib.Path(__file__).resolve().parent
        repo_root = pathlib.Path(
            subprocess.check_output(
                ["git", "-C", str(script_dir), "rev-parse", "--show-toplevel"],
                text=True,
            ).strip()
        )
        entries = build_parts._tracked_files(repo_root)
        downloads = script_dir / "downloads"
        build_parts.verify_archives(entries, downloads)

        with (downloads / "MANIFEST.csv").open(
            "r", encoding="utf-8", newline=""
        ) as stream:
            rows = list(build_parts.csv.DictReader(stream))
        self.assertEqual(len(rows), len(entries))
        self.assertEqual({row["source_path"] for row in rows}, set(entries))
        for row in rows:
            content = entries[row["source_path"]]["data"]
            self.assertEqual(int(row["bytes"]), len(content))
            self.assertEqual(
                row["sha256"],
                build_parts.hashlib.sha256(content).hexdigest(),
            )
            self.assertTrue((downloads / row["part"]).is_file())
        manifest_by_part = {}
        for row in rows:
            manifest_by_part.setdefault(row["part"], set()).add(row["source_path"])
        for part, source_paths in manifest_by_part.items():
            with zipfile.ZipFile(downloads / part) as archive:
                archived_paths = {
                    pathlib.PurePosixPath(name)
                    .relative_to(build_parts.ARCHIVE_ROOT)
                    .as_posix()
                    for name in archive.namelist()
                }
            self.assertEqual(archived_paths, source_paths)

        checksums = {}
        for line in (downloads / "SHA256SUMS").read_text(
            encoding="utf-8"
        ).splitlines():
            digest, name = line.split("  ", 1)
            checksums[name] = digest
        expected_checksums = {
            path.name for path in downloads.glob("event-horizon-part-*.zip")
        } | {"MANIFEST.csv", "README.md"}
        self.assertEqual(set(checksums), expected_checksums)
        for name, digest in checksums.items():
            self.assertEqual(digest, build_parts._sha256(downloads / name))

    def test_csv_archive_uses_exact_git_blob_bytes(self):
        script_dir = pathlib.Path(__file__).resolve().parent
        repo_root = pathlib.Path(
            subprocess.check_output(
                ["git", "-C", str(script_dir), "rev-parse", "--show-toplevel"],
                text=True,
            ).strip()
        )
        repo_path = (
            build_parts.SOURCE_PREFIX
            / "audits/gate07-phase3-blackness-2026-12-20/gate07_blackness_summary.csv"
        ).as_posix()
        index_record = subprocess.check_output(
            ["git", "-C", str(repo_root), "ls-files", "--stage", "--", repo_path]
        ).split(b"\0", 1)[0]
        object_id = index_record.split(b"\t", 1)[0].split()[1]
        expected = subprocess.check_output(
            ["git", "-C", str(repo_root), "cat-file", "blob", object_id]
        )
        entries = build_parts._tracked_files(repo_root)
        relative = pathlib.PurePosixPath(repo_path).relative_to(
            build_parts.SOURCE_PREFIX
        ).as_posix()
        self.assertEqual(entries[relative]["data"], expected)

    def test_gate07_audit_checksums_match_packaged_contents(self):
        downloads = pathlib.Path(__file__).resolve().parent / "downloads"
        for directory in (
            "gate07-research-2026-12-20",
            "gate07-phase2-thermal-sources-2026-12-20",
        ):
            with self.subTest(directory=directory):
                prefix = "event-horizon/research/audits/" + directory + "/"
                contents = {}
                for path in downloads.glob("event-horizon-part-*.zip"):
                    with zipfile.ZipFile(path) as archive:
                        for name in archive.namelist():
                            if name.startswith(prefix):
                                contents[name[len(prefix):]] = archive.read(name)
                manifest = contents["SHA256SUMS"].decode("utf-8").splitlines()
                self.assertTrue(manifest)
                for line in manifest:
                    digest, name = line.split("  ", 1)
                    self.assertEqual(
                        digest,
                        build_parts.hashlib.sha256(contents[name]).hexdigest(),
                        name,
                    )


if __name__ == "__main__":
    unittest.main()
