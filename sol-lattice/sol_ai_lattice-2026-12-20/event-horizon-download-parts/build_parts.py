import csv
import hashlib
import pathlib
import subprocess
import zipfile

SOURCE_PREFIX = pathlib.PurePosixPath(
    "sol-lattice/sol_ai_lattice-2026-12-20/event-horizon"
)
ARCHIVE_ROOT = "event-horizon"
MAX_PART_BYTES = 1024 * 1024
ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
OUTPUT_DIR = pathlib.Path(__file__).resolve().parent / "downloads"


def partition_files(file_sizes, max_part_bytes=MAX_PART_BYTES):
    if max_part_bytes <= 0:
        raise ValueError("max_part_bytes must be positive")
    if any(size < 0 for size in file_sizes.values()):
        raise ValueError("file sizes cannot be negative")

    groups = []

    def split_group(paths, prefix=""):
        size = sum(file_sizes[path] for path in paths)
        if size <= max_part_bytes:
            groups.append(sorted(paths))
            return
        if len(paths) == 1:
            raise ValueError(paths[0] + " exceeds the part-size limit")

        children = {}
        for path in paths:
            remainder = path[len(prefix):].lstrip("/") if prefix else path
            child = remainder.split("/", 1)[0]
            child_prefix = prefix + "/" + child if prefix else child
            children.setdefault(child_prefix, []).append(path)

        for child_prefix in sorted(children):
            split_group(children[child_prefix], child_prefix)

    split_group(sorted(file_sizes))
    packed = []
    current = []
    current_size = 0
    for group in groups:
        group_size = sum(file_sizes[path] for path in group)
        if current and current_size + group_size > max_part_bytes:
            packed.append(current)
            current = []
            current_size = 0
        current.extend(group)
        current_size += group_size
    if current:
        packed.append(current)
    return packed


def _write_zip(path, file_entries, paths):
    with zipfile.ZipFile(
        path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for source_path in paths:
            entry = file_entries[source_path]
            info = zipfile.ZipInfo(
                ARCHIVE_ROOT + "/" + source_path, date_time=ZIP_TIMESTAMP
            )
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = (entry["mode"] & 0xFFFF) << 16
            archive.writestr(info, entry["data"], compress_type=zipfile.ZIP_DEFLATED)


def create_archives(file_entries, output_dir, max_part_bytes=MAX_PART_BYTES):
    sizes = {path: len(entry["data"]) for path, entry in file_entries.items()}
    parts = partition_files(sizes, max_part_bytes)
    output_dir = pathlib.Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    expected_names = {
        "event-horizon-part-" + format(index, "02d") + ".zip"
        for index in range(1, len(parts) + 1)
    }
    for old_path in output_dir.glob("event-horizon-part-*.zip"):
        if old_path.name not in expected_names:
            old_path.unlink()

    summaries = []
    for index, paths in enumerate(parts, 1):
        name = "event-horizon-part-" + format(index, "02d") + ".zip"
        archive_path = output_dir / name
        _write_zip(archive_path, file_entries, paths)
        summaries.append(
            {
                "name": name,
                "files": len(paths),
                "source_bytes": sum(sizes[path] for path in paths),
                "archive_bytes": archive_path.stat().st_size,
                "sha256": _sha256(archive_path),
                "paths": paths,
            }
        )
    verify_archives(file_entries, output_dir, max_part_bytes)
    return summaries


def verify_archives(file_entries, output_dir, max_part_bytes=MAX_PART_BYTES):
    output_dir = pathlib.Path(output_dir)
    expected_paths = set(file_entries)
    seen_paths = set()
    archives = sorted(output_dir.glob("event-horizon-part-*.zip"))
    if not archives:
        raise ValueError("no Event Horizon part archives found")
    for archive_path in archives:
        total_bytes = 0
        with zipfile.ZipFile(archive_path) as archive:
            damaged = archive.testzip()
            if damaged:
                raise ValueError(archive_path.name + " has a damaged entry: " + damaged)
            for info in archive.infolist():
                if info.is_dir():
                    continue
                member = pathlib.PurePosixPath(info.filename)
                try:
                    source_path = member.relative_to(ARCHIVE_ROOT).as_posix()
                except ValueError as exc:
                    raise ValueError(
                        archive_path.name + " contains an unexpected path"
                    ) from exc
                if source_path not in expected_paths:
                    raise ValueError(
                        archive_path.name + " contains an untracked file: " + source_path
                    )
                if source_path in seen_paths:
                    raise ValueError("source file appears in multiple parts: " + source_path)
                actual = archive.read(info.filename)
                if actual != file_entries[source_path]["data"]:
                    raise ValueError("source content mismatch: " + source_path)
                total_bytes += len(actual)
                seen_paths.add(source_path)
        if total_bytes > max_part_bytes:
            raise ValueError(archive_path.name + " exceeds the source-content size limit")
    missing = sorted(expected_paths - seen_paths)
    if missing:
        raise ValueError("source files missing from archives: " + ", ".join(missing))


def _sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _tracked_files(repo_root):
    result = subprocess.run(
        [
            "git",
            "-C",
            str(repo_root),
            "ls-files",
            "--stage",
            "-z",
            "--",
            SOURCE_PREFIX.as_posix(),
        ],
        check=True,
        capture_output=True,
    )
    entries = {}
    for record in result.stdout.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode = int(metadata.split(b" ", 1)[0], 8)
        repo_path = raw_path.decode("utf-8")
        relative = pathlib.PurePosixPath(repo_path).relative_to(SOURCE_PREFIX).as_posix()
        source = repo_root.joinpath(*repo_path.split("/"))
        if not source.is_file():
            raise FileNotFoundError("tracked Event Horizon file is missing: " + repo_path)
        entries[relative] = {"data": source.read_bytes(), "mode": mode}
    if not entries:
        raise RuntimeError("no tracked Event Horizon files found")
    return entries


def write_package_metadata(output_dir, entries, summaries, max_part_bytes):
    output_dir = pathlib.Path(output_dir)
    manifest_path = output_dir / "MANIFEST.csv"
    with manifest_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("part", "source_path", "bytes", "sha256"))
        for summary in summaries:
            for source_path in summary["paths"]:
                data = entries[source_path]["data"]
                writer.writerow(
                    (
                        summary["name"],
                        source_path,
                        len(data),
                        hashlib.sha256(data).hexdigest(),
                    )
                )

    total_bytes = sum(len(entry["data"]) for entry in entries.values())
    readme = [
        "# Event Horizon download parts",
        "",
        "These ZIPs split the Git-tracked Event Horizon files for smaller downloads.",
        "The original `event-horizon/` folder is unchanged. Generated caches and",
        "other untracked files are not included.",
        "",
        "Download every part and extract all ZIPs into",
        "`sol-lattice/sol_ai_lattice-2026-12-20/`. Each archive preserves the",
        "`event-horizon/...` paths, so the extracted files merge back into the",
        "original directory tree.",
        "",
        "To verify and extract the package safely, run from the repository root:",
        "",
        "```powershell",
        "python .\\sol-lattice\\sol_ai_lattice-2026-12-20\\event-horizon-download-parts\\load_parts.py",
        "```",
        "",
        "The loader validates checksums and file hashes, rejects unsafe paths,",
        "and leaves identical existing files unchanged. It refuses to overwrite",
        "a file with different contents. Use `--destination <folder>` to restore",
        "into another directory.",
        "",
        "Each part contains at most "
        + format(max_part_bytes)
        + " bytes of uncompressed source content.",
        "",
        "| Archive | Files | Source size | ZIP size | SHA-256 |",
        "|---|---:|---:|---:|---|",
    ]
    for summary in summaries:
        readme.append(
            "| ["
            + summary["name"]
            + "]("
            + summary["name"]
            + ")"
            + " | "
            + str(summary["files"])
            + " | "
            + str(summary["source_bytes"])
            + " bytes | "
            + str(summary["archive_bytes"])
            + " bytes | `"
            + summary["sha256"]
            + "` |"
        )
    readme.extend(
        [
            "",
            "Total: "
            + str(len(entries))
            + " tracked files, "
            + str(total_bytes)
            + " uncompressed bytes.",
            "`MANIFEST.csv` maps every source file to its part and records its",
            "size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.",
            "",
            "Regenerate from the repository root with:",
            "",
            "```powershell",
            "python .\\sol-lattice\\sol_ai_lattice-2026-12-20\\event-horizon-download-parts\\build_parts.py",
            "```",
            "",
        ]
    )
    readme_path = output_dir / "README.md"
    readme_path.write_text("\n".join(readme), encoding="utf-8", newline="\n")

    sums = []
    for summary in summaries:
        sums.append(summary["sha256"] + "  " + summary["name"])
    sums.append(_sha256(manifest_path) + "  MANIFEST.csv")
    sums.append(_sha256(readme_path) + "  README.md")
    (output_dir / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8", newline="\n")


def main():
    script_dir = pathlib.Path(__file__).resolve().parent
    repo_root = pathlib.Path(
        subprocess.check_output(
            ["git", "-C", str(script_dir), "rev-parse", "--show-toplevel"],
            text=True,
        ).strip()
    )
    entries = _tracked_files(repo_root)
    summaries = create_archives(entries, OUTPUT_DIR)
    write_package_metadata(OUTPUT_DIR, entries, summaries, MAX_PART_BYTES)
    print(
        "Created "
        + str(len(summaries))
        + " ZIP parts from "
        + str(len(entries))
        + " tracked files in "
        + str(OUTPUT_DIR)
    )
    for summary in summaries:
        print(
            summary["name"]
            + ": "
            + str(summary["files"])
            + " files, "
            + str(summary["archive_bytes"])
            + " ZIP bytes"
        )


if __name__ == "__main__":
    main()
