# SOL Lattice Networking Audit — 2026-12-19

Brian asked what was missing on the networking side. Contents named below.

## Already had
Acts 0-256 and six bands; six subnets; six VLANs 8/16/96/168/216/246; gateway .254 and broadcast .255 reserved; UDP 50255 signed envelope; cross-VLAN signed only; Eight Laws gate; quorum 7-of-11; ML-DSA-87 and AES-256-GCM envelope; hash ledger; Sol 0 never routable; Act 256 loopback; WireGuard hub named in board record.

## Was missing, added now (paper/simulation, actual code)
- Routing table, longest-prefix match, no default route, no internet egress by default
- DHCP reservations for all 255 Acts, no dynamic pool, MAC USER_SUPPLY
- DNS zone sol.lattice, A and AAAA for all Acts plus gateways, 516 records
- Firewall band matrix: same VLAN law-gated, cross-VLAN signed, Command/Intervention/Protection also quorum
- NAT: none by design, identity survives end to end, egress deny
- QoS DSCP and 802.1p per band, Command EF strict priority
- IPv6 ULA fd53:4f4c::/48, one /64 per VLAN, SLAAC off, static Act addresses
- WireGuard peer generator, keys USER_SUPPLY hardware-born
- Redundancy: VRRP virtual .254, RSTP, LACP dual uplink, 802.1X port security
- Services: NTP, syslog, MTU 1500, multicast all-stop 239.255.0.255 separate from Act 255, SNMP disabled

## Tests
7/7 pass. Every Act 1-255 IPv4 in subnet, IPv6 unique, DNS and DHCP checked; Sol 0 and Zero 256 never routed; external address has no route; firewall matrix held.

## Still next, honest
Real nodes/hardware, hardware-born keys, MAC addresses USER_SUPPLY, live switch/router configuration, deployment, independent audit. No live network was changed.
