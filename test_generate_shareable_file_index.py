import pathlib
import subprocess
import tempfile
import unittest

from generate_shareable_file_index import generate


class ShareableFileIndexTests(unittest.TestCase):
    def test_links_follow_the_viewed_branch_and_escape_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            subprocess.run(
                ["git", "-C", str(root), "remote", "add", "origin",
                 "https://github.com/example/project.git"],
                check=True,
            )
            (root / "folder").mkdir()
            (root / "folder" / "file #1.md").write_text("content", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "folder"], check=True)

            generate(root)

            index = (root / "SHAREABLE_FILES.md").read_text(encoding="utf-8")
            self.assertIn("](folder/file%20%231.md)", index)
            self.assertNotIn("/blob/", index)


if __name__ == "__main__":
    unittest.main()
