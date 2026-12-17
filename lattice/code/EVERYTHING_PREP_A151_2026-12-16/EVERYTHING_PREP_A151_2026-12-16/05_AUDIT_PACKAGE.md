# Audit Package — Evidence Index and Honest Limits

Outside audit has not happened. This package is what an auditor gets:
designs, laws, architecture and rulings are Brian's; code implementation
was written under his orders, open source under his name.

## Evidence verified 2026-12-16
- A149 combined zip MD5 60343ae49cc3ebff1c6e7bf096a36627 (99 files):
  RTL static 52/52, golden 7,445/7,445, act/band/laws 538/538,
  security/quorum 2,086/2,086, CDC 9/9, top 19/19; network/crypto
  Python 25, C 9, fuzz 20,000/0 crashes, AES-256-GCM KAT pass;
  storage/firmware Python 23, C 38; OS/AI/HIL 40/40, soak 1,000.
- A150 zip MD5 cacf3dcf61cdbff2c737a46cc4a26bfa (47 files);
  addendum MD5 c70176670394626c5fe261d9c9668bb3.
  Rerun 2026-12-16: Python HIL+provider 7/7 OK; RTL logs PASS
  538 / 2,086 / 9 / 19 / u9_bridge, 0 errors; nextpnr Fmax
  97.40 MHz PASS at 25.00 MHz; bitstream SHA-256
  40dccdad0af3d16610ceb01fa9046125a209955da059a69839e9d79d9e1dcfa7.
- Adapter fab files: gerbers MD5 d299bb69112a2a693f8892e7323da589;
  assembly MD5 7f477115bd82f78dd8d3cada83a73f63; DRC 0 unconnected.
- Earlier distinct counts stay build-specific, never merged:
  C 315+38, u9_bridge PASS 25 MHz, qubit/Q9 simulation 11,
  bottom layers 14, zero-barrier 27, U.S.-standards map 39.

## Honest limits an auditor must see
- Software/formulas/tests complete on paper/simulation; fabrication,
  flashing, hardware-born keys, real nodes, deployment, certification
  and outside audit are next, not done.
- Quantum work simulation only: no physical QKD/QRNG, no built
  Quantum Nine Prime chip, no physical qubits.
- ULX3S wrapper fail-safe ties; custom board needs own LOCATEs.
  tb_u9_bridge high-Z checks need a 4-state simulator (Verilator limit).
- ML-DSA-87 via liboqs provider library, not certification;
  enrolled signing refused until Brian hardware keys exist.
- No schematic/ERC for adapter; 294 silk warnings; U9 sourcing open;
  routed-board +3V3/0.09 mm ruling needs Brian's plain confirmation.
- EMV/XRP/zero-barrier work advisory/simulation/Testnet only:
  no Mainnet, real funds, issuer/lab certification, or utility control.
- Law 7 Congress authorisation not obtained. Keys/endpoints/certs
  USER_SUPPLY throughout.

## Auditor checklist
- [ ] Rebuild RTL from source; compare bitstream hash/timing
- [ ] Rerun all test suites; compare counts above
- [ ] Review Eight Laws gate, quorum complement/parity, zeroize,
      CDC synchronisers, replay/freshness, ledger hash chain
- [ ] Review key ceremony + enrolment/revocation procedures
- [ ] Review fab package DRC, BOM/CPL consistency, first-article plan
- [ ] Confirm no secret material in repo/Drive; USER_SUPPLY placeholders
