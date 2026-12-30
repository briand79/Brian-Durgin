# Event Horizon download parts

## Start here

Choose a file to browse on GitHub, or download its listed ZIP part.
A single part is only a subset; the calculator also needs other files.
To restore and verify the complete package, use **all** parts below.

- [Gate 07 cheat sheet](../../research/cheat-sheets/GATE_07_RESEARCH_CHEAT_SHEET.md) — [event-horizon-part-03.zip](event-horizon-part-03.zip)
- [Gate 07 calculator](../../research/audits/gate07-research-2026-12-20/gate07_calculator.py) — [event-horizon-part-02.zip](event-horizon-part-02.zip)
- [Gate 07 study code](../../research/audits/gate07-research-2026-12-20/eh_gate07_study.py) — [event-horizon-part-02.zip](event-horizon-part-02.zip)
- [Gate 07 research report](../../research/audits/gate07-research-2026-12-20/EVENT_HORIZON_GATE07_RESEARCH_PACKAGE_2026-12-20.md) — [event-horizon-part-02.zip](event-horizon-part-02.zip)
- [Spacetime and warp research](../../research/spacetime-warp-research.md) — [event-horizon-part-06.zip](event-horizon-part-06.zip)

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

Each part contains at most 1048576 bytes of uncompressed source content.

| Archive | Files | Source size | ZIP size | SHA-256 |
|---|---:|---:|---:|---|
| [event-horizon-part-01.zip](event-horizon-part-01.zip) | 46 | 958047 bytes | 347018 bytes | `4b02775f053a10c4d059b7f1835ebefd13faecd9f26649657f437506192e0210` |
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 29 | 1031482 bytes | 310840 bytes | `47b1587a9033cd7c079f2200a480376b7c53ea85dba577b8741e63f4b461c039` |
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 64 | 1017990 bytes | 375375 bytes | `d6bae5353348b4981236fbc9bd9bd026f35eb544edef5749388864908032ee99` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 228 | 1024114 bytes | 405063 bytes | `9770dd7959ac8b954181f21c362c98cfef8007db24f7dc15d8dee7315f44e994` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 53 | 1031996 bytes | 270347 bytes | `27ad105abf1f92c0adb048c9db6d87f7da41bda6331eff0a21e9fa92d5d213de` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 238 | 1030951 bytes | 417260 bytes | `d5bc035b6c3418695d3ca446db7fd584dadd0851e188f24bd2060bb09321cc60` |

Total: 658 tracked files, 6094580 uncompressed bytes.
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
- [event-horizon-part-03.zip](event-horizon-part-03.zip)
- [event-horizon-part-04.zip](event-horizon-part-04.zip)
- [event-horizon-part-05.zip](event-horizon-part-05.zip)
- [event-horizon-part-06.zip](event-horizon-part-06.zip)
- [MANIFEST.csv](MANIFEST.csv)
- [README.md](README.md)
- [SHA256SUMS](SHA256SUMS)

## Notes

This manifest covers the tracked download files. See the instructions
above for verification and restoration limitations.
