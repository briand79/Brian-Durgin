# src — console source

Design by Brian Joseph Durgin.

`comega_console.c` is the whole console: the boot sequence, the command
dispatcher, the built-in scripted self-test, and `main`. It is portable
C99 (standard library only) and re-implements none of the system's
logic — every operation calls the Plane Base Omega C implementation of
record through its published headers (`sol_bottom_layers.h`,
`sol_os_net_zero_barrier.h`, `sol_hw_trust.h`, `sol_plane_base_omega.h`),
which the package Makefile compiles and links by path from
`../../sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/`.
That package is a read-only input and is never written by this build.
