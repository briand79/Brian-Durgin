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
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 81 | 1044244 bytes | 395188 bytes | `1c4ed71f289c50e6549cbaa8b0db3e491c2e684eaf52b902a5611fcf804347bc` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 147 | 715390 bytes | 274738 bytes | `984d802312620ce2416aea36c58f94fa88deab8d2823def5b58275cce20a44aa` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 44 | 1019594 bytes | 263028 bytes | `86c5f4ef70e6440a786ad52ae1f2461bb8fc78500ef7633cb6491b086ef15a84` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 169 | 827838 bytes | 320016 bytes | `5358850938a4ca7d3f101b71d61dcab42c088e7d7b7dcd5c1bb7d0ae47f50b52` |

Total: 483 tracked files, 4941230 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\build_parts.py
```
