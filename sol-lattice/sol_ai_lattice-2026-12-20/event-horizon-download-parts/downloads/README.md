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
| [event-horizon-part-01.zip](event-horizon-part-01.zip) | 23 | 717556 bytes | 270804 bytes | `a8dcaadb3b24fb2be77dec5ee77538b33d6f10c2b1573337473a30ce73f2ed43` |
| [event-horizon-part-02.zip](event-horizon-part-02.zip) | 43 | 730520 bytes | 207745 bytes | `8f2362c0a923427d143353882c318722ae026645b7ad1dbd1d3a518e6de0a6f7` |
| [event-horizon-part-03.zip](event-horizon-part-03.zip) | 82 | 1028374 bytes | 399411 bytes | `3f83e15eb4b8f56519118b66ada1ec041e4fa1a6d6c0481aac2f0adc79e7a7e7` |
| [event-horizon-part-04.zip](event-horizon-part-04.zip) | 156 | 796907 bytes | 291965 bytes | `d3a270fb9b3c929ff7e442d23b341593cbe4127b4dcbbb9cac5e5ad297857118` |
| [event-horizon-part-05.zip](event-horizon-part-05.zip) | 44 | 1019594 bytes | 263028 bytes | `86c5f4ef70e6440a786ad52ae1f2461bb8fc78500ef7633cb6491b086ef15a84` |
| [event-horizon-part-06.zip](event-horizon-part-06.zip) | 172 | 848370 bytes | 328206 bytes | `a063164d536079bdb124d9e8c175c7cc38eff01274ed9f0e7f4def12733074c7` |

Total: 520 tracked files, 5141321 uncompressed bytes.
`MANIFEST.csv` maps every source file to its part and records its
size and SHA-256. `SHA256SUMS` verifies the ZIPs and package metadata.

Regenerate from the repository root with:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon-download-parts\build_parts.py
```
