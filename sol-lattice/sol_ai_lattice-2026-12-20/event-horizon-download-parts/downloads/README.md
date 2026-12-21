# Event Horizon download parts

These ZIPs split the Git-tracked Event Horizon files for smaller downloads.
The original `event-horizon/` folder is unchanged. Generated caches and
other untracked files are not included.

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
| [event-horizon-part-01.zip](event-horizon-part-01.zip) | 1 | 634586 bytes | 236228 bytes | `0835ea42ffb38ac49048141e085ae78b52c5f95abf6ffa6809f825fd6ca39476` |
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 40 | 705688 bytes | 195209 bytes | `8a3a4c67a35ac74289d5290b52e2ae0d9a5e87cf173ef2581436bf5904822398` |
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 72 | 978989 bytes | 380960 bytes | `0fcc34addf1fff3af4cf821ec94c2f9932aeec3b3ae19b5486aacd27b4b5b255` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 156 | 810443 bytes | 293739 bytes | `7b2f46abd48e0344b6515aabc194b8c3c0722b09852c8161af9e300755dce5f4` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 42 | 1036430 bytes | 259692 bytes | `14a498457607ce07f0f460761e8f4d08b051dd4ed1741614e1e34ae602eebc37` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 171 | 860485 bytes | 327700 bytes | `017f168ee624225916b791e827a486bef8f1988a4e6d4fb2baa0a0206a37607b` |

Total: 482 tracked files, 5026621 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\build_parts.py
```
