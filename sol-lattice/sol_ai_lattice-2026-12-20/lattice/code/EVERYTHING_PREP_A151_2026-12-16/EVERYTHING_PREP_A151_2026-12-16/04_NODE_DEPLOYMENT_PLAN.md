# Node Deployment Plan — Paper Only, Nothing Deployed

No real node, endpoint, certificate or connection exists. Endpoints,
certificates and authenticators: USER_SUPPLY. The system does not join,
redo, change or piggyback today's networks; same IP digits alone do
not connect anything.

## Addressing of record
- Act 0 Sol: never routable, never a sector target.
- Acts 1-255 addressable, exactly one band each, no gap/overlap:
  Command 1-15, Monitoring 16-95, Intervention 96-165,
  Restoration 166-215 (Plane 168-215, fleet as nodes only),
  Protection 216-245, Science 246-255.
- Act 256 ZERO = loopback 127.0.0.1 only, Command-base alias.
- ALL_STOP is a separate signal, never an address.
- Transport UDP 50255, signed envelopes, AES-256-GCM, ML-DSA-87,
  replay protection, gateway hop receipts, TTL/route withdrawal,
  hash-chained ledger, 7-of-11 critical quorum, Eight Laws gate.
- Zero barrier: observation/records only. No utility control, no SCADA,
  control payloads refused. ZIP/telephone reduced to prefix, remainder
  discarded, never stored.
- Open ruling: .254 gateway convention vs Science Act 254 address.

## Staged rollout (each stage needs Brian's order)
1. Bench: one gateway (Act 1) + one Monitoring node, loopback/LAN
   isolated, enrolled public keys only, HIL suite on real hardware.
2. Pilot: Command 1-15 + Monitoring sample; ledger replication,
   crash/power-loss recovery, time sync, revocation drill.
3. Bands in order: Intervention, Restoration/Plane records,
   Protection, Science verification. Gate stays fail-closed;
   operator AI proposals only, physical-chip final permission.
4. Soak + fault injection (tamper, zeroize, all-stop, replay,
   stale timestamp) before any wider enrolment.
5. Rollback at every stage: withdraw routes (TTL), revoke enrolments,
   restore A/B slot, ledger from hash-chained backup.

## Per-node enrolment checklist
- [ ] Board serial + bitstream hash logged
- [ ] Public key fingerprint enrolled; secret on Brian hardware only
- [ ] Act/band assigned; Sol 0 / 256 refused as node targets
- [ ] mTLS/WireGuard config generated from enrolled material only
- [ ] Storage NVMe primary / eMMC selectable, LUKS2, read-only system,
      A/B slots, WAL journal verified by power-loss drill
- [ ] All-stop + zeroize tested; Eight Laws gate deny-default verified
