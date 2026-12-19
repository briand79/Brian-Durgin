# Addendum — Locked Rulings — 2026-12-19

Authorship: Brian Joseph Durgin. Paper/simulation only. No quote, order, purchase, flash, deploy, post, keygen, or SCADA.

## Locked
- WireGuard record 10.99.0.0/16, hub 10.99.0.1, peers 10.99.1.<act>/32, AllowedIPs 10.99.0.0/16, UDP 51820. 10.255.0.0/16 retired conflict, rejected by current generator and drift check.
- MB1364 gate required before quotes: no quote, order, or fabrication step may start until MB1364 bridges are verified. Flash target likewise refuses without MB1364_VERIFIED=1. Gate state today: not verified on hardware, so quotes remain closed.
- Ethernet boundary OPTION_A_HOST_ONLY: Ethernet terminates on the host only; no direct Ethernet path into the lattice/envelope plane. Lattice traffic stays signed envelope UDP 50255 inside WireGuard/VLAN boundaries.
- Quorum 7-of-11 Nitrokey, attested slots, duplicate slots rejected, fail-closed on tamper/all-stop/no-quorum.
- Keys and endpoints USER_SUPPLY, hardware-born only. ML-DSA-87 FIPS 204, ML-KEM FIPS 203. SOC 2 not compliant, not audited, not certified.
- Sol 0 never routable, Act 256 loopback only, band gateway .254, Acts 254/255 via /32 overlay, no renumbering.

## Pending Brian ruling
- Nitrokey quorum scope count: how many physical Nitrokey devices/slots are in scope for the bench set is pending Brian's count. Paper model holds 11 seats, 7 required; bench count is not invented here.

## Firewall paper
- nftables ruleset filed as omega_nftables.nft: default drop, WireGuard UDP 51820, envelope UDP 50255 only inside tunnel/VLAN sources, no default route egress, management restricted. Paper only, not loaded on any live host.
