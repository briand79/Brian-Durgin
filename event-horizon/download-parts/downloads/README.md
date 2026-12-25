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
| [event-horizon-part-01.zip](event-horizon-part-01.zip) | 31 | 727871 bytes | 277227 bytes | `9a30a8270c9b67ff45319b5f20ae61c38a419ee7d2b56264a42a22b54da18238` |
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 47 | 740093 bytes | 212564 bytes | `4a3a2bf081b425d5cf06c0071920c476fecc58cffe4566d60ec63984d64d790b` |
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 91 | 1038614 bytes | 403830 bytes | `c3d52b8d2bc891a04ec81a568788d805219a4d3871782bebfa9e62a7f392ae87` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 185 | 845364 bytes | 320321 bytes | `c0de42734e815c1a5ae772e2c7607fb696fd0016cd3000dd90a7aa5a4da0c2c7` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 53 | 1031996 bytes | 270347 bytes | `27ad105abf1f92c0adb048c9db6d87f7da41bda6331eff0a21e9fa92d5d213de` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 208 | 895265 bytes | 356705 bytes | `af5142ec6fea1c0926bcdd1f45a2f8febd2c5dc386c973ef941bd95c09322f44` |

Total: 615 tracked files, 5279203 uncompressed bytes.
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
