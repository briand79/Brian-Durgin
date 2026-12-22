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
| [event-horizon-part-01.zip](event-horizon-part-01.zip) | 23 | 717556 bytes | 270804 bytes | `a8dcaadb3b24fb2be77dec5ee77538b33d6f10c2b1573337473a30ce73f2ed43` |
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 41 | 709033 bytes | 200755 bytes | `d6fe0eeb3f29a26e55b149b32b3fed7434583e0c53dca4017a8928388ec28672` |
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 81 | 1044244 bytes | 395188 bytes | `1c4ed71f289c50e6549cbaa8b0db3e491c2e684eaf52b902a5611fcf804347bc` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 147 | 715390 bytes | 274738 bytes | `984d802312620ce2416aea36c58f94fa88deab8d2823def5b58275cce20a44aa` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 44 | 1019594 bytes | 263028 bytes | `86c5f4ef70e6440a786ad52ae1f2461bb8fc78500ef7633cb6491b086ef15a84` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 171 | 835099 bytes | 322572 bytes | `4b0bf229d0c8ffcf56f1cd9a49708ae8a204bdb72676d5a12c745b8ae21a2c2c` |

Total: 507 tracked files, 5040916 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\build_parts.py
```
