import pathlib
import subprocess
import tempfile
import unittest

from tools.repository.generate_directory_navigation import END, START, generate


class DirectoryNavigationTests(unittest.TestCase):
    def test_preserves_guidance_lists_tracked_entries_and_is_repeatable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            (root / "README.md").write_bytes(b"# Original\r\nKeep this text.\r\n")
            child = root / "child folder"
            child.mkdir()
            (child / "README.md").write_text("# Child\n", encoding="utf-8")
            (child / "file #1.txt").write_text("content", encoding="utf-8")
            (child / "untracked.txt").write_text("private", encoding="utf-8")
            subprocess.run(
                ["git", "-C", str(root), "add", "README.md",
                 "child folder/README.md", "child folder/file #1.txt"],
                check=True,
            )

            self.assertEqual(generate(root), 2)
            first = (root / "README.md").read_bytes()
            self.assertTrue(first.startswith(b"# Original\r\nKeep this text."))
            self.assertIn(b"](child%20folder/README.md)", first)
            child_readme = (child / "README.md").read_text(encoding="utf-8")
            self.assertIn("](file%20%231.txt)", child_readme)
            self.assertNotIn("untracked.txt", child_readme)
            for heading in ("Start here", "Overview", "Index", "Manifest", "Notes"):
                self.assertIn("## " + heading, child_readme)
            self.assertEqual(child_readme.count(START), 1)
            self.assertEqual(child_readme.count(END), 1)
            generate(root)
            self.assertEqual((root / "README.md").read_bytes(), first)

    def test_missing_readme_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            (root / "data.txt").write_text("content", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "data.txt"], check=True)
            with self.assertRaisesRegex(ValueError, "no tracked README.md"):
                generate(root)


if __name__ == "__main__":
    unittest.main()
