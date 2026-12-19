# Gateway WireGuard 10.99 Ruling — 2026-12-19

Brian ruled: **10.99.0.0/16 is the record. 10.255.0.0/16 is retired.**
This reverses the earlier same-day 10.255 filing. Hub 10.99.0.1/16,
peers 10.99.1.<act>/32, AllowedIPs 10.99.0.0/16, UDP 51820.
Keys and endpoints USER_SUPPLY. Nothing quoted/ordered/flashed/deployed/posted/key-generated/SCADA.

## Conflicts resolved per record
- Gateway: band gateway is **.254** reserved (networking record).
  **192.168.8.1** is the Command anchor / Act 1 gateway address only,
  not every band gateway. Pasted lattice_gateway .1 corrected to .254.
- Science Act 255 = 10.246.0.255 reached by **/32 host overlay**;
  .255 broadcast stays reserved on the wire. Act 254 likewise /32 overlay,
  since .254 is the reserved gateway host. No Acts renumbered.
- Sol 0 never routable (0.0.0.0 placeholder, refused as destination in envelope);
  Act 256 loopback 127.0.0.1 only.

## Contents
gateway_wireguard_10_99.py — bands, lattice IP/route/gateway, WireGuard peer
and hub config generation with retired-subnet rejection, SE050 APDU builders
(create binary, set policy, delete, read). Clean code, actual commands.
test_gateway_wireguard_10_99.py — record, peer, retired rejection, all Acts,
gateway/overlay, Sol/zero, SE050.

Authorship: Brian Joseph Durgin. Ethernet boundary OPTION_A_HOST_ONLY.
ML-DSA-87 FIPS 204. Quorum 7-of-11 Nitrokey. Paper/simulation; fabrication,
hardware-born keys, real nodes, deployment, audit next.

FNV-1a in envelope/ledger C test is simulation only — not a signature, not a cryptographic hash. Real signing ML-DSA-87 FIPS 204, keys USER_SUPPLY.
