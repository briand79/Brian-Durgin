# Hardware Bring-Up Plan — Gateway Board & Quantum Nine Prime
**Designs/rulings:** Brian Durgin. **Code:** Muse under Brian's orders.  
**Date:** 2026-12-19  
**Status — honest:** PLAN ONLY. **No flashing is authorized. No fabrication, no ordering parts, no purchases.** Brian, 2026-12-16: "I can't do any manufacturing" — reopening hardware work is his word, in so many words. A general go-ahead is not that word. Nothing here has been built, flashed, or powered. ECP5 synthesis/place-and-route PASS (25 MHz, 2026-12-16) produced a **local bitstream file only** — never loaded onto a board. STM32 work is simulated (56/56 simulated, nothing flashed).

Board of record (paper): ULX3S (ECP5 FPGA), NUCLEO-H753ZI (STM32H753), SE050 secure element, Nitrokey operator/anchor keys, WireGuard hub. Known limit on record: nothing checked generates ML-DSA-87 on-device; SE050 holds classical hardware-born identity, ML-DSA-87 in software until Brian's Q9 chip is built. Q9: nine separate nine-state units, 9⁹ = 387,420,489 combinations — paper/simulation design ordered 2026-12-19; physical qubit/unit still needs designing and fabrication. Quantum simulation only; no physical QKD/QRNG; quantum nine level not reached.

---

## 0. Gate before Stage 1 (all required, in writing)

1. Brian's explicit order reopening hardware work, naming scope (which board, flashing yes/no, ordering yes/no). Read scope back before acting.
2. Parts list with exact part numbers, source, and cost — presented to Brian; **no order placed without his separate word** (quoting/ordering paused until he reopens it).
3. Safety sheet: ESD handling, power supplies and current limits, no mains work, battery rules.
4. Rollback defined per stage (how to return board to prior state; a bricked board is a recorded loss, not hidden).
5. Test equipment list: bench PSU with current limit, multimeter, oscilloscope/logic analyser access, known-good cables, ESD mat/strap.

**Pass:** all five on paper, Brian's order recorded verbatim. **Fail:** any missing — plan stays paper.

## Stage 1 — Paper verification (no hardware touched)

1. Freeze schematics/netlist/BOM revision; hash every file.
2. ERC/DRC clean; every pin assignment cross-checked against ULX3S + NUCLEO-H753ZI datasheets by a second reader.
3. Power budget: each rail, worst-case current, regulator headroom ≥ 25%; thermal estimate per device.
4. Re-run ECP5 synthesis + place-and-route from frozen RTL; record timing slack at 25 MHz; bitstream hash recorded, **not flashed**.
5. STM32 firmware builds from clean checkout; simulated test suite (56/56 baseline) rerun; binary hash recorded, **not flashed**.
6. Q9 RTL/formal: rerun formal checks (32,188 baseline, build-specific); confirm nine-unit design simulates 9⁹ state space sampling per test plan — exhaustive enumeration is not claimed.

**Pass:** zero ERC/DRC errors, timing met with positive slack, hashes recorded, second-reader sign-off. **Fail:** any unreviewed pin, negative slack, or hash mismatch — fix on paper, restart stage.

## Stage 2 — Bare board inspection (only after Gate 0 + parts in hand)

1. Photograph board both sides; record serial/revision.
2. Visual: solder bridges, missing parts, polarity marks, connector damage.
3. Continuity: each power rail to ground (expect no short; record resistance), rail-to-rail isolation.
4. **Do not apply power** in this stage.

**Pass:** no shorts, no visible defects, photos filed. **Fail:** short or damage — board quarantined, defect record, no power ever applied to it.

## Stage 3 — First power (current-limited)

1. Bench PSU set to rail voltage, current limit at 110% of predicted idle draw.
2. Power one rail at a time where design allows; watch current for 60 s.
3. Measure each rail at test points; record vs nominal (±5% unless datasheet tighter).
4. Check regulator temperature after 5 min idle; no device hot to touch beyond datasheet expectation.
5. Power down, inspect, log.

**Pass:** currents within predicted band, rails in tolerance, no excess heat, no smell/discoloration. **Fail:** current limit hit, rail out of tolerance, hot device — power off immediately, do not retry until root cause written.

## Stage 4 — Clock, reset, debug interface

1. Verify oscillator frequency (scope/counter) within datasheet tolerance.
2. Reset line behaviour on power-up and manual reset.
3. Debug probe connects, reads device ID (STM32 / ECP5 JTAG chain) — **read-only; no erase, no flash** unless Gate 0 explicitly authorized flashing for this stage.
4. Record IDs against expected values.

**Pass:** clock in tolerance, clean reset, correct device IDs read. **Fail:** wrong ID / no connect — stop, check wiring/power, never force with higher voltage.

## Stage 5 — Firmware/bitstream load (ONLY if Brian authorized flashing, in so many words)

1. Verify binary/bitstream hash equals Stage 1 frozen hash. Mismatch = abort.
2. Load via documented tool; capture full tool log.
3. First boot with serial/console logging; expect version banner matching build hash.
4. Run on-board self-test if present; then host-side smoke: envelope round-trip on loopback, law check refuse/allow pair, all-stop.
5. Power-cycle three times; identical boot each time.

**Pass:** banner matches, self-test pass, smoke pass, three clean boots. **Fail:** any mismatch — revert to prior image if one exists, else board stays unflashed-state recorded; defect filed. **Never** claim deployment from a bench boot.

## Stage 6 — Secure element & keys (hardware-born only)

1. SE050: read identity/certificate chain; verify against NXP root per datasheet procedure. Record, do not overwrite.
2. Key generation happens **on Brian's hardware only**, by Brian's hand or under his direct order. Muse never supplies, sees, or stores private keys; keys never enter the master file or chat.
3. Nitrokey enrolment for operator/anchor roles per A127 ruling; test: valid key accepted, unenrolled key rejected, revoked key rejected.
4. ML-DSA-87: confirm software path labelled as such; do not claim on-device generation.
5. Zeroize test on a **sacrificial/test** identity only: after zeroize, old identity rejected everywhere.

**Pass:** identity verifies, enrol/reject/revoke/zeroize all behave, no private key material in any log/file. **Fail:** any key material exposed or accepted-after-revoke — severity-1, stop, Brian informed same day.

## Stage 7 — Q9 unit bring-up (future; design must exist first)

Prerequisite: physical nine-state unit design reviewed and fabricated under Brian's order — **not held today**. When it exists:
1. Single unit: enumerate q₀–q₈, verify each state readback, illegal-state rejection.
2. Transition matrix measured vs design; error rates recorded honestly, no rounding into a claim.
3. Two units, then nine: cross-talk check; combined state sampling vs 9⁹ space.
4. Advisory interface: Q9 output reaches Plane as advice only; a forced bad advisory must fail closed (test plan §6.7).
5. No QKD/QRNG claim without a separate physical test record and Brian's ruling.

**Pass criteria** to be set by Brian's ruling at design freeze — not invented here.

## Stage 8 — Network bench (isolated)

1. Bench LAN only, no route to internet, no piggybacking any existing network.
2. WireGuard hub with synthetic peers; UDP 50255; AES-256-GCM envelope end to end between two bench nodes.
3. Six-band VLAN separation on bench switch: cross-band frame rejected (mirrors test plan §5.6).
4. Pull-the-plug tests: node loss, hub loss, clock skew — system fails closed, recovers per runbook.

**Pass:** bench-only traffic, separation holds, fail-closed observed. **Fail:** any traffic leaving bench, any cross-band acceptance.

## Records & stop rules

- Every stage: dated log, photos where relevant, measured values (not "looked fine"), pass/fail, tester name.
- Any stage FAIL halts progression; skipping a stage requires Brian's written ruling.
- Stop words from Brian halt work immediately, mid-stage, power made safe first.
- Honest-status line after each stage: what is now physically true vs still paper.
