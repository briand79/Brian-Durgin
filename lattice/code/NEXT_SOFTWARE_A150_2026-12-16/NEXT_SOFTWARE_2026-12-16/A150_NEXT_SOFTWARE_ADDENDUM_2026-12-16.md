# Addendum A150 — Next Software: ECP5 Bitstream, ML-DSA-87 Provider, HIL Simulation — 2026-12-16

Brian Durgin ordered the next software built. Designs, laws, architecture and rulings are Brian's; code implementation was written under his orders. Software and testing only. No fabrication, flashing, purchase, deployment, posting, or real enrolled key. Keys, endpoints, certificates and authenticators remain USER_SUPPLY.

## 1. ECP5 synthesis, place-and-route, timing, bitstream
Built from the A149 RTL, ULX3S wrapper top sol_lattice_255_ulx3s_top, preserved 38-signal LPF plus clk_25mhz, Lattice ECP5-85k CABGA381 speed 6, 25.000 MHz constraint, seed 1.
Toolchain: Yosys 0.71+243 synth_ecp5, nextpnr-ecp5 0.11.1, ecppack compress, all open source, local files only, nothing flashed.
Synthesis: exit 0, 0 problems, 179 LUT4, 207 TRELLIS_FF, 41 CCU2C, 33 PFUMX, 16 TBUF.
Place-and-route: exit 0, TRELLIS_IO 39/205 (19 percent).
Timing: Fmax 97.40 MHz post-route, PASS at 25.00 MHz. Pre-route estimate 86.56 MHz, also PASS.
Bitstream: sol_lattice_255_ulx3s_top.bit, 280K, SHA-256 40dccdad0af3d16610ceb01fa9046125a209955da059a69839e9d79d9e1dcfa7. Config SHA-256 6ea5d0c3f2a37f8cd6720a3ec7df14dae17dabb4fcbbc5185a908d694163ae41.
Honest limit: ULX3S wrapper ties the full top extra ADC/DAC/act/law/quorum ports to fail-safe defaults, gate denies routing, bridge off, fail closed by design. Custom board needs its own LOCATE entries for sol_lattice_255_top. Bitstream is a local file only; no board was flashed and no hardware was built.

## 2. ML-DSA-87 provider integration
Provider module ml_dsa/ml_dsa87_provider.py binds liboqs ML-DSA-87 (FIPS 204 family) through ctypes. Sizes verified against the library: public key 2,592 bytes, secret key 4,896 bytes, signature 4,627 bytes. Seed rule unchanged: 32 bytes = 256 bits.
Verify path is live for enrolled public keys. Enrolled signing is refused in code: secret keys must be born and held on Brian hardware, source USER_SUPPLY.
Self-test uses one ephemeral in-memory test keypair only to prove sign and verify, checks tamper rejection, then zeroizes the secret buffer. That test key is not enrolled, not saved, and is not a real identity key.
Honest limit: liboqs is a provider library, not certification. No hardware-born key exists yet.

## 3. HIL tests, simulation
RTL testbenches rerun with Icarus Verilog: tb_act_band_laws PASS 538 checks 0 errors; tb_security_quorum PASS 2,086 checks 0 errors; tb_cdc PASS 9 checks 0 errors; tb_top PASS 19 checks 0 errors; tb_u9_bridge PASS.
Python HIL simulation hil/hil_sim.py plus provider tests: 7 tests, all passed. Covers Acts/bands with Sol 0 refused and Act 256 loopback only, route gate signature plus exact 7-of-11 quorum, power loss keeping committed records and losing volatile, tamper latch and operator-permission clear, zeroize gate, and a 1,000-iteration soak with hash-chained commits.
Honest limit: simulation only. No board attached, device source USER_SUPPLY. Real hardware-in-the-loop needs the fabricated board and Brian hardware keys.

## Status
Software, formulas and tests held and complete on paper/simulation for these layers, now including a real ECP5 bitstream file and a working ML-DSA-87 provider verify path. Fabrication, flashing, hardware-born keys, real nodes, deployment, certification and outside audit are next stages, not done.
