import argparse
import csv
import hashlib
import pathlib
import re
import stat
import subprocess
import zipfile

import build_parts


DOWNLOADS_DIR = pathlib.Path(__file__).resolve().parent / "downloads"
DEFAULT_DESTINATION = pathlib.Path(__file__).resolve().parent.parent
SHA256_PATTERN = re.compile(r"^[0-9a-fA-F]{64}$")
ARCHIVE_ROOT_PARTS = pathlib.PurePosixPath(build_parts.ARCHIVE_ROOT).parts


def _sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_parts(path):
    if not path or "\\" in path or "\0" in path:
        raise ValueError("invalid archive path: " + repr(path))
    parts = path.split("/")
    if (
        len(parts) <= len(ARCHIVE_ROOT_PARTS)
        or tuple(parts[:len(ARCHIVE_ROOT_PARTS)]) != ARCHIVE_ROOT_PARTS
        or any(part in ("", ".", "..") or ":" in part for part in parts)
    ):
        raise ValueError("unsafe archive path: " + repr(path))
    return tuple(parts)


def _read_checksums(downloads_dir):
    checksum_path = downloads_dir / "SHA256SUMS"
    checksums = {}
    with checksum_path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            line = line.rstrip("\r\n")
            if not line:
                continue
            try:
                digest, name = line.split("  ", 1)
            except ValueError as exc:
                raise ValueError(
                    "invalid SHA256SUMS entry on line " + str(line_number)
                ) from exc
            if (
                not SHA256_PATTERN.fullmatch(digest)
                or not name
                or "\\" in name
                or "\0" in name
                or ":" in name
                or pathlib.PurePosixPath(name).name != name
                or name in (".", "..")
                or name in checksums
            ):
                raise ValueError(
                    "invalid or duplicate SHA256SUMS entry on line "
                    + str(line_number)
                )
            checksums[name] = digest.lower()

    archives = sorted(downloads_dir.glob("event-horizon-part-*.zip"))
    expected_names = {archive.name for archive in archives} | {
        "MANIFEST.csv",
        "README.md",
    }
    if not archives or set(checksums) != expected_names:
        raise ValueError("SHA256SUMS does not match the package files")
    for name, expected_digest in checksums.items():
        path = downloads_dir / name
        if not path.is_file() or _sha256(path) != expected_digest:
            raise ValueError("checksum mismatch: " + name)
    return archives


def _read_manifest(downloads_dir, archives):
    manifest_path = downloads_dir / "MANIFEST.csv"
    with manifest_path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["part", "source_path", "bytes", "sha256"]:
            raise ValueError("MANIFEST.csv has an unexpected header")
        rows_by_part = {archive.name: {} for archive in archives}
        for line_number, row in enumerate(reader, 2):
            part = row["part"]
            source_path = row["source_path"]
            _safe_parts(build_parts.ARCHIVE_ROOT + "/" + source_path)
            if part not in rows_by_part or source_path in rows_by_part[part]:
                raise ValueError("invalid or duplicate manifest entry on line " + str(line_number))
            try:
                size = int(row["bytes"])
            except (TypeError, ValueError) as exc:
                raise ValueError("invalid size on manifest line " + str(line_number)) from exc
            if size < 0 or not SHA256_PATTERN.fullmatch(row["sha256"]):
                raise ValueError("invalid metadata on manifest line " + str(line_number))
            rows_by_part[part][source_path] = {
                "bytes": size,
                "sha256": row["sha256"].lower(),
            }
    if not any(rows_by_part.values()):
        raise ValueError("MANIFEST.csv contains no files")
    if any(not rows for rows in rows_by_part.values()):
        raise ValueError("MANIFEST.csv references an empty archive")
    if sum(len(rows) for rows in rows_by_part.values()) != len(
        {source_path for rows in rows_by_part.values() for source_path in rows}
    ):
        raise ValueError("a source file appears in multiple manifest entries")
    return rows_by_part


def _read_package(downloads_dir):
    downloads_dir = pathlib.Path(downloads_dir)
    archives = _read_checksums(downloads_dir)
    rows_by_part = _read_manifest(downloads_dir, archives)
    files = {}

    for archive_path in archives:
        expected = rows_by_part[archive_path.name]
        seen = set()
        total_bytes = 0
        actual_total_bytes = 0
        try:
            archive = zipfile.ZipFile(archive_path)
        except zipfile.BadZipFile as exc:
            raise ValueError(archive_path.name + " is not a valid ZIP file") from exc
        with archive:
            for info in archive.infolist():
                parts = _safe_parts(info.filename.rstrip("/") if info.is_dir() else info.filename)
                if info.is_dir():
                    continue
                source_path = "/".join(parts[len(ARCHIVE_ROOT_PARTS):])
                if source_path not in expected or source_path in seen:
                    raise ValueError(
                        archive_path.name + " contains an unexpected or duplicate file"
                    )
                mode = info.external_attr >> 16
                file_type = stat.S_IFMT(mode)
                if file_type not in (0, stat.S_IFREG):
                    raise ValueError(
                        archive_path.name + " contains a non-regular file: " + info.filename
                    )
                metadata = expected[source_path]
                if info.file_size != metadata["bytes"]:
                    raise ValueError("size mismatch: " + source_path)
                total_bytes += info.file_size
                if total_bytes > build_parts.MAX_PART_BYTES:
                    raise ValueError(archive_path.name + " exceeds the source-content size limit")

                chunks = []
                actual_size = 0
                with archive.open(info) as member:
                    while True:
                        chunk = member.read(65536)
                        if not chunk:
                            break
                        actual_size += len(chunk)
                        actual_total_bytes += len(chunk)
                        if actual_total_bytes > build_parts.MAX_PART_BYTES:
                            raise ValueError(
                                archive_path.name + " expands beyond the source-content size limit"
                            )
                        chunks.append(chunk)
                content = b"".join(chunks)
                if (
                    actual_size != metadata["bytes"]
                    or hashlib.sha256(content).hexdigest() != metadata["sha256"]
                ):
                    raise ValueError("content hash mismatch: " + source_path)
                files["/".join(parts)] = {
                    "data": content,
                    "mode": mode & 0o777,
                }
                seen.add(source_path)

        if seen != set(expected):
            raise ValueError(archive_path.name + " does not match MANIFEST.csv")

    return files


def load_parts(downloads_dir, destination):
    files = _read_package(pathlib.Path(downloads_dir))
    destination = pathlib.Path(destination).resolve()
    if destination.exists() and not destination.is_dir():
        raise ValueError("destination is not a directory: " + str(destination))
    ancestor = destination
    while not ancestor.exists() and ancestor != ancestor.parent:
        ancestor = ancestor.parent
    if not ancestor.is_dir():
        raise ValueError("destination parent is not a directory: " + str(ancestor))

    try:
        repo_root = pathlib.Path(
            subprocess.check_output(
                [
                    "git",
                    "-C",
                    str(pathlib.Path(__file__).resolve().parent),
                    "rev-parse",
                    "--show-toplevel",
                ],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
        ).resolve()
    except (OSError, subprocess.CalledProcessError):
        repo_root = None

    pending = []
    existing_repo_files = {}
    unchanged = 0
    for source_path, entry in files.items():
        target = destination.joinpath(*source_path.split("/"))
        current = destination
        components = source_path.split("/")
        for index, component in enumerate(components):
            current = current / component
            if current.is_symlink():
                raise ValueError("refusing to write through a symbolic link: " + str(current))
            if index < len(components) - 1 and current.exists() and not current.is_dir():
                raise ValueError("destination parent is not a directory: " + str(current))
        if target.exists():
            if not target.is_file():
                raise ValueError("destination is not a regular file: " + str(target))
            repo_relative = None
            if repo_root is not None:
                try:
                    repo_relative = target.resolve().relative_to(repo_root).as_posix()
                except ValueError:
                    pass
            expected_repo_path = (
                build_parts.SOURCE_PREFIX
                / pathlib.PurePosixPath(source_path).relative_to(build_parts.ARCHIVE_ROOT)
            ).as_posix()
            if target.read_bytes() == entry["data"]:
                unchanged += 1
            elif repo_relative == expected_repo_path:
                existing_repo_files[repo_relative] = (source_path, entry)
            else:
                raise ValueError("refusing to overwrite different file: " + str(target))
        else:
            pending.append((target, entry))

    if existing_repo_files:
        normalized = build_parts._normalized_worktree_contents(
            repo_root, list(existing_repo_files)
        )
        for repo_path, (source_path, entry) in existing_repo_files.items():
            if normalized[repo_path] != entry["data"]:
                raise ValueError(
                    "refusing to overwrite different file: "
                    + str(destination.joinpath(*source_path.split("/")))
                )
            unchanged += 1

    for target, entry in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(entry["data"])
        if entry["mode"]:
            target.chmod(entry["mode"])

    return len(pending), unchanged


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Verify and extract all Event Horizon download parts."
    )
    parser.add_argument(
        "--downloads",
        type=pathlib.Path,
        default=DOWNLOADS_DIR,
        help="directory containing the ZIP parts and package metadata",
    )
    parser.add_argument(
        "--destination",
        type=pathlib.Path,
        default=DEFAULT_DESTINATION,
        help="directory in which to restore the event-horizon/ tree",
    )
    args = parser.parse_args(argv)
    try:
        written, unchanged = load_parts(args.downloads, args.destination)
    except (
        OSError,
        ValueError,
        csv.Error,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
    ) as exc:
        parser.error(str(exc))
    print(
        "Verified package; wrote "
        + str(written)
        + " files and left "
        + str(unchanged)
        + " identical files unchanged."
    )


if __name__ == "__main__":
    main()
