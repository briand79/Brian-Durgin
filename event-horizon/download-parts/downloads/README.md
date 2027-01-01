# Event Horizon download parts

## Start here

Choose a file to browse on GitHub, or download its listed ZIP part.
A single part is only a subset; the calculator also needs other files.
To restore and verify the complete package, use **all** parts below.

- [Gate 07 cheat sheet](../../research/cheat-sheets/GATE_07_RESEARCH_CHEAT_SHEET.md) — [event-horizon-part-02.zip](event-horizon-part-02.zip)
- [Gate 07 calculator](../../research/audits/gate07-research-2026-12-20/gate07_calculator.py) — [event-horizon-part-01.zip](event-horizon-part-01.zip)
- [Gate 07 study code](../../research/audits/gate07-research-2026-12-20/eh_gate07_study.py) — [event-horizon-part-01.zip](event-horizon-part-01.zip)
- [Gate 07 research report](../../research/audits/gate07-research-2026-12-20/EVENT_HORIZON_GATE07_RESEARCH_PACKAGE_2026-12-20.md) — [event-horizon-part-01.zip](event-horizon-part-01.zip)
- [Spacetime and warp research](../../research/spacetime-warp-research.md) — [event-horizon-part-02.zip](event-horizon-part-02.zip)

## Complete download and restore

These ZIPs split the Git-tracked Event Horizon files for smaller downloads.
Packages contain the exact staged Git blob contents, consistent across
operating systems. Stage source changes before rebuilding. The original
`event-horizon/research/` folder is unchanged.
Generated caches and other untracked files are not included.

From a repository checkout, the parts, manifest, and scripts are already
in place. For a manual download, keep every ZIP, [MANIFEST.csv](MANIFEST.csv),
[SHA256SUMS](SHA256SUMS), this README, and the
[loader](../load_parts.py) and [builder](../build_parts.py) in the same
directory layout as the repository.

To verify and extract the package safely, run from the repository root:

```powershell
python .\event-horizon\download-parts\load_parts.py
```

The loader validates checksums and file hashes, rejects unsafe paths,
and leaves identical existing files unchanged. It refuses to overwrite
a file with different contents. Use `--destination <folder>` to restore
into another directory.

Each archive preserves `event-horizon/research/...` paths. If you extract ZIPs
manually instead, put all parts into the same destination; manual
extraction does not perform the loader's verification.

Each part contains at most 4194304 bytes of uncompressed source content.

| Archive | Files | Source size | ZIP size | SHA-256 |
|---|---:|---:|---:|---|
| [event-horizon-part-01.zip](event-horizon-part-01.zip) | 86 | 4081536 bytes | 1321901 bytes | `f9653c98b3ac485beaec9031f30645f9b4ef224ab74b43a8e66c823eb4fc5fd0` |
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 573 | 3993869 bytes | 1433754 bytes | `f47ad75dbdaf1e93346e498af986fcf658a1c54ddbb07350568bdedd804d48be` |

Total: 659 tracked files, 8075405 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\event-horizon\download-parts\build_parts.py
```

## Overview

This folder contains the download archives and their verification metadata.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [.gitattributes](.gitattributes)
- [event-horizon-part-01.zip](event-horizon-part-01.zip)
- [event-horizon-part-02.zip](event-horizon-part-02.zip)
- [MANIFEST.csv](MANIFEST.csv)
- [README.md](README.md)
- [SHA256SUMS](SHA256SUMS)

## Notes

This manifest covers the tracked download files. See the instructions
above for verification and restoration limitations.
