# Galactus-255 live GUI bridge CORS hardening — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

The local GUI bridge in `galactus255-live-gui-bridge-2026-12-30` answered
every request with `Access-Control-Allow-Origin: *`, so any web page open in
the operator's browser could call the bridge's register write and envelope
send endpoints on localhost. This package carries the corrected bridge with
an exact origin allowlist. These are different files from the PR 105 PWA
bridge, which is untouched.

## The fix

`sol_lattice_live_gui_bridge.py` here is a drop-in replacement for the file
of the same name in `galactus255-live-gui-bridge-2026-12-30`; the diff
against the original is only the CORS change:

- Allowed origins, matched exactly against the `Origin` header:
  `https://briand79.github.io` (the published console page) and the bridge's
  own loopback origins, `http://127.0.0.1:<port>` and
  `http://localhost:<port>` for the port the server is actually bound to.
- On an exact match the bridge echoes that origin in
  `Access-Control-Allow-Origin` with `Vary: Origin`, and sends the methods,
  headers and private-network allowances as before.
- A missing or unlisted origin gets no `Access-Control-Allow-Origin` header
  at all, so a cross-origin page cannot read responses or pass a preflight.

The three support modules the bridge imports (`sol_lattice_host_driver.py`,
`sol_lattice_udp_gateway.py`, `sol_lattice_wire_codec.py`) are included
unchanged so this package imports standalone.

## Tests

`test_cors_allowlist.py` serves the real `Handler` from the corrected bridge
(with a stub bridge object behind it, no chip process) and checks:

- the GitHub Pages origin is echoed, not `*`, on GET and on the OPTIONS
  preflight, with the private-network allowance intact — 1 passed;
- an unlisted origin (`https://evil.example.com`) gets no allow-origin
  header on GET or OPTIONS — 1 passed;
- a request with no `Origin` header gets no allow-origin header — 1 passed;
- both loopback origins on the server's own port are echoed, and a loopback
  origin on a different port is refused — 1 passed.

Result: **4 passed** (pytest, this environment). Evidence:
`cors_allowlist_results_2026-12-31.log`, `cors_allowlist_summary_2026-12-31.json`.

`test_live_gui_bridge.py` is the original package's full live-chip suite
with its CORS test updated to the echoed origin and three tests added for
the unlisted, missing and loopback cases; it is the drop-in replacement test
for the original package, where the full suite runs against the live vvp
chip. It was not re-run here because it boots the chip cosim; the CORS
behaviour it asserts is the same behaviour `test_cors_allowlist.py` verifies
against the same `Handler` code.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 10 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [cors_allowlist_results_2026-12-31.log](cors_allowlist_results_2026-12-31.log)
- [cors_allowlist_summary_2026-12-31.json](cors_allowlist_summary_2026-12-31.json)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol_lattice_host_driver.py](sol_lattice_host_driver.py)
- [sol_lattice_live_gui_bridge.py](sol_lattice_live_gui_bridge.py)
- [sol_lattice_udp_gateway.py](sol_lattice_udp_gateway.py)
- [sol_lattice_wire_codec.py](sol_lattice_wire_codec.py)
- [test_cors_allowlist.py](test_cors_allowlist.py)
- [test_live_gui_bridge.py](test_live_gui_bridge.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
