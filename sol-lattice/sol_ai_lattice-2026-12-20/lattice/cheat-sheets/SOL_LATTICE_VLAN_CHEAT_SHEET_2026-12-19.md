# SOL Lattice — VLAN Mapping Cheat Sheet

Brian Durgin · 2026-12-19 · Paper / simulation only · No Acts renumbered

Yes — the lattice goes into VLANs. Each of the six bands gets its own VLAN,
matching its subnet. Same Acts, same IPs, same Eight Laws on top.

| Band | Acts | VLAN | Subnet | Gateway (.254) | Broadcast reserved (.255) |
|---|---|---|---|---|---|
| Command | 1–15 | 8 | 192.168.8.0/24 | 192.168.8.254 | 192.168.8.255 |
| Monitoring | 16–95 | 16 | 192.168.16.0/24 | 192.168.16.254 | 192.168.16.255 |
| Intervention | 96–165 | 96 | 192.168.96.0/24 | 192.168.96.254 | 192.168.96.255 |
| Restoration | 166–215 | 168 | 10.168.0.0/24 | 10.168.0.254 | 10.168.0.255 |
| Protection | 216–245 | 216 | 10.216.0.0/24 | 10.216.0.254 | 10.216.0.255 |
| Science | 246–255 | 246 | 10.246.0.0/24 | 10.246.0.254 | 10.246.0.255 |

## Rules

- Act 0 = Sol. Never routable, never on a VLAN.
- Act 256 = Zero / loopback. Never on a VLAN.
- Host address = the Act number itself, last octet (Act 166 = 10.168.0.166).
- Acts 254 / 255 (Science) reached by /32 overlay, because .254 is the
  gateway and .255 is broadcast in that subnet.
- Signed envelopes only, UDP 50255, ML-DSA-87 + AES-256-GCM, Eight Laws,
  quorum 7-of-11 for critical, hash-chained ledger, all-stop / zeroize.
- Same VLAN: direct. Cross-VLAN: only through the band gateway, only with a
  signed envelope. Wrong VLAN tag: dropped. Wrong port: dropped.

## Files

- `vlan_mapping.py` — mapping, address, frame validation, Linux + switch config generators
- `test_vlan_mapping.py` — 8 tests, every Act 1–255 checked inside its subnet/VLAN
- `linux_vlan_config.sh.txt` — generated Linux VLAN + forwarding config (paper)
- `switch_vlan_config.txt` — generated switch VLAN config (paper)

Honest status: software, formulas, design and simulation done and tested.
Real nodes, hardware-born keys, deployment and independent audit are next — not done.
