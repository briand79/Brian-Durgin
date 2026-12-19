# Operator Manual & Runbooks — Plane Omega Prime
**Designs/laws/rulings:** Brian Durgin. **Code:** Muse under Brian's orders.  
**Date:** 2026-12-19  
**Status — honest:** Paper/simulation. No live system is deployed; no real nodes or hardware-born keys exist. These runbooks are written so they can be rehearsed in simulation today and used unchanged if/when Brian orders deployment. Rehearsal results must be labelled "simulated."

Recovery objectives (Brian's rulings): **core RTO 4 h, node RTO 24 h.** RPO: last verified hash-chained ledger entry — no act is considered committed without its receipt; unreceipted acts are replayed or discarded per §6, never assumed. (If Brian sets a numeric RPO, it replaces this line via change control.)

Roles: **Operator** (enrolled identity, Nitrokey), **Approver** (one of 11 quorum members), **Brian** (design authority; only Brian changes rulings/designs). Operator AI / Galactus: proposes only, never executes; Galactus path is operator-chip gated.

---

## 1. Normal operation

**Start of shift (simulated or, later, live):**
1. Verify build: version banner + manifest hash match release record (05_RELEASE_CHECKLIST.md). Mismatch → do not operate; incident §5.
2. Verify ledger: hash chain verifies head-to-tail; last receipt number matches previous shift log. Break → incident §5, no new acts.
3. Verify identity: operator key present, enrolled, not revoked; test refuse-path with one deliberately invalid act (must reject + log).
4. Check band status: Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration 166–215, Protection 216–245, Science 246–255; Act 0 (Sol) not routable; Act 256 loopback only. Six bands on separate VLANs where configured.
5. Check clock sync within stated bound; TTL/replay protection depends on it.
6. Log: date/time (America/Chicago), operator, build hash, ledger head hash, anomalies: none/list.

**During operation:**
1. Every act carries the full envelope: enrolled identity, ML-DSA-87 signature, AES-256-GCM, replay counter, TTL, Eight Laws check, receipt. Missing any element = reject, no exceptions, no manual override.
2. Critical acts require quorum 7-of-11 (§4) before execution.
3. Operator AI proposals are reviewed by a human operator; approval is a signed act, not a click-through.
4. Watch: rejection-rate spike, quorum timeouts, clock drift, ledger growth stall → treat as incident precursors, log and escalate.

**End of shift:** ledger head hash, acts executed/rejected counts **with contents available on request**, open incidents, handover note signed.

**Pass:** all checks green or anomalies logged with incident IDs. **Fail:** operating on mismatched build, broken chain, or unenrolled identity — stop, §5.

## 2. All-stop

**When:** Eight Laws conflict suspected, key compromise suspected, ledger break, Brian's order, or any fail-open observed. When in doubt, all-stop first, investigate second.

1. Issue all-stop act (Command band, operator identity + signature). In simulation: simulator all-stop command; record time.
2. Verify: no further act executes (send one valid test act — must reject with all-stop reason code).
3. Verify state zeroization per design for session material; long-term identity keys on hardware are **not** destroyed by all-stop (that is revocation, §5.3).
4. Notify: Brian + quorum members; message states time, issuer, reason, ledger head hash.
5. Freeze logs: copy, hash, store read-only. No log editing, ever.
6. System stays stopped until §6 recovery completes. There is no "resume" shortcut.

**Pass:** execution halted, test act rejected, logs frozen, notifications sent. **Fail:** any act executes after all-stop → severity-1 incident, Brian informed immediately.

## 3. (Reserved — law-conflict handling is §5.2)

## 4. Quorum 7-of-11 procedure (critical acts)

1. Proposer submits critical act with full envelope + plain-language summary of effect + TTL (default window stated in proposal; expired = dead, resubmit fresh).
2. System notifies all 11 approvers; each approver independently checks: identity of proposer, act contents vs summary, Eight Laws compliance, TTL still valid.
3. Each approval is a signed act from an enrolled approver identity. Duplicate approvals from one identity count once. Unenrolled/revoked approver = rejected and logged.
4. At 7 distinct valid approvals within TTL: act executes **exactly once**; receipt + ledger entry record all 7 approver identities.
5. At TTL expiry with ≤6: act dies unexecuted; proposer may resubmit as a new act (new replay counter, new TTL).
6. Any approver may issue a signed objection; objection does not veto by itself unless Brian's ruling says so — it is logged and shown to remaining approvers before they sign.

**Pass:** execution only at ≥7 distinct, in-TTL, enrolled approvals; exactly-once; full audit trail. **Fail:** execution at ≤6, double execution, expired-quorum execution, duplicate counted twice → all-stop + incident.

**Rehearsal (simulation):** run 6-of-11 (must not execute), 7-of-11 (must execute once), 7 with one duplicate (=6, must not execute), 7 after TTL (must not execute). Record all four.

## 5. Incident runbooks

### 5.1 General incident steps
1. All-stop if integrity is in doubt (§2). 2. Freeze logs + ledger head hash. 3. Notify Brian with facts only: what, when, evidence paths — no speculation labelled as fact. 4. Classify severity: S1 law/key/all-stop/ledger; S2 quorum/band/VLAN separation; S3 single-node/monitoring. 5. Fix only within existing rulings; anything needing a design change waits for Brian's ruling. 6. Retest: failing case + negative set (01_MASTER_TEST_PLAN.md §6) before reopening. 7. Close with written record: cause, fix, retest evidence, honest status.

### 5.2 Eight Laws conflict / refusal dispute
1. Capture the refused act + law-check trace (which law, which precedence). Precedence: Law 0 (Earth/disaster incl. humans) > Law 1 (plant life/animals/environment) > Law 2 (signature/obedience) > Law 3 (self-preservation) > Laws 4–8 per record (4 information integrity/Plane, 5 adaptation, 6 transparency, 7 succession, 8 → 255 Science → 256 Loopback → 0 Sol).
2. Do not override. A refusal is the system working until Brian rules otherwise.
3. Present Brian the trace and the exact ruling question. His ruling is recorded verbatim, then change control applies.

### 5.3 Suspected key compromise
1. All-stop. 2. Revoke identity (quorum act if operator key itself is suspect — remaining approvers act). 3. Verify revoked identity rejected on every node/band. 4. Audit ledger for acts signed by that identity since last known-good time; list them for Brian — do not silently roll back committed acts. 5. New keys are hardware-born on Brian's hardware only; Muse never supplies keys. 6. Recovery per §6.

### 5.4 Ledger break / receipt mismatch
1. All-stop. 2. Identify first broken link; everything after it is untrusted. 3. Restore from last verified copy (§6); unreceipted acts are discarded or resubmitted fresh — never reconstructed from memory. 4. Brian informed before reopening, with break point and data-loss statement in plain words.

### 5.5 Node loss / network partition
1. Confirm remaining nodes fail closed for critical acts (quorum still 7-of-11; a partition must not lower the bar). 2. Monitoring band reports loss; Intervention acts affecting the lost node queue with TTL, expire honestly. 3. Node recovery target 24 h (§6). 4. Rejoining node must re-verify ledger chain and identity before accepting acts.

## 6. Recovery (RTO: core 4 h, node 24 h; RPO: last verified ledger entry)

**Core recovery — target service restored within 4 h of declaration:**
1. Declare incident + start clock; notify Brian. (T+0)
2. All-stop state confirmed; logs frozen. (T+15 min)
3. Restore core from last verified backup/manifest; verify hashes. (T+1 h)
4. Verify ledger chain to last receipt; state RPO point explicitly ("committed through receipt N, time T"). (T+1.5 h)
5. Identity check: enrolled operators/approvers verified; revoked stay revoked. (T+2 h)
6. Smoke suite: valid act per band, invalid act rejected, quorum 6-vs-7, all-stop re-test. (T+3 h)
7. Brian (or his named delegate) authorizes reopening. Without that word, system stays stopped even if technically ready. (≤ T+4 h)
8. Post-incident record within 24 h.

**Node recovery — target within 24 h:** rebuild from manifest → hash verify → identity enrolment check → ledger sync + chain verify → band/VLAN assignment check → smoke acts → return to service logged. A node that cannot verify the chain does not rejoin.

**Pass:** restored within RTO, RPO point stated and verified, smoke suite green, reopening authorized. **Fail:** RTO missed (record actual time honestly), chain unverifiable, or reopening without authorization — each is reported as-is, never rounded into a pass.

**Rehearsal:** tabletop + simulation recovery drill quarterly (paper schedule): inject ledger break and node loss in simulation, time each step against the 4 h / 24 h targets scaled to drill, record gaps as defects.
