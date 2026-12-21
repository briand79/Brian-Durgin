# Subsystem 4 of 8 — PROTON CORE + POLAR HUBS, full CAD (paper/CAD only)

Brian's standard (2026-12-20): highest-end CAD, build-the-part-from-the-file
detail — every line, every joint drawn and dimensioned. No placeholder boxes.
Fasteners are full washer/head/shank/washer/nut stacks; seals are modelled
rings seated in modelled grooves; welds are modelled beads with sizes.
Nothing ordered, fabricated or quoted. **Negative-energy source untouched —
no negative-energy mechanism is modelled or claimed anywhere in this
subsystem.** The core of record is core-fed: proton core → crystals; core
exhaust → stern proton engines.

Built on the prior package `EVENT_HORIZON_CAD_SOLIDS_2026-12-20` (same
CadQuery toolchain, conventions and bolt-stack helper). **B3 polar hub
bracket is included by reference, NOT remodelled** — its STEP/STL are copied
verbatim as `REF_B3_HUB_BRACKET` (Ø900 flange, Ø360 H7 bore + keyway 90×21,
8× M24 stacks, 223.4 kg).

## Of record used

- Core Ø **22.9 m** (Rev 4 sizing line; core assembly mass line 5,030.3 t is
  an ESTIMATE at 800 kg/m³ mean density over the sphere volume — see mass
  note below).
- Rings hub-connected at the poles, one pair; core at centre; copper ring
  centreline R12.50 m clears the shell R11.45 m by 1.05 m.
- DT fuel of record: **D 3.556 kg/day, T 5.325 kg/day at 34.7 GW fusion**;
  neutron 27.799 GW, alpha 6.901 GW; ledger 54.03375 GW = 34.7 + 19.33375.
- MHD context numbers of record (not geometry): B = 5 T, n = 1×10²⁰ m⁻³,
  T = 10 keV D–T.
- B3 hub interface: bore Ø360, keyway 90×21, PCD Ø720, 8× M24.

## Parts (CAD mass at stated material, steel 7850 unless noted)

| Part | Content | BBox mm | Mass |
|---|---|---|---|
| D1_CORE_SHELL | hollow sphere Ø22900, wall 250 (DEFAULT), polar bosses Ø1100×300 + Ø360 bores, fuel boss Ø620 bore Ø300, exhaust boss Ø940 bore Ø500, 4× instrument bosses Ø300 bore Ø100 at lat 45° | 23080×22930×23300 | 3,165,653 kg |
| D2_FUEL_FEED_PORT | flange Ø600 t50, bore Ø300, seal groove Ø380/440×8, 12× M20 stacks PCD500 | 600×600×92 | 85.1 kg |
| D3_EXHAUST_PORT | flange Ø900 t60, bore Ø500, groove Ø580/660×8, 16× M24 stacks PCD780 | 900×900×109 | 212.2 kg |
| D4_INSTRUMENT_FEEDTHROUGH | flange Ø260 t30, bore Ø100, plug disc 4× Ø20 holes, groove Ø140/180×6, 6× M12 stacks (×4 installed) | 260×260×57 | 11.7 kg ea |
| D5_HUB_SHAFT | Ø360×2600, DIN 6885 keyway + key 90×45×900, collar Ø520×80 + 2× M20 set screws, hex locknut AF520×90 (×2 installed) | — | 2,249.3 kg ea |
| D6_PORT_SEAL_RINGS | metal C-seal rings as torus rings: fuel Ø410, exhaust Ø620, instrument Ø160 | — | 25.3 kg (set of 3) |
| D7_HUB_SEAL_HOUSING | housing Ø620/372×150, 3 internal grooves, **3 split seal rings Ø356/380×18 modelled as rings**, 8× M16 stacks (×2 installed) | 620×620×184 | 230.3 kg ea |
| D8_HUB_TO_SPINE_ADAPTER | ring Ø1500/880×80, pilot recess Ø904×12 for B3 flange, 8 ribs 240×130 t14, 16× M30 stacks (×2) | 1500×1500×242 | 758.6 kg ea |
| D9_HUB_TO_RING_FLANGE | flange Ø1200 t70 + boss Ø700×50, bore Ø360 + keyway 90×21, **a12 weld torus** at boss foot, 12× M27 stacks (×2) | 1200×1200×148 | 693.4 kg ea |
| REF_B3_HUB_BRACKET | prior package, verbatim (×2) | Ø900 class | 223.4 kg ea |

**Installed subsystem total ≈ 3,174.3 t** (shell 3,165.65 t + ports/seals
≈0.37 t + both polar hub stacks ≈8.28 t incl. B3 pair).
Mass note: the record's 5,030.3 t core line is a mean-density estimate for
the whole core assembly (internals included); this CAD models the shell and
external interfaces only — no internals are in the record to model — so the
two figures are not in conflict and neither replaces the other.

## Joints

K1 B3 → polar boss: 8× M24 (B3 stacks). K2 shaft → B3: Ø360 H7/k6 + key
90×45 (proud 19 into B3 keyway 21 deep). K3 retaining: collar + 2× M20 set
screws + hex locknut AF520 (thread not modelled, noted on drawing).
K4 seal housing → B3 boss face zone: 8× M16. K5 adapter → brass spine:
16× M30. K6 ring flange → gold pair hub: 12× M27. K7 fuel: 12× M20.
K8 exhaust: 16× M24. K9 instrument: 6× M12 ×4. All stacks modelled in full.

## Verification — this subsystem only

**44/44 PASS** (VERIFICATION_CORE_HUBS_2026-12-20.txt): every STEP re-opens
with matching bounding box (9 parts + subassembly, 415 solids, z-span
27,200 mm = 2× ring-flange top); shell volume within 6% of the analytic
hollow sphere; shaft/bore, seal/groove, pilot/flange and port-bore interface
checks all pass; all STEP/STL, 7 drawing sheets (SVG+PDF) and the DXF
present. Renders eye-checked: shell, shaft, seal housing (grooves + rings
visible), ports. The first assembly render crop was a tessellation-fan
artifact of the sphere STL; a dedicated north-pole stack render was made
instead (RENDER_POLE_STACK_NORTH.png).

## Defaults register — flagged, NOT in the record (Brian may rule)

Shell wall 250; shell material steel; polar boss Ø1100×300; fuel bore Ø300 /
flange Ø600 t50 / PCD500 / M20×12; exhaust bore Ø500 / flange Ø900 t60 /
PCD780 / M24×16; instrument bore Ø100 / flange Ø260 / count 4 at lat 45°;
shaft length 2600; key 90×45×900 (DIN 6885 size is standard, length default);
collar Ø520×80; locknut AF520 (thread unmodelled); seal housing Ø620/372×150,
grooves at z35/75/115; seal rings Ø356/380×18, 18° split gap, ID interference
on shaft; port C-seal cross-sections Ø30/Ø30/Ø20 (modelled round-section,
C-section noted); adapter Ø1500/880×80, PCD1300, M30×16, ribs 240×130 t14;
ring flange Ø1200, PCD1020, M27×12; seal metal density 8900; fits H7/k6;
general tolerance ISO 2768-mK. **Record-pinned: core Ø22.9 m, B3 interface
(Ø360 bore, keyway, 8× M24), copper centreline R12.50 m, fuel/ledger/MHD
figures.**

## Files

step/ + stl/ (9 new parts + REF_B3 + SUBASSEMBLY_CORE_HUBS), src/
(params4, parts4, build4, drawings4, renders4, verify4), drawings/
(7 sheets SVG+PDF + DRAWINGS_CORE_HUBS.dxf), renders/ (11 PNG),
build_results.json, verification.json, this report.

Honest status: design and CAD held and complete on paper; fabrication next
and not started. Not filed to Drive/GitHub.
