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
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 81 | 1024272 bytes | 397262 bytes | `d8cf9dcc76e261633c9daadc26a18d3244ed5f422d88fb46000fa1a67f22a3b9` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 156 | 796907 bytes | 291965 bytes | `d3a270fb9b3c929ff7e442d23b341593cbe4127b4dcbbb9cac5e5ad297857118` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 44 | 1019594 bytes | 263028 bytes | `86c5f4ef70e6440a786ad52ae1f2461bb8fc78500ef7633cb6491b086ef15a84` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 172 | 839627 bytes | 324893 bytes | `68886b0feb43b204a04376b164676c238c20dd9b875f3057373a7e8bdc090bf7` |

Total: 517 tracked files, 5106989 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\build_parts.py
```
