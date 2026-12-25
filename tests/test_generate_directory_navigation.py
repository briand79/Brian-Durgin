import pathlib
import subprocess
import sys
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

    def test_check_reports_stale_navigation_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            readme = root / "README.md"
            readme.write_text("# Guidance\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
            generate(root)
            self.assertEqual(generate(root, check=True), 1)
            windows_content = (
                readme.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            )
            readme.write_bytes(windows_content)
            self.assertEqual(generate(root, check=True), 1)
            self.assertEqual(readme.read_bytes(), windows_content)

            (root / "new file.txt").write_text("content", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "new file.txt"], check=True)
            before = readme.read_bytes()
            with self.assertRaisesRegex(ValueError, "outdated directory navigation: README.md"):
                generate(root, check=True)
            self.assertEqual(readme.read_bytes(), before)

            script = (
                pathlib.Path(__file__).resolve().parents[1] / "tools" / "repository"
                / "generate_directory_navigation.py"
            )
            result = subprocess.run(
                [sys.executable, str(script), "--check"], cwd=root,
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("outdated directory navigation: README.md", result.stderr)
            self.assertEqual(readme.read_bytes(), before)

    def test_check_reports_missing_navigation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            readme = root / "README.md"
            readme.write_text("# Guidance\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
            with self.assertRaisesRegex(ValueError, "outdated directory navigation: README.md"):
                generate(root, check=True)
            self.assertEqual(readme.read_text(encoding="utf-8"), "# Guidance\n")


if __name__ == "__main__":
    unittest.main()
