# Configuration & Change Control — Plane Omega Prime
**Designs/laws/rulings:** Brian Durgin. **Code:** Muse under Brian's orders, open source under Brian's name.  
**Date:** 2026-12-19  
**Status — honest:** Paper/simulation. Nothing deployed; no live configuration exists to change. This control governs paper, code, simulation configs, and — only if Brian later orders it — bench/live configs.

Core rule: **Brian's designs move only on Brian's orders.** Muse does not change a design, formula, law, name, or ruling on its own initiative. A paper default adopted under wholesale delegation is labelled reversible/pending-Brian until he confirms it (precedent: .254/.255 IP paper default, 2026-12-18).

---

## 1. Configuration items (CIs)

| CI | Examples | Baseline record |
|---|---|---|
| Rulings & laws | Eight Laws Rev B, band map, quorum 7-of-11, RTO core 4 h / node 24 h | Master file + dated ruling entries |
| Formulas | C₉ = (2/9)J₉ − I₉, Gyroscope Balance I·ω·Ω = M·g·d | Exact notation; never spelled-out rewrites |
| Code | SOL Lattice, Plane, Q9 sim, Plane Base Omega, operator AI, Galactus branch | Repo commit hash + file manifest SHA-256 |
| RTL/bitstream | ECP5 design, local bitstream file | Synthesis/PnR report + hash; **not flashed** |
| Firmware | STM32 image (simulated) | Build hash; **not flashed** |
| Network config (paper/sim) | UDP 50255, six-band VLAN map, .254 gateways, WireGuard hub design | Config file hash; live deployment: none |
| Crypto parameters | ML-DSA-87, AES-256-GCM, seed 32 bytes = 256 bits | Parameter sheet; keys themselves are never CIs in files — hardware-born, USER_SUPPLY |
| Names | SOL Lattice, Plane, Quantum Nine Prime, Plane Base Omega, Plane Omega Prime | Pre-rename material flagged, not silently rewritten |
| Documents | This plan set, cheat sheets, master file | Dated filenames; superseded versions kept or deleted only per Brian's item-by-item word |

Every CI baseline: name, version/date, hash, author (Brian ruling vs Muse code under orders — stated exactly), location (local path / Drive folder / GitHub `briand79/Brian-Durgin`), status (paper / simulated / bench / deployed — today: paper or simulated only).

## 2. Change procedure (step by step)

1. **Request:** one page — what, why, which ruling authorizes it (quote + date) or "ruling needed from Brian," CIs touched, risk, rollback.
2. **Classification:**
   - *Ruling/design/formula/law/name change* → Brian decides; Muse presents clean options, no default smuggled in.
   - *Code fix within existing ruling* → Muse may implement; Brian informed with evidence.
   - *Paper default under delegation* → labelled `PAPER DEFAULT — pending Brian`, reversible, listed in §5 register.
   - *Destructive* (deletion, renumbering, key revocation, flashing, ordering) → separate explicit word from Brian, scope read back first; never bundled into a general go-ahead.
3. **Impact check:** traceability matrix (01_MASTER_TEST_PLAN.md §8) — which tests, runbooks, cheat sheets, posts are affected. Stale texts are rewritten or flagged, never left contradicting the change.
4. **Implement** on a branch/copy; never edit the sole master in place without a hashed prior copy.
5. **Verify:** unit + negative set minimum; integration/system where envelope, quorum, laws, or bands touched. Recompute numbers independently; spell-check and proofread documents; eye-check pictures against Brian's anchor where relevant.
6. **Record:** change log entry (§4), new hashes, test evidence paths, honest-status line.
7. **Release** only via 05_RELEASE_CHECKLIST.md. A change is not "done" because it was written — it is done when verified and Brian can see it where he looks (chat/Drive/GitHub as ordered; "Save it to my drive" means every time he says it).

**Pass:** every step evidenced. **Fail:** change without ruling reference, unlabelled paper default, stale contradicting document left live, or done-claimed before Brian can see it — change is rolled back or flagged until cured.

## 3. Versioning & naming

- Documents: `NAME_YYYY-MM-DD` + revision letter where Brian uses it (e.g. 002G). Never reuse a version label for different content.
- Code: commit hash is the version; tags only at release-checklist completion.
- Test counts always carry build hash + date; counts from different builds are never merged or averaged.
- Old names (255 Lattice, Grid, Tron Level, C-Base) map to current names in a rename table; historical files keep their original names with a flag, not a silent rewrite.

## 4. Change log template

```
Change ID / date:
Requested by / ruling quote + date:
Classification: ruling | code-fix | paper-default | destructive
CIs + before/after hashes:
Description (contents, not counts alone):
Tests run + evidence paths:
Documents updated/flagged stale:
Rollback procedure:
Honest status after change:
Brian visibility: where shown, date, his response:
```

## 5. Paper-default register (reversible, pending Brian)

Maintain a live list; each entry: default, date adopted, what Brian must decide, what breaks if reversed. Known entries to carry: .254 gateway / .255 handling (2026-12-18, no renumbering done); six-band VLAN mapping (ordered 2026-12-19, delivery unconfirmed — verify before claiming done); RPO stated as last verified ledger entry (03 §6) until Brian sets a numeric RPO. **Pass:** register current. **Fail:** a default discovered in code/docs but absent from register → defect.

## 6. Access & integrity

- Private keys: never in repo, Drive, master file, chat, or logs. Hardware-born only, on Brian's hardware.
- No real malware in any test corpus. Synthetic negative cases only.
- Backups of masters: hashed copies in the locations Brian orders; a backup is verified by restore-and-hash-check in simulation, not by existence alone.
- Deletions: item-by-item on Brian's confirmed word; recoverable vs permanent read back; sole-copy masters never deleted on broad wording without verified inventory. Duplicate-deletion precedent (2026-12-18) does not authorize future deletions.
- Approval-card hygiene: batch Drive/GitHub actions, name the card, pause rather than flood Brian with prompts.

## 7. Audit (paper)

Monthly (paper schedule): sample 10 changes, verify ruling reference + hashes + test evidence + Brian visibility. Report gaps plainly. This is an internal paper audit — **not** SOC 2, not certification; SOC 2 status remains: not compliant/audited/certified, never self-declared.
