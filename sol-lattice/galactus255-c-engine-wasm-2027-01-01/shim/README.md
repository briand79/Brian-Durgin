# shim — freestanding libc subset for the wasm32 build

The WebAssembly build of the C engine is freestanding (`-nostdlib`):
there is no C library in the page. The unmodified Plane Base Omega C
sources include `<string.h>` and use `memset`, `strcmp` and `strlen`;
this folder declares and implements exactly that subset so the C package
itself never has to change.

- `string.h` — declarations for `memset`, `memcpy`, `memmove`, `strlen`,
  `strcmp`.
- `string.c` — plain portable implementations, used only by the wasm
  build (the native build uses the system C library).

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [README.md](README.md)
- [string.c](string.c)
- [string.h](string.h)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
