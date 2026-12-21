# SBOM, licences, reproducibility (paper)

Open-source tools of record: Yosys, nextpnr-ecp5, ecppack (Project
Trellis), Icarus Verilog, Verilator, KiCad, Freerouting, Python
standard library, liboqs (ML-DSA-87 provider), OpenSSL EVP
(AES-256-GCM known-answer). Lattice code MIT; gateway board
CERN-OHL-S + CC BY (record). No vendor toolchain output claimed for
MachXO2. Reproduce: A149 zip MD5 60343ae49cc3ebff1c6e7bf096a36627,
A150 zip MD5 cacf3dcf61cdbff2c737a46cc4a26bfa, A151 zip and A152 zip
MD5s in addendum; run unittest suites (A152 10, A150 7, B 25, C 23,
D 40) - counts are build-specific, never merged into one claim.
Deterministic fuzz seed 152, 20,000 cases.
