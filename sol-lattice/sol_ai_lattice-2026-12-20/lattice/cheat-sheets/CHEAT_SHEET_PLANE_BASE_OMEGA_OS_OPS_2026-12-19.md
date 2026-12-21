# CHEAT SHEET — Plane Base Omega OS / Eight Laws / Galactus / Updates / Storage / Power / Ops
Brian Durgin designs/laws/rulings. Code under his orders. Paper/simulation only — fabrication, hardware-born keys, real nodes, audit next.

## Eight Laws (checked in this order, Law 3 last)
0 Earth+humans | 1 plants/animals/environment | 2 signature/obedience | 4 information integrity (Plane) | 5 adaptation (chip) | 6 transparency | 7 succession (Congress USB) | 8 final command 8->255->256->0 | 3 self-preservation LAST, never overrides 0/1/2
Unauthenticated effects HOLD. Law 0/1 needs 2 agreeing sensors. Cognitive harm passes only authorized + preserves wellbeing + proportionate.

## Galactus
Proposes only. Execute refused until operator chip present + operator confirms. Held proposal can never be approved.

## OS core
Services start by priority, stop in reverse. Crash restarts, then fail-closed. CPU/memory quotas enforced. IPC needs capability + Eight Laws pass. Config needs version newer + quorum 7. Clock sync authenticated, step >5000 ms held.

## Updates
Manifest SHA-256 + enrolled signer + verified signature + quorum 7 + tests -> stage to other A/B slot -> health ok commits, health bad rolls back. Anti-rollback counter, law-downgrade held, revoked signer held. Rollout rings by node hash; canary fail >1% or health <0.99 halts promotion.

## Storage (NVMe/eMMC standard, ruling 2026-12-15)
boot A/B 512 + system A/B 8192 + ledger 4096 + recovery 2048 + data rest (MB). Journal CRC: torn tail discarded on recovery. Backup/restore SHA-256 verified. Scrub quarantines corrupt. SMART spare <10% or errors or >70 C = replace soon. Encryption key USER_SUPPLY.

## Power
Brownout <85% nominal: shed noncritical. Overvoltage >115%: disconnect. UPS minutes = Wh x 0.9 / W x 60. Cabinet rise >6 K or junction >88.3 C: derate. Junction >125 C: shutdown. Never shed command/laws_gate/ledger. Shutdown flushes ledger first.

## Ops
Health critical if laws_gate/ledger/quorum fail = fail-closed. SLO target 99.9%. Sev1: all-stop if unsafe, page quorum, rollback, verified restore, review. Enroll Act 1-255 only (Sol 0 never routable), hardware key + quorum 7. Decommission needs quorum + zeroize.

## Honest next
Fabrication, hardware-born keys, real nodes/sensors/drivers, deployment, Congress authorization, independent audit. Not SOC 2 certified.
Tests: 30/30 OK — `python3 code/run_all.py`
