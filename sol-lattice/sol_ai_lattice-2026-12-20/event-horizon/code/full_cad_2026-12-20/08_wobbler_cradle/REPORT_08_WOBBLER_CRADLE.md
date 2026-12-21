# Subsystem 8 of 8 — Wobbler + Assembly Cradle, full CAD (paper CAD only)

Brian's standard (2026-12-20): highest-end CAD, build-the-part-from-the-file
detail — every line, every joint drawn and dimensioned, no placeholder boxes.
Fasteners are full washer/head/shank/washer/nut stacks, welds are modelled
beads, load cells are modelled parts (body + button + cable gland + cable),
bearings are races + balls. Toolchain: CadQuery 2.8.0 parametric Python,
reusing the conventions of `EVENT_HORIZON_CAD_SOLIDS_2026-12-20`.
Paper/CAD only — the cradle is a ground-support paper design; nothing
ordered, fabricated or quoted. Negative-energy source untouched, stays OPEN.
Not filed to Drive/GitHub.

Verification: **56/56 PASS, this subsystem only** (VERIFICATION_08.txt).
Every STEP re-opened; bounding boxes match within 2.5 mm (worst 1.4 mm,
W3 weld-bead torus tessellation).

## Of record used
360° wobbler; spin/precession 0.50/0.50 RPM; copper Z connects to the
wobbler; assembly cradle base 48 m; 16 saddles per ring, never two-point
support; 3000:1 gearing; gusset plate 400×400×12 and 12 mm fillet weld size
from the prior CAD package; engine mass of record 3,504.3 t (20-crystal).
Assembly sequence of record drawn on DRAWING_ASSEMBLY_SEQUENCE:
cradle → brass → copper → gold X/Y hubs → bearings → crystals → 3000:1
gearing → proton core last → cage/room/forks/master computer → dry spin
0.50 RPM.

## Parts (STEP + STL + parametric source each)
| Part | Content | BBox mm | Mass |
|---|---|---|---|
| W1_SLEW_BEARING | outer race OD3800/ID3260×300, inner race OD3000/ID2440×280, groove torus, 40× balls Ø240 pitch R1565 | 3801×3800×301 | 14,633.6 kg hardened steel |
| W2_TABLE_DRIVE | table Ø3600×200, skirt ring, 60T ring gear, 12T drive pinion Ø720 (5:1 slew stage), shaft, 12× M30 stacks | 4545×3890×1181 | 25,128.0 kg steel |
| W3_YOKE_HOUSING | housing OD4200/ID4000×800 with 90° section removed, base flange + 16× M24 stacks, 2 yoke cheeks t400 + a12 weld beads, cross shaft Ø600×3300 | 4401×4400×3205 | 31,148.3 kg steel |
| W3A_TILT_BEARINGS | per cheek: races OD1280/ID1080 + OD920/ID620, 24× balls Ø110 pitch R500 (×2 cheeks) | 2700×1280×1280 | 2,458.8 kg hardened steel |
| W4_TOP_FLANGE_COPPER_Z_INTERFACE | flange Ø2200×120, bore Ø1200, pilot ring, a12 weld torus, 24× M36 stacks | 2201×2200×318 | 5,007.9 kg copper |
| C1_CRADLE_BASE_FRAME | 48,000×48,000 frame: hollow box beams 800×800 wall 40 (perimeter + 6 cross), 9 gusset plates 400×400×12 (record) + a12 weld beads | 48000×48000×1192 | 452,420.1 kg steel |
| C2_SADDLE_LOADCELL_JACK | base plate, jack (screw Ø130, pad Ø650, handwheel + spokes), post 650×650×1800 + 4 ribs, load cell (body Ø320×220, button Ø130, base flange, hex gland + cable), conforming head 1800×1000×450 cut R1350, 4× M24 anchors | 1801×1466×2930 | 12,494.1 kg steel (per station) |
| C3_LEVELLING_FOOT | pad Ø650×60, swivel boss + ball, screw Ø130×700, hex AF190, handwheel, 4× M20 stacks | 650×650×871 | 427.4 kg steel |
| WOBBLER_SUBASSEMBLY | housing + slew bearing + table/drive + yoke/shaft + tilt bearings + top flange | 4801×4400×3941 | 77,756.1 kg |
| CRADLE_SUBASSEMBLY | frame + 8 levelling feet + 48 saddle stations (16/ring × Gold X R21.43 m, Gold Y R18.305 m, Copper R12.50 m), saddle heights follow each ring's underside circle, centre height 24,000 mm datum | 48000×48000×23657 | 1,055,554.0 kg |

## Mass statement (kept separate, as ordered)
- **Cradle subassembly total: 1,055.6 t — GROUND SUPPORT, not engine mass.**
- Wobbler subassembly: 77.8 t (ships with the machine; counted here only,
  not added into the engine ledger).
- **Engine total of record stays 3,504.3 t** (20-crystal record,
  2026-12-19). The cradle's 1,055.6 t stands BESIDE it, never inside it.

## Counts
Saddle stations 48 (16 per ring × 3 rings), load cells 48 (one per saddle,
modelled in full), slew balls 40, tilt balls 48, ring-gear teeth 60,
pinion teeth 12, modelled fastener stacks: W2 12×M30, W3 16×M24,
W4 24×M36, per saddle 4×M24, per foot 4×M20.

## Defaults register (stated defaults — Brian can rule; none hidden)
All wobbler internal dimensions are DEFAULT (the record fixes the wobbler's
function, 360° motion and rates, not its part sizes): slew bearing
OD3800/ID3260/ID2440, balls Ø240 ×40 pitch R1565; table Ø3600×200; ring
gear 60T / pinion 12T Ø720 = 5:1 slew stage (DEFAULT stage inside the
3000:1 total of record); housing OD4200/ID4000×800, 90° section; yoke
cheek t400, cross shaft Ø600; tilt races OD1280/920, balls Ø110 ×24 pitch
R500; top flange Ø2200×120 bore Ø1200, 24× M36 PCD1900; B3-style weld a12
used at yoke feet (record size). Cradle defaults: beam 800×800 wall 40;
saddle head conforming radius R1350 (= gold tube envelope R1300 of record
+ 50 clearance); post 650×650×1800; load cell body Ø320×220 / button Ø130;
jack screw Ø130, pad Ø650; ring centre height 24,000 mm over frame top;
saddle plan offsets (rings side-by-side along Y at −15,000 / 0 / +15,000);
general tolerance ISO 2768-mK. Of record: 48 m base, 16 saddles/ring,
400×400×12 gusset plate, a12 welds, 0.50/0.50 RPM, 3000:1.

## Files
src/ (params.py, parts.py, build_all.py, drawings.py, renders.py,
verify.py), step/ + stl/ (8 parts + 2 subassemblies), drawings/ (9 sheets
× SVG + PDF + DXF), renders/ (10 PNG, eye-checked: wobbler subassembly
reads as table + ring gear/pinion + yoke + shaft + tilt bearings; saddle
render shows conforming concave head, post, load-cell button, jack pad;
cradle render shows the 48 m frame with the three saddle arcs — saddle
detail is at C2 scale, not visible at 48 m span), build_results.json,
verification.json, VERIFICATION_08.txt.

Honest status: design and CAD held and complete on paper; fabrication
next and not started. Nothing ordered, fabricated, quoted or posted.
