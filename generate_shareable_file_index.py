import html
import pathlib
import subprocess
from urllib.parse import quote, urlparse


INDEX_PATH = pathlib.Path("SHAREABLE_FILES.md")
GENERATOR_PATH = pathlib.Path("generate_shareable_file_index.py")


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


def generate(repo_root):
    repo_root = pathlib.Path(repo_root).resolve()
    branch = _git(repo_root, "branch", "--show-current")
    if not branch:
        branch = _git(repo_root, "rev-parse", "HEAD")
    repository = _repository_slug(repo_root)
    raw_paths = subprocess.check_output(
        ["git", "-C", str(repo_root), "ls-files", "-z"]
    )
    paths = {
        path.decode("utf-8")
        for path in raw_paths.split(b"\0")
        if path
    }
    paths.update((INDEX_PATH.as_posix(), GENERATOR_PATH.as_posix()))

    ref = quote(branch, safe="")
    lines = [
        "# Shareable GitHub file index",
        "",
        "Repository: [" + repository + "](https://github.com/" + repository + ")",
        "Branch: `" + branch + "`",
        "",
        "This index links to every tracked file in this branch. Each link opens",
        "the file on GitHub. Regenerate it after adding files with",
        "`python generate_shareable_file_index.py`.",
        "",
        "Files indexed: " + format(len(paths), ",") + ".",
        "",
    ]

    groups = {}
    for path in sorted(paths, key=lambda value: (value.casefold(), value)):
        group = path.split("/", 1)[0] if "/" in path else "Repository root"
        groups.setdefault(group, []).append(path)

    for group in sorted(groups, key=lambda value: (value.casefold(), value)):
        heading = "Repository root" if group == "Repository root" else group
        lines.extend(["## " + heading, ""])
        for path in groups[group]:
            file_url = (
                "https://github.com/"
                + repository
                + "/blob/"
                + ref
                + "/"
                + quote(path, safe="/")
            )
            lines.append("- [" + _markdown_label(path) + "](" + file_url + ")")
        lines.append("")

    index = repo_root / INDEX_PATH
    index.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return len(paths)


if __name__ == "__main__":
    repository_root = pathlib.Path(
        _git(pathlib.Path(__file__).resolve().parent, "rev-parse", "--show-toplevel")
    )
    print("Indexed " + format(generate(repository_root), ",") + " files.")
