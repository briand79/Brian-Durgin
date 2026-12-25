import argparse
import hashlib
import html
import pathlib
import re
import subprocess
from urllib.parse import quote, urlparse


INDEX_PATH = pathlib.Path("SHAREABLE_FILES.md")
INDEX_DIRECTORY = pathlib.Path("shareable-index")
GENERATOR_PATH = pathlib.Path("tools/repository/generate_shareable_file_index.py")
MAX_FILES_PER_PAGE = 80
GENERATED_MARKER = "<!-- generated-shareable-index -->"


def _git(repo_root, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo_root), *args],
        text=True,
    ).strip()


def _repository_slug(repo_root):
    remote = _git(repo_root, "remote", "get-url", "origin")
    if remote.startswith("git@github.com:"):
        slug = remote.split(":", 1)[1]
    else:
        parsed = urlparse(remote)
        if parsed.netloc.lower() != "github.com":
            raise ValueError("origin must point to a github.com repository")
        slug = parsed.path.strip("/")
    if slug.endswith(".git"):
        slug = slug[:-4]
    if len(slug.split("/")) != 2:
        raise ValueError("could not determine GitHub repository from origin")
    return slug


def _markdown_label(path):
    return html.escape(path, quote=False).replace("[", "\\[").replace("]", "\\]")


def _sort_key(value):
    return value.casefold(), value


def _groups(paths):
    groups = []

    def split(directory, files):
        if len(files) <= MAX_FILES_PER_PAGE:
            groups.append((directory, files))
            return
        prefix = directory + "/" if directory else ""
        direct = []
        children = {}
        for path in files:
            relative = path[len(prefix):]
            if "/" not in relative:
                direct.append(path)
            else:
                child = relative.split("/", 1)[0]
                children.setdefault(prefix + child, []).append(path)
        for start in range(0, len(direct), MAX_FILES_PER_PAGE):
            groups.append((directory, direct[start:start + MAX_FILES_PER_PAGE]))
        for child in sorted(children, key=_sort_key):
            split(child, children[child])

    root_files = [path for path in paths if "/" not in path]
    for start in range(0, len(root_files), MAX_FILES_PER_PAGE):
        groups.append(("", root_files[start:start + MAX_FILES_PER_PAGE]))
    roots = {}
    for path in paths:
        if "/" in path:
            roots.setdefault(path.split("/", 1)[0], []).append(path)
    for directory in sorted(roots, key=_sort_key):
        split(directory, roots[directory])
    return groups


def _page_name(directory, number):
    label = pathlib.PurePosixPath(directory).name if directory else "repository-root"
    label = re.sub(r"[^a-zA-Z0-9_-]+", "-", label).strip("-")[:40] or "files"
    digest = hashlib.sha256(directory.encode("utf-8")).hexdigest()[:12]
    return f"{label}-{digest}-p{number}.md"


def _category(directory):
    parts = directory.split("/") if directory else []
    if len(parts) >= 3 and parts[:2] == ["sol-lattice", "sol_ai_lattice-2026-12-20"]:
        return "/".join(parts[:3])
    if parts[:2] == ["sol-lattice", "sol_ai_lattice-2026-12-20"]:
        return "/".join(parts[:2])
    return parts[0] if parts else ""


def _area_name(directory):
    return _page_name(directory, 1).replace("-p1.md", "-areas.md")


def _area_label(directory):
    prefix = "sol-lattice/sol_ai_lattice-2026-12-20/"
    if directory.startswith(prefix):
        return "Sol Lattice: " + directory[len(prefix):]
    if directory == "sol-lattice/sol_ai_lattice-2026-12-20":
        return "Sol Lattice: core"
    return directory + "/" if directory else "Repository root"


def _section_label(directory, category):
    if directory == category:
        return "Files in this area"
    if category and directory.startswith(category + "/"):
        return directory[len(category) + 1:] + "/"
    return directory + "/" if directory else "Repository root"


def generate(repo_root, *, check=False):
    repo_root = pathlib.Path(repo_root).resolve()
    repository = _repository_slug(repo_root)
    raw_paths = subprocess.check_output(
        ["git", "-C", str(repo_root), "ls-files", "-z"]
    )
    tracked = {
        path.decode("utf-8")
        for path in raw_paths.split(b"\0")
        if path
    }
    paths = {path for path in tracked
             if not path.startswith(INDEX_DIRECTORY.as_posix() + "/")}
    paths.update((INDEX_PATH.as_posix(), GENERATOR_PATH.as_posix()))
    paths = sorted(paths, key=_sort_key)
    groups = _groups(paths)

    page_numbers = {}
    pages = []
    for directory, files in groups:
        page_numbers[directory] = page_numbers.get(directory, 0) + 1
        pages.append((directory, _page_name(directory, page_numbers[directory]), files))
    categories = {}
    for directory, name, files in pages:
        categories.setdefault(_category(directory), []).append((directory, name, files))
    expected_names = {name for _, name, _ in pages}
    expected_names.update(_area_name(category) for category in categories)
    if len(expected_names) != len(pages) + len(categories):
        raise ValueError("generated index page names collide")

    output_dir = repo_root / INDEX_DIRECTORY
    if output_dir.exists():
        stale = []
        for path in output_dir.glob("*.md"):
            if path.name == "README.md":
                continue
            generated = path.read_text(encoding="utf-8").startswith(GENERATED_MARKER)
            if path.name in expected_names and not generated:
                raise ValueError("refusing to overwrite non-generated file: " + str(path))
            if path.name not in expected_names and generated:
                stale.append(path.name)
        if stale:
            raise ValueError(
                "obsolete generated index pages need review and removal: "
                + ", ".join(sorted(stale))
            )
    if not check:
        output_dir.mkdir(parents=True, exist_ok=True)

    generated = {}
    lines = [
        "# Shareable GitHub file index",
        "",
        "Repository: [" + repository + "](https://github.com/" + repository + ")",
        "",
        "Choose an area below to find links to its files. Links open files in",
        "the branch you are viewing. Files in the index directory are not counted",
        "as source files.",
        "",
        "Files indexed: " + format(len(paths), ",") + ".",
        "",
        "After adding or removing tracked files, see the",
        "[index maintenance guide](shareable-index/README.md).",
        "",
        "## Areas",
        "",
    ]
    for category in sorted(categories, key=_sort_key):
        area_name = _area_name(category)
        area_label = _area_label(category)
        entries = categories[category]
        count = sum(len(files) for _, _, files in entries)
        lines.append("- [" + _markdown_label(area_label) + "]("
                     + quote((INDEX_DIRECTORY / area_name).as_posix(), safe="/")
                     + f") - {count} files")
        area = [
            GENERATED_MARKER,
            "# " + _markdown_label(area_label),
            "",
            "[All areas](../SHAREABLE_FILES.md)",
            "",
            "Choose a section to see its file links.",
            "",
        ]
        for directory, name, files in entries:
            label = _section_label(directory, category)
            if page_numbers[directory] > 1:
                number = int(name.rsplit("-p", 1)[1].removesuffix(".md"))
                label += f" (part {number})"
            area.append("- [" + _markdown_label(label) + "](" + quote(name)
                        + f") - {len(files)} files")
            page = [
                GENERATED_MARKER,
                "# " + _markdown_label(label),
                "",
                "[All areas](../SHAREABLE_FILES.md) | ["
                + _markdown_label(area_label) + "](" + quote(area_name) + ")",
                "",
                "Names are relative to `" + (directory or "repository root") + "`.",
                "Links open files in the branch you are viewing.",
                "",
            ]
            page.extend(
                    "- [" + _markdown_label(
                        path[len(directory) + 1:] if directory else path
                    ) + "](../" + quote(path, safe="/") + ")"
                for path in files
            )
            page.append("")
            generated[INDEX_DIRECTORY / name] = "\n".join(page)
        area.append("")
        generated[INDEX_DIRECTORY / area_name] = "\n".join(area)

    lines.append("")
    generated[INDEX_PATH] = "\n".join(lines)
    if check:
        problems = []
        for path in paths:
            if not (repo_root / path).is_file():
                problems.append(f"missing tracked file: {path}")
        for path, content in generated.items():
            if path.as_posix() not in tracked:
                problems.append(f"index page is not tracked: {path.as_posix()}")
            destination = repo_root / path
            if not destination.is_file():
                problems.append(f"missing index page: {path.as_posix()}")
            elif destination.read_text(encoding="utf-8") != content:
                problems.append(f"outdated index page: {path.as_posix()}")
        if problems:
            raise ValueError("shareable index check failed:\n" + "\n".join(problems))
    else:
        for path, content in generated.items():
            (repo_root / path).write_text(content, encoding="utf-8", newline="\n")
    return len(paths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate or verify shareable file indexes.")
    parser.add_argument("--check", action="store_true",
                        help="verify tracked index pages without changing files")
    args = parser.parse_args()
    repository_root = pathlib.Path(
        _git(pathlib.Path(__file__).resolve().parent, "rev-parse", "--show-toplevel")
    )
    try:
        count = generate(repository_root, check=args.check)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    action = "Verified" if args.check else "Indexed"
    print(action + " " + format(count, ",") + " files.")
