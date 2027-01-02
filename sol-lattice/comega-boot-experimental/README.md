# C Omega experimental boot prototype

This separate legacy BIOS/x86 prototype boots into a small command prompt.
It is **not** the existing hosted C Omega simulator, a port of its lattice
core, a production operating system, or suitable for hardware deployment.
It provides no networking, persistent storage, security or device control.
The existing simulator and its bundled phone and laptop pages are unchanged.

## Build

Use Python 3 and GNU binutils for x86 (`as`, `ld`, and `objcopy`). The
linker must support either `elf_i386` or `i386pe`.

```sh
python build.py
```

For an MSYS2 UCRT64 toolchain on Windows, pass the full paths to
`as.exe`, `ld.exe`, and `objcopy.exe` with `--as`, `--ld`, and
`--objcopy`, and add `--emulation i386pe`.

The generated `build/comega.img` is a 1.44 MB floppy image, for legacy BIOS
boot only; UEFI-only firmware cannot boot it. The build directory is
disposable and is not part of the source distribution. Do not write this
experimental image to a physical disk.

## Simulate

Install the simulator dependency in an isolated Python environment, then run:

```sh
python -m pip install -r requirements.txt
python simulator.py
python -m unittest test_boot.py
```

The simulator executes the image's x86 instructions and supplies only the two
BIOS keyboard and text-output services used by this prototype. It starts as
though firmware had already loaded the first sector; it does not emulate
firmware, storage, hardware, or the lattice core. Type `help`, `about`,
`clear`, or `halt` at the prompt. EOF stops the simulator with an error.

As an independent automated firmware boot check, install QEMU with its
legacy BIOS firmware and run:

```sh
python qemu_smoke.py
```

The check boots the image through QEMU's BIOS and exercises the keyboard,
display, command prompt and halt path. The
[boot workflow](../../.github/workflows/comega-boot-check.yml) runs it on
changes to this package. For an interactive QEMU session, run:

```sh
qemu-system-i386 -drive file=build/comega.img,format=raw,if=floppy -boot a
```

Neither simulation nor a QEMU boot establishes physical-hardware readiness.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 8 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [.gitignore](.gitignore)
- [boot.S](boot.S)
- [build.py](build.py)
- [qemu_smoke.py](qemu_smoke.py)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [simulator.py](simulator.py)
- [test_boot.py](test_boot.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
