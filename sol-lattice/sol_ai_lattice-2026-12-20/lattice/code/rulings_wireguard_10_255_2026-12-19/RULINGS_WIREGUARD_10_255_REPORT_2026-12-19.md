# Rulings filed — WireGuard 10.255 applied — 2026-12-19

> Historical ruling, later reversed: 10.255.0.0/16 is retired. See the
> [10.99 record](../../cheat-sheets/CHEAT_SHEET_GATEWAY_WIREGUARD_10_99_2026-12-19.md).
> Claims below that 10.255 is current describe the original snapshot only.

Brian Durgin — design, laws, architecture and rulings.
Implementation under his orders, open source under his name.

## Ruling of record

- WireGuard network: **10.255.0.0/16**, hub **10.255.0.1/16**,
  peers **10.255.1.<act>** for Acts 1–255, UDP **51820**.
- **10.99.0.0/16 superseded** (A95). Current generators reject it.
- Sol 0 never routable, Act 256 loopback only, no tunnel address.
- Keys hardware-born, USER_SUPPLY. No keygen by Muse.
- Networking management moved to **10.254.0.0/16**
  (10.254.<vlan>.0/24) so management does not overlap the tunnel.
- Six VLAN subnets unchanged: Command 192.168.8.0/24,
  Monitoring 192.168.16.0/24, Intervention 192.168.96.0/24,
  Restoration 10.168.0.0/24, Protection 10.216.0.0/24,
  Science 10.246.0.0/24. No overlap with 10.255.0.0/16.

## Filed rulings (Brian pasted code, 2026-12-19)

ADC 10 V, LK3 A = 3.3 V, DAC two's complement; storage NVMe
primary, eMMC fallback; quorum 7-of-11, bench HSM2 ≥2, NK3 ≥3;
SOC 2 RTO core 4 h, node 24 h, RPO critical orders 0,
telemetry 15 min, **not compliant**; PCB 150.1×112.1 mm, 4-layer,
In2 +3V3, min track 0.09 mm, ENIG (HASL fallback), 5 bare +
2 assembled; U9 LCMXO2-4000HC-4TG144C, 4320 LE, 114 IO,
2.375–3.465 V, HE/ZE forbidden; ULX3S bitstream SHA-256 filed;
ML-DSA-87 FIPS 204, ML-KEM FIPS 203, AES-GCM FIPS 197 +
SP 800-38D; refused: quote, purchase, order, flash, deploy,
post, keygen, SCADA.

## Applied in current files

- Gateway board audit: `gateway_wireguard.py` accepts only
  10.255.0.0/16, rejects 10.99 as superseded; hub/peer examples
  regenerated to 10.255; 07_WIREGUARD and audit updated; tests updated.
- Gateway board fixes README: ruling applied, no longer open.
- Networking complete: peer generator carries tunnel network,
  hub and peer address; management 10.254; audit and plan updated.
- Crypto complete audit: ruling line added, keys USER_SUPPLY.
- Historical masters/backups keep 10.99 as history; this ruling
  supersedes them. Current configs contain no live 10.99.

## Honest status

Paper/simulation only. The 21-check rulings test validates the
filed constants and overlaps; it does not prove board, bitstream,
or a live tunnel. Nothing quoted, ordered, flashed, deployed,
posted, key-generated, or connected to SCADA.
