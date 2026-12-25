import pathlib
import re
import subprocess
import tempfile
import unittest
from urllib.parse import unquote

from tools.repository.generate_shareable_file_index import (
    GENERATED_MARKER,
    GENERATOR_PATH,
    MAX_FILES_PER_PAGE,
    generate,
)


class ShareableFileIndexTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = pathlib.Path(self.directory.name)
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True)
        subprocess.run(
            ["git", "-C", str(self.root), "remote", "add", "origin",
             "https://github.com/example/project.git"],
            check=True,
        )
        for name in ("SHAREABLE_FILES.md",):
            (self.root / name).write_text("content", encoding="utf-8")
        generator = self.root / GENERATOR_PATH
        generator.parent.mkdir(parents=True, exist_ok=True)
        generator.write_text("content", encoding="utf-8")

    def write(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("content", encoding="utf-8")

    def stage(self):
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True)

    def test_links_follow_viewed_branch_and_escape_paths(self):
        self.write("folder/file #1.md")
        self.write("folder/untracked.txt")
        subprocess.run(
            ["git", "-C", str(self.root), "add", "folder/file #1.md"],
            check=True,
        )
        generate(self.root)

        index = (self.root / "SHAREABLE_FILES.md").read_text(encoding="utf-8")
        pages = list((self.root / "shareable-index").glob("*.md"))
        page = next(p.read_text(encoding="utf-8") for p in pages
                    if "file%20%231.md" in p.read_text(encoding="utf-8"))
        self.assertIn("[file #1.md](../folder/file%20%231.md)", page)
        self.assertNotIn("untracked.txt", page)
        self.assertNotIn("/blob/", index + page)
        self.assertIn("](../SHAREABLE_FILES.md)", page)
        page_name = next(p.name for p in pages
                         if "file%20%231.md" in p.read_text(encoding="utf-8"))
        area = next(p for p in pages if p.name.endswith("-areas.md")
                    and f"]({page_name})" in p.read_text(encoding="utf-8"))
        self.assertIn("](shareable-index/" + area.name + ")", index)

    def test_nested_sections_use_short_relative_labels(self):
        for i in range(81):
            self.write(f"subsystem/long-section/file-{i}.txt")
        self.stage()
        generate(self.root)
        area = next((self.root / "shareable-index").glob("subsystem-*-areas.md"))
        area_text = area.read_text(encoding="utf-8")
        self.assertIn("[long-section/ (part 1)]", area_text)
        self.assertNotIn("[subsystem/long-section/]", area_text)
        page = next((self.root / "shareable-index").glob("long-section-*-p1.md"))
        content = page.read_text(encoding="utf-8")
        self.assertIn("[file-0.txt](../subsystem/long-section/file-0.txt)", content)

    def test_large_areas_are_split_and_every_tracked_file_is_linked_once(self):
        for i in range(165):
            self.write(f"subsystem/code/package-{i // 55}/file-{i}.txt")
        self.write("subsystem/README.md")
        self.stage()
        generate(self.root)
        index = (self.root / "SHAREABLE_FILES.md").read_text(encoding="utf-8")
        pages = list((self.root / "shareable-index").glob("*-p*.md"))
        areas = list((self.root / "shareable-index").glob("*-areas.md"))
        for area in areas:
            self.assertIn("(shareable-index/" + area.name + ")", index)
        area_contents = [p.read_text(encoding="utf-8") for p in areas]
        links = []
        for page in pages:
            self.assertTrue(any(f"]({page.name})" in area for area in area_contents))
            content = page.read_text(encoding="utf-8")
            targets = re.findall(r"^\- \[.*\]\(\.\./([^)]*)\)$", content, re.MULTILINE)
            self.assertLessEqual(len(targets), MAX_FILES_PER_PAGE)
            links.extend(unquote(target) for target in targets)
        tracked = subprocess.check_output(
            ["git", "-C", str(self.root), "ls-files"], text=True
        ).splitlines()
        self.assertCountEqual(links, tracked)
        first = {p.name: p.read_bytes() for p in pages}
        self.stage()
        generate(self.root)
        self.assertEqual(first, {p.name: p.read_bytes() for p in pages})

    def test_stale_generated_pages_are_reported_without_deleting_them(self):
        self.stage()
        generate(self.root)
        stale = self.root / "shareable-index" / "old.md"
        stale.write_text(GENERATED_MARKER + "\nold\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "obsolete generated index pages"):
            generate(self.root)
        self.assertTrue(stale.exists())

    def test_refuses_to_overwrite_a_non_generated_page(self):
        self.stage()
        generate(self.root)
        page = next((self.root / "shareable-index").glob("*-p1.md"))
        page.write_text("Personal notes\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "refusing to overwrite non-generated"):
            generate(self.root)
        self.assertEqual(page.read_text(encoding="utf-8"), "Personal notes\n")

    def test_check_detects_outdated_links_without_writing(self):
        self.write("folder/file.txt")
        self.stage()
        generate(self.root)
        self.stage()
        self.assertEqual(generate(self.root, check=True), 3)
        page = next(p for p in (self.root / "shareable-index").glob("*-p1.md")
                    if "../folder/file.txt" in p.read_text(encoding="utf-8"))
        damaged = page.read_text(encoding="utf-8").replace(
            "../folder/file.txt", "../folder/missing.txt"
        )
        page.write_text(damaged, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "outdated index page"):
            generate(self.root, check=True)
        self.assertEqual(page.read_text(encoding="utf-8"), damaged)

    def test_check_detects_untracked_pages_and_missing_sources(self):
        self.write("folder/file.txt")
        self.stage()
        generate(self.root)
        with self.assertRaisesRegex(ValueError, "index page is not tracked"):
            generate(self.root, check=True)
        self.stage()
        (self.root / "folder" / "file.txt").unlink()
        with self.assertRaisesRegex(ValueError, "missing tracked file: folder/file.txt"):
            generate(self.root, check=True)

    def test_check_detects_added_files_and_missing_index_pages(self):
        self.write("folder/first.txt")
        self.stage()
        generate(self.root)
        self.stage()
        self.write("folder/second.txt")
        subprocess.run(["git", "-C", str(self.root), "add", "folder/second.txt"],
                       check=True)
        with self.assertRaisesRegex(ValueError, "outdated index page"):
            generate(self.root, check=True)
        generate(self.root)
        page = next((self.root / "shareable-index").glob("folder-*-p1.md"))
        page.unlink()
        with self.assertRaisesRegex(ValueError, "missing index page"):
            generate(self.root, check=True)


if __name__ == "__main__":
    unittest.main()
