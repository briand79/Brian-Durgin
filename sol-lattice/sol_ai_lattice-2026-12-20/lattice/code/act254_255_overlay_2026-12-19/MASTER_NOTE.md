# Master note — Act 254/255 /32 overlay — 2026-12-19

For the master file, on Brian's order of 2026-12-19 19:51 CST. Paper/simulation only. No live network changed, nothing flashed, ordered, fabricated, or deployed. This note lives inside the package; the master file itself was not edited by this package.

## Ruling implemented

Industry-standard rulings of 2026-12-19, item 3 (source: LATTICE_INDUSTRY_STANDARD_RULINGS_2026-12-19/RULINGS.md): Acts 254 and 255 are carried as /32 host overlays on the band subnets; per-band gateway .254 addressing from the A153 ruling is unchanged (Science Act 254 owns 10.246.0.254, Science gateway 10.246.0.1, other bands keep .254); the overlay fails closed. Designs and rulings are Brian's; code by Muse under his orders.

## What act_overlay.py does

- Gateway plan per A153: Science gateway is 10.246.0.1; Command, Monitoring, Intervention, Restoration, and Protection gateways stay at subnet .254. Science Act 254 owns 10.246.0.254 as a host address — it is not the Science gateway.
- Overlay routes: Act 254 is 10.246.0.254/32 and Act 255 is 10.246.0.255/32, host overlays on the Science subnet (VLAN 246), reached via the Science gateway 10.246.0.1. No other act has an overlay route. Act 255's address is the Science subnet broadcast address as a plain subnet member; the /32 overlay is the only path that carries it as a host, which is exactly why the overlay exists.
- Fail closed: the overlay table contains a /32 only while that act is enrolled. Resolving 10.246.0.254 or 10.246.0.255 for an unenrolled act is denied outright — longest-prefix matching never falls back to the plain /24 Science subnet route for those two addresses. Addresses outside the six lattice subnets are denied (no default route).
- Sol 0 has no address and is never routable; ZERO 256 is loopback 127.0.0.1 only, local, never routed.
- Consistency: the band subnet table is the networking_complete_2026_12_19 table, and a test loads that module when present in the layout and asserts all six subnets and all 255 act host addresses match it exactly, so the overlay cannot drift from the networking plan of record.

## Tests (this package only, not merged with any other count)

test_act_overlay.py: 18/18 PASS. Coverage: Science gateway .1 and Act 254 owning .254; the other five bands keeping .254 gateways; both overlay routes /32 inside the Science subnet via 10.246.0.1; no overlay for any other act; enrolled 254/255 routing via the overlay; unenrolled 254/255 denied with no subnet fallback (checked by address and by act); a plain Science host (10.246.0.250) still routing on the subnet via 10.246.0.1; outside addresses denied; Sol 0 never routable; 256 loopback only; and the networking_complete consistency check, which ran (not skipped) in the repo layout.

## Honest limits

Addressing simulation only: no switch, router, or host has these routes applied, and no live network was touched. MAC addresses and WireGuard keys remain USER_SUPPLY. Real nodes and deployment are the next stage.
