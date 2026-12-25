"""Add directory navigation to the README of each Git-tracked folder."""

import argparse
import html
import pathlib
import subprocess
from urllib.parse import quote


START = "<!-- directory-navigation:start -->"
END = "<!-- directory-navigation:end -->"
GENERATED_DOWNLOADS = (
    "event-horizon/download-parts/downloads"
)


def _link(label, target):
    label = html.escape(label, quote=False).replace("[", "\\[").replace("]", "\\]")
    return "[" + label + "](" + quote(target, safe="/") + ")"


def _navigation(directory, files, children):
    lines = [
        START,
        "## Start here",
        "",
        "Read the existing guidance in this README, then use the index to browse",
        "subfolders and the manifest to find files in this folder.",
        "",
        "## Overview",
        "",
        f"This folder contains {len(files)} tracked files and {len(children)} "
        "tracked subfolders.",
        "",
        "## Index",
        "",
    ]
    if directory != ".":
        lines.append("- " + _link("Parent folder", "../README.md"))
    lines.extend("- " + _link(child + "/", child + "/README.md") for child in children)
    if not children:
        if directory != ".":
            lines.append("")
        lines.append("There are no tracked subfolders.")
    lines.extend(["", "## Manifest", ""])
    lines.extend("- " + _link(name, name) for name in files)
    lines.extend([
        "",
        "## Notes",
        "",
        "This is a snapshot of Git-tracked files; ignored and untracked files",
        "are not listed. Refer to the existing documentation for usage, status,",
        "and limitations.",
        END,
        "",
    ])
    return "\n".join(lines)


def generate(repo_root, *, check=False):
    root = pathlib.Path(repo_root)
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        check=True,
        capture_output=True,
    )
    paths = [path.decode("utf-8") for path in result.stdout.split(b"\0") if path]
    tree = {".": {"files": set(), "children": set()}}
    for path in paths:
        parts = pathlib.PurePosixPath(path).parts
        directory = "."
        for component in parts[:-1]:
            tree[directory]["children"].add(component)
            directory = component if directory == "." else directory + "/" + component
            tree.setdefault(directory, {"files": set(), "children": set()})
        tree[directory]["files"].add(parts[-1])

    outdated = []
    for directory, entries in tree.items():
        if "README.md" not in entries["files"]:
            raise ValueError(f"{directory} has no tracked README.md")
        if directory == GENERATED_DOWNLOADS:
            continue
        readme = root.joinpath(*pathlib.PurePosixPath(directory).parts, "README.md")
        original = readme.read_bytes().decode("utf-8")
        content = original
        block = _navigation(
            directory,
            sorted(entries["files"], key=str.casefold),
            sorted(entries["children"], key=str.casefold),
        )
        if START in content or END in content:
            if content.count(START) != 1 or content.count(END) != 1:
                raise ValueError(f"{readme} has invalid navigation markers")
            before, after = content.split(START, 1)
            _, after = after.split(END, 1)
            content = before + block.rstrip("\n") + after
        else:
            content = content.rstrip("\r\n") + "\n\n" + block
        if check:
            if content.replace("\r\n", "\n") != original.replace("\r\n", "\n"):
                outdated.append(readme.relative_to(root).as_posix())
        elif content != original:
            readme.write_bytes(content.encode("utf-8"))
    if outdated:
        raise ValueError("outdated directory navigation: " + ", ".join(sorted(outdated)))
    return len(tree)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate or verify directory navigation.")
    parser.add_argument("--check", action="store_true",
                        help="verify navigation without changing files")
    args = parser.parse_args()
    try:
        count = generate(pathlib.Path.cwd(), check=args.check)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    action = "Verified" if args.check else "Updated"
    print(f"{action} navigation for {count} tracked folders.")
