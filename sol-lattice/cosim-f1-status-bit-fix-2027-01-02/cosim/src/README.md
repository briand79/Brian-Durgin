# src — full-stack co-simulation source (F1-fix re-run copy)

Source code of the Galactus-255 full-stack co-simulation harness,
copied unchanged from galactus255-comega-chip-cosim-2027-01-01 for the
F1-fix re-run (see the package README two levels up).

- `cosim_main.cpp` — the scenario driver: it runs the Plane Base Omega C
  core through its library interface (the interface the C Omega console
  uses) and executes `scenario.txt`, logging every action and check.
- `chip_bridge.h` / `chip_bridge.cpp` — the bridge to the Verilated chip
  model: register bus protocol, CRAM provisioning, operator-token
  sessions, packet streaming, the ML-DSA-87 host window and the Q9
  advisory wrapper, ported from the filed testbench harness tasks.
- `token_model.h` — port of the filed SPI operator-token model
  (test vectors only).
- `aead.h` — RFC 8439 ChaCha20-Poly1305 host-side seal/open, proven
  against the filed bench vectors before it seals anything.

