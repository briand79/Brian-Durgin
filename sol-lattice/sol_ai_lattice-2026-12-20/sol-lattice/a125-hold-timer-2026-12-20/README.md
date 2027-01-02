# A125 Hold Timer: Planetary Calm-Tick Hold Counter (standalone)

**Historical standalone model:** its sector taxonomy predates the
[current 15-sector core record](../../sol_ai_lattice.py). Its timer,
weights, and bundled specification remain the dated version; do not
interchange its inputs with the current core model.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Built 2026-12-20 from `A125_spec.md` (copy included, SHA-256 identical to the untouched original).

## What it is

A125 is Brian's consecutive calm-tick hold counter for the 15 planetary sectors of the SOL Lattice
(electric, water, sewer, trash, gas, hospitals, police, fire, military, transport/comms, housing,
plants, organics, rocks, atmosphere). It is advisory measurement only: no utility control, no SCADA,
and no automatic all-stop. `all_stop_request` (PH-0xB3) is always 0, and Node 255 is Science, never a slot.

## Behavior (per A125_spec.md)

- Cascades: electric to water/hospitals; rocks to organics to plants to atmosphere; planetary excess to housing.
- Alert latch trips when peak or composite exceeds `trip_limit` 1.35, or a genuine spike is detected
  (step over 0.75, or over 1.80x prior when prior > 0.05). A spike trips the alert only, never all-stop.
- While latched, a tick is calm only if peak and composite are at or below `reset_limit` 1.15, with no
  spike and no data-quality flag. Stress in the hysteresis band (1.15 to 1.35) resets the calm count to 0.
- The latch clears only after `required_calm_ticks` (default 3) consecutive calm ticks.
- Bad input sets `data_quality_flag` only: NaN, infinities, negative, oversize (> 100000), boolean,
  non-numeric, unknown keys, non-mapping frames, and bad prior values never trip the latch.
  Invalid ratios fall back to neutral 1.0. Bad data cannot prove calm: a latched alert holds and the calm count resets.
- A spike computed from bad prior data is suppressed; a spike is also suppressed when the current frame is bad.
- Config validation (from the 2026-12-19 negative-test fixes): invalid `prev_calm_ticks`,
  `required_calm_ticks`, `prev_alert_latch`, limits, spike parameters, gains, or `cascade_boost` raise `ValueError`.
- Eight Laws gate: `intervention_allowed` refuses on Law 0 (Earth-life harm), Law 1 (plant-life harm),
  or all-stop, and requires a 7-of-11 quorum.
- PH register map: raw PH-0x00..0x0E, effective PH-0x20..0x2E, composite PH-0x2F,
  cascade deltas PH-0x62, 0x63, 0x66..0x69, sector flags PH-0xA0..0xAE, data-quality PH-0xAF,
  spike PH-0xB0, alert latch PH-0xB1, calm-tick counter PH-0xB2, all_stop_request PH-0xB3.
- Weights sum to 1.07 as supplied and are normalized in code. Gains, weights, limits and tick count
  are uncalibrated policy numbers.

## Additions in the standalone build

- `A125HoldTimer`: a stateful wrapper that carries the latch, calm count, and previous frame across ticks.
  - `tick(ratios)` evaluates one frame and returns a sealed record.
  - `release(ratios, votes, law0_harm=False, law1_harm=False, all_stop=False)` is an operator release of a
    held latch. It is granted only when the latch is held, the current frame is clean and calm, and the
    Eight Laws gate passes with 7-of-11 quorum; otherwise it is refused and the latch is unchanged.
  - `abort()` is an operator abort that clears the advisory latch and calm count. It never raises all-stop.
    A later frame with real stress trips the latch again.
  - `reset()` returns the timer to its initial IDLE state.
- Tamper evidence: every stateful record carries a SHA-256 `seal` over its slots and status fields.
  `verify_record(record)` / `timer.check_tamper(record)` return False if any sealed field was altered.
- States reported as `IDLE` or `HOLD`.

## Differences from the recorded planetary_hold_timer.py

On clean inputs the outputs match the recorded A125 `planetary_hold_timer.py` (the 2026-12-19 fixed copy)
exactly, including slots; the suite checks 1500 random clean sequences. Two spec-driven differences on bad input:

1. Negative and oversize ratios fall back to neutral 1.0 (spec fix 6: "invalid ratio falls back to neutral 1.0").
   The recorded module clamped negatives to 0.0 and values above 10 to 10.0, so an oversize value above
   100000 still tripped the latch there, against spec fix 4 ("oversize ... never trip the latch").
2. Non-mapping frames (None, lists, strings) set the data-quality flag instead of raising an exception.

## Omega constants

Omega = 4*pi sr, Psi0 = 1000 Hz, gamma_sync = 0.05, tau_sync = 20 s, ell0 = 1 m, UDP 50255, Sol 0, Science 255.

## Usage

```
python3 -m pytest -q test_a125_hold_timer.py

from a125_hold_timer import A125HoldTimer, planetary_hold_timer, SECTORS

frame = {k: 1.0 for k in SECTORS}
out = planetary_hold_timer(dict(frame, electric=2.0))
print(out["alert_latch"], out["calm_ticks"], out["state"])

timer = A125HoldTimer()
timer.tick(dict(frame, electric=2.0))
for _ in range(3):
    rec = timer.tick(frame)
print(rec["alert_latch"], timer.check_tamper(rec))
```

Standard library only; Python 3.9+.

## Verified results (2026-12-20)

- pytest: 101 passed, 0 failed.
- Omega hygiene (checked with Python tokenize, ast, and raw string counts):
  - a125_hold_timer.py: 0 comments, 0 docstrings, 0 dollar signs.
  - test_a125_hold_timer.py: 0 comments, 0 docstrings, 0 dollar signs.
  - No pass/ellipsis filler; module imports standard library only; no reference to the former coder name.
- Coverage: Omega constants, sectors and weights, PH register map, cascades, trip and hysteresis,
  calm ticks 1/2/3, spikes, bad input and faults, config validation, advisory/no all-stop, Eight Laws gate,
  stateful hold/release/abort/reset, tamper seals, reference parity, and hygiene self-checks.

## SHA-256

    87ee38d22d349fd98dd69b6fed48ef96f13f43765b618b0fdc98c8459ee7e14c  a125_hold_timer.py
    9d7e1ce72aeeb5c8049652371d0527ba3e1c32ceaf429e9fc07205963f289362  test_a125_hold_timer.py
    3952b834f25a6fc30a4f35e4f9c8586717e36a0a76fca1ff5243f33770602903  A125_spec.md

## Honest limits

Advisory module, not deployed, no real sector data, no utility control, no automatic all-stop.
The SHA-256 seal detects accidental or casual alteration of a record; it is not a keyed signature.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [a125_hold_timer.py](a125_hold_timer.py)
- [A125_spec.md](A125_spec.md)
- [README.md](README.md)
- [test_a125_hold_timer.py](test_a125_hold_timer.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
