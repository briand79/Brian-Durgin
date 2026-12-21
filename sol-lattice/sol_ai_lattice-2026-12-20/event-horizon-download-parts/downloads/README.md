# Event Horizon download parts

These ZIPs split the Git-tracked Event Horizon files for smaller downloads.
Git's clean filters make the packaged file content consistent across
operating systems. The original `event-horizon/` folder is unchanged.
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
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 40 | 689612 bytes | 194379 bytes | `ea24528647217bc6202328e95a3774f9c22c7859743312f0fadf73cdd048ac78` |
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 81 | 1044181 bytes | 395184 bytes | `e81a9c55313d9cbf5825d8dd94a8e15f97b0d93af78b25bba3b5f7358ed987e2` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 147 | 715390 bytes | 274738 bytes | `984d802312620ce2416aea36c58f94fa88deab8d2823def5b58275cce20a44aa` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 44 | 1019594 bytes | 263028 bytes | `86c5f4ef70e6440a786ad52ae1f2461bb8fc78500ef7633cb6491b086ef15a84` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 169 | 827378 bytes | 319799 bytes | `1e7bf8791e6ced0379429ac4cee44cc18987753f7b58eba6c633c6b8f2fa1dce` |

Total: 482 tracked files, 4920858 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\build_parts.py
```
