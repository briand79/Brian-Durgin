import pathlib
import re
import subprocess
import unittest
from urllib.parse import unquote, urlsplit


ROOT = pathlib.Path(__file__).resolve().parents[1]
SUBSYSTEMS = "sol-lattice/sol_ai_lattice-2026-12-20"
ENTRY_PAGES = (
    "docs/START_HERE.md",
    "bitcoin/cheat-sheets/START_HERE.md",
    f"{SUBSYSTEMS}/lattice/cheat-sheets/START_HERE.md",
    f"{SUBSYSTEMS}/lattice/cheat-sheets/shortcuts.md",
    f"{SUBSYSTEMS}/q9/cheat-sheets/START_HERE.md",
    f"{SUBSYSTEMS}/q9/cheat-sheets/build-film.md",
    f"{SUBSYSTEMS}/q9/cheat-sheets/build-film-a89.md",
    f"{SUBSYSTEMS}/plane-omega-prime/cheat-sheets/START_HERE.md",
    f"{SUBSYSTEMS}/plane-omega-prime/cheat-sheets/shortcuts.md",
    f"{SUBSYSTEMS}/event-horizon/cheat-sheets/START_HERE.md",
    f"{SUBSYSTEMS}/event-horizon/cheat-sheets/shortcuts.md",
)


class StartPageLinkTests(unittest.TestCase):
    def test_local_links_are_tracked_files(self):
        output = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
        tracked = {p.decode("utf-8") for p in output.split(b"\0") if p}
        for name in ENTRY_PAGES:
            page = ROOT / name
            with self.subTest(page=name):
                self.assertIn(name, tracked)
                self.assertTrue(page.is_file(), f"Missing page: {name}")
            if not page.is_file():
                continue
            links = re.findall(r"(?<!!)\[[^\]]+\]\(([^)]+)\)", page.read_text(encoding="utf-8"))
            for link in links:
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                target = (page.parent / unquote(url.path)).resolve()
                with self.subTest(page=name, link=link):
                    self.assertTrue(target.is_relative_to(ROOT), f"Outside repository: {link}")
                    relative = target.relative_to(ROOT).as_posix()
                    self.assertTrue(target.is_file(), f"Missing target: {relative}")
                    self.assertIn(relative, tracked, f"Untracked target: {relative}")


if __name__ == "__main__":
    unittest.main()
