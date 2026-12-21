# SOC 2 + Security Ops + Integration Holes Audit — 2026-12-19

Brian Durgin. Designs, laws, architecture and rulings: Brian's. Code by Muse
under his orders, open source under his name.

**Plane Omega Prime is NOT SOC 2 compliant, NOT SOC 2 certified, NOT audited.**
No CPA firm has examined it. SOC 2 is an independent CPA report (Type I =
design at a point in time; Type II = operating effectiveness over months).
Nothing here self-certifies. Simulated records are NOT audit evidence.

## Already had (contents, checked in the record)

- **SOC 2 paper:** 2026-12-17 mapping of CC1–CC9 + Availability/Confidentiality
  to the Eight Laws, bands, envelope, quorum, ledger; 11-document paper pack
  (security policy, access, risk register R1–R12, monitoring/logging spec,
  change, incident response, backup/restore, vendor, continuity,
  classification/retention) with blank templates; rank-7 evidence pack
  2026-12-18 (criteria mapping, attestations, templates).
- **Lattice/network (today):** Acts 0–256, six bands, six VLANs 8/16/96/168/
  216/246, subnets, routing/no-default-route, DHCP reservations, DNS
  sol.lattice (516 records), firewall band matrix, NAT none, QoS, IPv6 ULA,
  WireGuard peers (keys USER_SUPPLY), VRRP/RSTP/LACP/802.1X, NTP/syslog,
  multicast all-stop. 7/7 networking tests.
- **Crypto (today):** ML-DSA-87 verify + AES-256-GCM in C (tamper rejected),
  Keccak/SHAKE, ML-KEM-1024 interface (simulation KEM, labeled), HKDF-SHA384,
  KMAC256, Hash_DRBG (entropy USER_SUPPLY), certificates Act 1–255,
  revocation + key rotation at quorum 7, secure boot SHA3-512, zeroize,
  replay window. 
- **Chip (today):** nine nine-state units q₀–q₈, 9⁹ = 387,420,489, entangling
  SUM/controlled-phase, error correction, readout/control/calibration models,
  64-pin pinout, power/thermal/packaging/fab paper, RTL FSM PASS, 565 checks.
- **Envelope:** enrolled identity, ML-DSA-87, AES-256-GCM, replay, TTL,
  receipts, Eight Laws, Cage/Verifier, quorum 7-of-11, hash-chained ledger,
  all-stop/zeroize, UDP 50255, Sol 0 never routable, 256 loopback.

## Was missing — the integration seam (added now, paper/simulation, actual code)

Each piece existed; nothing proved they work **together**, and security-ops
had policies/templates but no executable controls. `security_ops_integration.py`:

1. **End-to-end pipeline:** Act → band/VLAN → cross-VLAN firewall (Command/
   Intervention/Protection need quorum 7) → envelope signature/TTL/replay/
   revocation/all-stop → Eight Laws (Law 3 last) → Q9 advisory fail-closed
   (can veto, can **never** authorize alone; agree cannot override a law) →
   receipt → hash-chained audit log. Sol 0 / Zero 256 never routable.
   Simulation MAC is a labeled stand-in, not ML-DSA-87.
2. **SIEM rules** over the audit log: 5 rejects/actor, all-stop/zeroize/
   revocation critical, cross-VLAN without quorum (CC4/CC7).
3. **Change management** (CC8): maker ≠ checker enforced, critical = quorum
   7 approvals, no rollback plan = cannot apply.
4. **Incident lifecycle** (CC7): detected→triaged→contained→eradicated→
   recovered→lessons→closed; illegal transitions rejected.
5. **Access review** (CC6): stale >90 days, Command band without quorum
   membership, shared identities — all flagged.
6. **Vulnerability/patch SLA** (CC7): critical 7d / high 30d / medium 90d /
   low 180d overdue detection.
7. **Backup/restore** (CC7/A1): hash-manifest restore verification, tamper
   detected, RPO check.
8. **Vendor register** (CC9): vendor holding keys / acting alone / unreviewed
   all flagged. **Risk scoring** (CC3) likelihood×impact.
9. **Classification/retention** (C1/Privacy): public/internal/confidential/
   key-material (never retained outside hardware).
10. **SOC 2 map in code:** all 13 criteria (CC1–CC9, A1, C1, PI1, P) with
    have-paper/sim vs missing-live per criterion — PI1 and Privacy were not
    in the 2026-12-17 mapping; now named.

**Tests: 14/14 PASS** (`test_security_ops_integration.py`), including ledger
tamper detection, replay/TTL/tamper/revocation/all-stop rejects, Q9
fail-closed, segregation of duties, incident flow, restore tamper.

## Still missing — honest, cannot be papered over

- **Live operating evidence** (the actual SOC 2 gap): monitoring logs,
  access reviews, change tickets, incident log, backup/restore tests,
  vendor reviews, training records — over a Type II observation window,
  on a **running** system. None exists; there is no deployed service.
- Real nodes/hardware, hardware-born keys (USER_SUPPLY), Nitrokey/SE050/HSM
  in hand, live switch/router/VLAN configuration, deployment.
- Independent CPA audit (Type I then Type II), penetration test by an
  outside firm, FIPS-validated crypto module, real ML-KEM/ML-DSA signing
  on hardware, physical Q9 chip fabrication.
- Published security policy/trust page, customer contracts, privacy notice
  and data-subject process (only if personal data is ever held), insurance,
  legal entity/compliance owner beyond Brian.
- Capacity/uptime records, exercised continuity/DR drill on live systems.

Paper/simulation side of this seam is now closed. Certification is not
claimed and cannot be self-granted.
