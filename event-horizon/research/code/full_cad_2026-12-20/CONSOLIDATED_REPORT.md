# EVENT HORIZON 002 — FULL CAD CONSOLIDATED REPORT (2026-12-20)

Brian's order 2026-12-20 17:34 CST: the extreme AutoCAD treatment for ALL
parts of the Event Horizon. Paper/CAD only — nothing ordered, fabricated,
quoted or posted. Negative-energy source untouched, stays OPEN.

## 1. What was built
Eight subsystems, each to the same standard as the 2026-12-20 CAD solids
package (which is included by reference, not redone): full parametric
CadQuery sources, STEP (primary) + STL per part, dimensioned drawing sheets
(SVG+PDF; DXF where the toolchain produced it), eye-checked renders, and a
subsystem report with its own defaults register. No placeholder boxes
anywhere; the one control unit (bus) is enclosure + board outline +
connector faces, flagged D7-08.

## 2. Tests — reported SEPARATELY, never merged
| Subsystem | Tests |
|---|---|
| 01 Gold rings | 84/84 PASS |
| 02 Copper Z | 51/51 PASS |
| 03 Brass spine | 67/67 PASS |
| 04 Core + hubs | 44/44 PASS |
| 05 Gear train | 55/55 PASS |
| 06 Facets | 34/34 PASS |
| 07 Bus + cells | 46/46 PASS |
| 08 Wobbler + cradle | 56/56 PASS |
(Prior CAD solids package: 75/75 PASS, its own count, unchanged.)

## 3. Mass — the delta, plainly
CAD-modelled engine total: 5,303.7 t vs the record known total 3,504.3 t —
delta +1,799.4 t (+51%). The record total STANDS until Brian rules. The two
numbers are built differently: the record is parametric/mean-density lines
(its core line alone is a 5,030.3 t estimate incl. internals; its gold
gyro-basis is solid-torus at 3,967.1 t), while CAD masses are exact volumes
of the modelled geometry at flagged defaults — the core shell wall (250 mm
default) is the biggest single lever, and the gold rings' hollow CAD
sections (1,199.0 t) come in UNDER their solid-torus record basis. Full
table in MASTER_PARTS_LIST.md. Cradle 1,055.6 t is ground support, beside
the engine total, never inside it.

## 4. Assembly
Staged subassembly STEPs per subsystem (gold pair assembly, full 32-bay
spine, core subassembly 415 solids, gear train, one-facet + fleet placement,
one-segment + 20-segment bus roll-up, wobbler, cradle at full 48 m). A
single monolithic full-engine STEP was NOT produced: the package is 1.3 GB
and subsystems were modelled in local frames of record; a forced merge
would risk silent misplacement. The staged subassemblies are the assembly
of record for this package — stated plainly, not hidden.

## 5. Clearance
Envelope-containment re-check (CLEARANCE_CHECK_2026-12-20.md): every new
solid inside its paper envelope; record worst gaps HOLD — X-Y 0.499 m,
Y-Brass 1.025 m, Brass-Copper 0.429 m, all above the 0.40 m floor. One
internal deviation flagged (gold track-strip seat radius).

## 6. Record tensions found and flagged (defaults register)
Copper Z diameter (record dia25.00 m governs over the brief's 36.61),
Gold Y diameter (record dia36.61 m), Z-ring bearings (002 bench ruling
governs), CAD-vs-record mass delta. All in DEFAULTS_REGISTER_FULL.md.

## 7. Filing
Drive EVENT HORIZON -> 12_Formulas_Studies: per-subsystem zips + this
consolidation zip, read-back MD5 verified (see FILING_NOTE).
GitHub briand79/Brian-Durgin: text/source files + drawing SVGs under
event-horizon/code/full_cad_2026-12-20/; STEP/STL/PDF/PNG binaries live in
the Drive zips + local package only (connector push is text-only).
