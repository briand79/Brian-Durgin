# Planetary Calm-Tick Hold Timer — A125

Brian's consecutive calm-tick hold counter, fixed to record, tested,
and filed. Planetary sector ratios for the SOL Lattice with hysteresis:
trip above 1.35, reset only after 3 consecutive calm ticks at or below
1.15. Advisory measurement only. No utility control, no automatic
all-stop.

## What it does

- 15 sectors: electric, water, sewer, trash, gas, hospitals, police,
  fire, military, transport/comms, housing, plants, organics, rocks,
  atmosphere.
- Cascades: electric to water/hospitals; rocks to organics to plants
  to atmosphere; planetary excess to housing.
- Alert latch trips when peak or composite exceeds trip_limit 1.35,
  or a genuine spike is detected (step over 0.75 or over 1.80x prior).
- While latched, calm ticks count only when peak and composite are at
  or below reset_limit 1.15 with no spike and no data-quality flag.
  Stress in the hysteresis band resets the calm count to 0.
- Latch clears only after required_calm_ticks, default 3, consecutive
  calm ticks. One brief dip cannot clear it.

## Fixes to record

1. 0xFF removed: Node 255 is Science; ALL_STOP is a separate signal,
   never a slot address. This module raises an alert latch only;
   all_stop_request PH-0xB3 is always 0.
2. Flag collisions fixed for 15 sectors: sector flags PH-0xA0 to
   PH-0xAE; data-quality PH-0xAF; spike PH-0xB0; alert latch PH-0xB1;
   calm-tick counter PH-0xB2; all_stop_request PH-0xB3.
3. Slots are an internal PH register map, not node acts/addresses.
   Raw PH-0x00 to PH-0x0E, effective PH-0x20 to PH-0x2E, composite
   PH-0x2F, cascade deltas PH-0x62, PH-0x63, PH-0x66 to PH-0x69.
4. Bad input sets data_quality_flag only. NaN, negative, oversize,
   boolean, unknown keys, or bad prior values never trip the latch.
   Bad data also cannot prove calm: a latched alert holds and the
   calm count resets until clean calm ticks arrive.
5. Spike decision: a genuine spike on clean prior data trips the
   alert latch (sudden change is a stress signal), never all-stop.
   A spike computed from bad prior data is suppressed.
6. Python/C++ fallback parity: invalid ratio falls back to neutral
   1.0 in both; sequences and composite match.
7. Eight Laws gate: intervention_allowed refuses on Law 0 Earth-life
   harm (organics, rocks, atmosphere, Earth systems), Law 1
   plant-life harm (plants sector), or all-stop, and requires
   7-of-11 quorum. Measurement is advisory; intervention needs
   the gate.
8. Clean Omega wrapper: Omega 4pi sr, Psi0 1000 Hz, gamma_sync 0.05,
   tau_sync 20 s, ell0 1 m, UDP 50255, Sol 0, Science 255. Python
   and C++ clean: no comments, no docstrings, no dollar signs.
9. Weights sum 1.07 as supplied and are normalized in code;
   documented here. Gains, weights, limits, and tick count are
   uncalibrated policy numbers.

## Placement in the record

Planetary hold timer beside the A124 zero-barrier module: Monitoring
measures sector pressure and latch state; Restoration/Plane sectors
record and recover; Intervention acts only on Eight-Laws-gated,
7-of-11-approved human action. Records/state only, no utility
control or SCADA, per Plane ruling.

## Tests

Python + C++ parity suite 31/31 PASS: calm composite 1.0, trip above
1.35, no 0xFF slot, all-stop never, calm ticks 1 and 2 hold, tick 3
clears, hysteresis band resets calm count, bad input data-quality
only, bad input cannot prove calm, boolean/unknown rejection, spike
trips alert only, bad prior suppresses spike, flag map, PH register
map, weights, Omega wrapper, Law 0/Law 1/all-stop/quorum gate,
advisory/no-control, planetary cascade, clean modules, C++ compiles
clean with -Wall -Wextra -Werror, C++ sequence and composite parity.
Counts distinct from A124 28/28, A123 23/23, chip RTL 361/0,
red team 57/57, formulas 47/47. Never merged.

## Honest limits

Advisory module, not deployed, no real sector data, no utility
control, no automatic all-stop, gains/weights/limits uncalibrated
policy. Software/formulas/tests held and complete; real nodes,
hardware-born keys, and deployment are builder/operator steps.

Master: https://drive.google.com/file/d/1koSAfWlDFxGx0_CK66XkPoto1SeyfVXH/view?usp=drivesdk
Designed by Brian Joseph Durgin. Code and checking by Muse under his orders.
