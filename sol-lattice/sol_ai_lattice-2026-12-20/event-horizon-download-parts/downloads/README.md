# Event Horizon download parts

These ZIPs split the Git-tracked Event Horizon files for smaller downloads.
Packages contain the exact staged Git blob contents, consistent across
operating systems. Stage source changes before rebuilding. The original
`event-horizon/` folder is unchanged.
Generated caches and other untracked files are not included.

Download every part and extract all ZIPs into
`sol-lattice/sol_ai_lattice-2026-12-20/`. Each archive preserves the
`event-horizon/...` paths, so the extracted files merge back into the
original directory tree.

To verify and extract the package safely, run from the repository root:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\load_parts.py
```

The loader validates checksums and file hashes, rejects unsafe paths,
and leaves identical existing files unchanged. It refuses to overwrite
a file with different contents. Use `--destination <folder>` to restore
into another directory.

Each part contains at most 1048576 bytes of uncompressed source content.

| Archive | Files | Source size | ZIP size | SHA-256 |
|---|---:|---:|---:|---|
| [event-horizon-part-01.zip](event-horizon-part-01.zip) | 1 | 624703 bytes | 234212 bytes | `a214df77c90c36cbd9fa7df62cc86eda004cd9fc365fe216b3e800fa67d6c712` |
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 41 | 709461 bytes | 200893 bytes | `9102d178a9d5e19b677f9ec7e2634254c7483c3ed40ceea96a514229f2eef342` |
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 84 | 1023545 bytes | 394690 bytes | `80fecac302c651382f0ba5323ad1babe666a7edcd0f226f9083c38df6562c009` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 177 | 912397 bytes | 349967 bytes | `c2a453830e1102bd2114a29eeb45e60611579134b8f1c6f8afa143eb7b76c0d4` |

Total: 303 tracked files, 3270106 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\build_parts.py
```
