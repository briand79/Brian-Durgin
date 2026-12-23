# Event Horizon download parts

## Start here

Choose a file to browse on GitHub, or download its listed ZIP part.
A single part is only a subset; the calculator also needs other files.
To restore and verify the complete package, use **all** parts below.

- [Gate 07 cheat sheet](../../event-horizon/cheat-sheets/GATE_07_RESEARCH_CHEAT_SHEET.md) — [event-horizon-part-03.zip](event-horizon-part-03.zip)
- [Gate 07 calculator](../../event-horizon/audits/gate07-research-2026-12-20/gate07_calculator.py) — [event-horizon-part-02.zip](event-horizon-part-02.zip)
- [Gate 07 study code](../../event-horizon/audits/gate07-research-2026-12-20/eh_gate07_study.py) — [event-horizon-part-02.zip](event-horizon-part-02.zip)
- [Gate 07 research report](../../event-horizon/audits/gate07-research-2026-12-20/EVENT_HORIZON_GATE07_RESEARCH_PACKAGE_2026-12-20.md) — [event-horizon-part-02.zip](event-horizon-part-02.zip)
- [Spacetime and warp research](../../event-horizon/spacetime-warp-research.md) — [event-horizon-part-06.zip](event-horizon-part-06.zip)

## Complete download and restore

These ZIPs split the Git-tracked Event Horizon files for smaller downloads.
Packages contain the exact staged Git blob contents, consistent across
operating systems. Stage source changes before rebuilding. The original
`event-horizon/` folder is unchanged.
Generated caches and other untracked files are not included.

From a repository checkout, the parts, manifest, and scripts are already
in place. For a manual download, keep every ZIP, [MANIFEST.csv](MANIFEST.csv),
[SHA256SUMS](SHA256SUMS), this README, and the
[loader](../load_parts.py) and [builder](../build_parts.py) in the same
directory layout as the repository.

To verify and extract the package safely, run from the repository root:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\load_parts.py
```

The loader validates checksums and file hashes, rejects unsafe paths,
and leaves identical existing files unchanged. It refuses to overwrite
a file with different contents. Use `--destination <folder>` to restore
into another directory.

Each archive preserves `event-horizon/...` paths. If you extract ZIPs
manually instead, put all parts into the same destination; manual
extraction does not perform the loader's verification.

Each part contains at most 1048576 bytes of uncompressed source content.

| Archive | Files | Source size | ZIP size | SHA-256 |
|---|---:|---:|---:|---|
| [event-horizon-part-01.zip](event-horizon-part-01.zip) | 31 | 727871 bytes | 276669 bytes | `3c9a35b7279129de9892bf76533ed9decdc174ce6e66d1e427a11140e513c304` |
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 47 | 740093 bytes | 211718 bytes | `6c49d1b52b6c7ab4a0bf35d18cea8b614e5ba8606cc441976b2bb9b84deabf6a` |
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 87 | 1035095 bytes | 399472 bytes | `dddd9a9ee28ed8749611e38b165b57b1371e08946ee13f11157f8f75bbdb1f26` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 185 | 845364 bytes | 316991 bytes | `54b6ba1dc07622dfc0c09fa3dbf603fb96c70eaad8c389b6a44c8c5267032e1c` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 53 | 1031996 bytes | 269393 bytes | `1243d6b1b7b50a7ec034303c168b0c9252b867ba216fdb8f77f8257aaff470e2` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 208 | 895265 bytes | 352961 bytes | `59854fdcdb0f6ccdd6672610ebc340a5c9128ef2c059743d94b2b036563aa69b` |

Total: 611 tracked files, 5275684 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\build_parts.py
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
