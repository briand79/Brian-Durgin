# Event Horizon — GATE_08 Pre-Fabrication Engineering & BOM Mass Closure Audit

**Date:** 2026-12-20
**Credit:** Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok.
**Scope:** Paper/analytical audit only, run on Brian's go-ahead ("Go ahead and run gate eight"). Event Horizon only, kept separate from Quantum 9. No original local or Google Drive file was modified or deleted. No vendor certification, bench test, arc-flash lab test, FEA sign-off or hardware sign-off is claimed. Manufacturing gate stays **CLOSED**; ready_to_fabricate = false; orders placed = 0.

## 1. Ruled configuration used (Brian, Dec 19 Muse rulings)

| Item | Ruled value | Source |
|---|---|---|
| Crystals / bays | 20 crystals (10/ring) / 40 bays | Delegated + ship rulings |
| Ledger | 54.03375 GW (54.033 record) = 34.700 fusion + 19.33375 crystals | Delegated rulings |
| Bus | **10 kV** (legacy BOM label BUS-100KV is historical only) | Rulings sheet, facet+bus rulings |
| Waste-heat allowance | 10% capacity = 5.403375 GW | Waste 10% + delegated ruling 4 |
| Radiator | 51,060 m² **radiating** area at 1200 K, eps 0.90 = 25,530 m² physical two-face panel (R3) | Integration ruling R3 |
| GATE_05 | **1.489x** vs 1.39x floor (Brian kept 1.489x) | Ship rulings, 20:13 CST |
| Bus containment | N = 20 sealed segments, 1 ms clearing, dump R 1.851 mOhm | Facet+bus, ship rulings |
| Core | Two-ring core only: Gold X 42.86 m, Gold Y 36.61 m, brass spine 29.91 m, copper Z 25.00 m | Record |

## 2. BOM mass closure

### Finding on the old 002G BOM
The 002G BOM lists RING-XY-COMP = 3,503.8 t, but 3,503.8 t is the **whole lighter ring total** (gold X 1,133.0 + gold Y 967.8 + copper Z 1,240.9 + brass spine 162.1). Adding SPINE-BRASS-32 (162.1 t) again gives the reported "known mass" 3,665.9 t (3,666.4 t for the 40-bay), which double counts the spine. The correct known golds + spine is **2,262.9 t** (baseline) / **2,263.4 t** (ruled 40-bay). Adding the copper Z record mass 1,240.9 t recovers the record totals **3,503.8 t / 3,504.3 t** exactly.

### Copper Z mass
LIGHTER_MACHINE_RULING_ADDENDUM_2026-12-16.md gives the copper Z saving (864.9 t) but not the retained mass directly. The retained mass follows from verify_lighter.py (retained = 2,105.8 − 864.9) and is stated in the 2026-12-19 holes audit: **1,240.9 t**. It is used as the nominal, with composite-former density 1,400–1,800 kg/m³ as bounds.

### Ruled 20-crystal / 40-bay mass table (tonnes)

| BOM line | Low | Nominal | High | Basis / tag |
|---|---:|---:|---:|---|
| RING-XY-COMP (gold X 1,133.0 + gold Y 967.8) | 2,100.8 | 2,100.8 | 2,100.8 | known record |
| SPINE-BRASS-40 | 162.6 | 162.6 | 162.6 | known record |
| **Known golds + spine** | **2,263.4** | **2,263.4** | **2,263.4** | |
| RING-Z-CU | 1,217.42 | 1,240.92 | 1,264.42 | record-derived from lighter ruling |
| CRYSTAL-SI3N4 (20 stations) | 47.69 | 71.83 | 106.30 | COMPUTED_ESTIMATE_PENDING_VENDOR_QUOTE |
| SWASH-A56 | 93.55 | 172.79 | 311.08 | COMPUTED_ESTIMATE_PENDING_VENDOR_QUOTE |
| BUS-10KV (legacy label BUS-100KV) | 8,318.87 | 11,331.39 | 17,387.87 | COMPUTED_ESTIMATE_PENDING_VENDOR_QUOTE |
| RAD-1200K | 84.25 | 183.82 | 331.89 | COMPUTED_ESTIMATE_PENDING_VENDOR_QUOTE |
| TF002-SENS | 0.92 | 2.56 | 6.54 | COMPUTED_ESTIMATE_PENDING_VENDOR_QUOTE |
| **Six lines subtotal** | **9,762.70** | **13,003.31** | **19,408.10** | |
| **Engine dry total** | **12,026.10** | **15,266.71** | **21,671.50** | computed estimate |

Baseline 16-crystal / 32-bay for comparison: known golds + spine 2,262.9 t; six lines 9,152.18 / 12,165.79 / 18,120.07 t; engine dry **11,415.08 / 14,428.69 / 20,382.97 t**.

### How each estimate was built
- **RING-Z-CU:** m = 2,105.8 x (0.50 + 0.50 x rho_former / 8,960), rho_former 1,400 / 1,600 / 1,800 kg/m³. Silver clad (~50 µm) adds about 0.2 t, within rounding.
- **CRYSTAL-SI3N4:** ruled Facet C carbon-composite plates 10 mm = 1.6 t each, **32.0 t** for 20; ruled 8 mounts/facet at 5 / 27.5 / 50 kg = 0.8 / 4.4 / 8.0 t; crystal seat perimeter frames (10 m square facet, section 0.10 / 0.15 / 0.20 m composite) = 12.8 / 28.8 / 51.2 t; Si3N4 balls (320 / 480 / 640 balls, Ø 50 / 100 / 150 mm, 3,210 kg/m³) = 0.13 / 1.61 / 7.26 t; hardened track strips (4 x π x (42.86 + 36.61) = 999.8 m) = 1.96 / 5.02 / 7.84 t.
- **SWASH-A56:** annular composite swashplate OD 20 m / ID 6 m, thickness 0.15 / 0.25 / 0.40 m = 68.6 / 114.4 / 183.0 t; steel spherical centre pivot Ø 1.5 / 2.0 / 2.5 m half-filled = 6.9 / 16.4 / 32.1 t; 12 actuators at 500 / 1,000 / 2,000 kN = 3 / 12 / 36 t; wobbler 3000:1 drive trains = 15 / 30 / 60 t. **None of these dimensions is in the record; all are assumptions.**
- **BUS-10KV:** J = 1.97 A/mm² (record). Total 5,403.375 kA, main conductor 2.743 m² = 24,576 kg/m (record cross-check at 50.167 GW: 22,817 kg/m vs record 22.82 t/m, matches). Per-crystal feeder 96.669 kA = 440 kg/m; copper Z feed 3,470 kA = 15,782 kg/m. Two poles; main route 150 / 200 / 300 m, each crystal feeder 10 / 15 / 25 m, copper Z feed 20 / 30 / 50 m. Copper 8,180 / 11,041 / 16,763 t; XLPE insulation (25 / 40 / 60 mm) 54 / 120 / 285 t; 20-segment switchgear 60 / 120 / 240 t; sealed cells 20 / 40 / 80 t; dump resistor + limiters 5 / 10 / 20 t.
- **RAD-1200K:** 0.10 x 54.03375 GW = 5.403375 GW; flux 105,823 W/m²; radiating 51,060.6 m², panel 25,530.3 m². Areal density (not ruled) 3 / 6 / 10 kg/m² of panel = 76.6 / 153.2 / 255.3 t; structure/manifold/deployment +10 / 20 / 30%.
- **TF002-SENS:** 212 nodes x 2 redundant channels = 424 channels; node 0.5 / 1.5 / 4 kg, harness 5 / 10 / 20 m at 0.10 kg/m, DAQ 0.5 / 1.5 / 4 t. Sensors only.

### Headline consequence
At the ruled **10 kV**, the copper bus is the dominant mass: about **11,300 t nominal**, roughly 3x the 3,504.3 t known engine mass, because the same current density needs 10x the conductor of a 100 kV bus (record: 22.82 t/m vs 2.28 t/m). The bus mass scales directly with route length, which is not of record. This is a computed estimate for Brian's review, not a design change.

Kept separate / not in these totals: ship 151,696 t, ship breeding blanket system 3,208.5 t, shadow-shield layers 2/3 (parametric), static cage.

## 3. Electrical, bus and analytical arc-flash / fault-energy study

| Quantity | Ruled 10 kV | Legacy 100 kV |
|---|---:|---:|
| Bus current at 54.03375 GW | 5,403.375 kA | 540.338 kA |
| Main conductor area at 1.97 A/mm² | 2.743 m² | 0.274 m² |
| I²R loss, 200 m one-way route (400 m loop), 90 °C | 93.6 MW (0.173% of ledger) | 9.36 MW |
| Whole-bus stored energy | 246.27–311.82 MJ (record 246.24–311.86) | 2.46–3.12 MJ at same L |
| Whole-bus fault energy, 1 ms clear | 300.31–365.85 MJ (record 300.27–365.89) | 56.50–57.15 MJ |
| Per-segment event, record model (full feed + stored/20), 1 ms | **66.35–69.63 MJ (record 66.35–69.63, matches)** | 54.16–54.19 MJ |
| Per-segment event, isolated feed (own 270.2 kA share) | 15.02–18.29 MJ | — |
| Ralph Lee open-air incident energy @ 610 mm, whole bus, 1 ms | 311.0 J/cm² (74.3 cal/cm²) | 311.0 J/cm² |
| Ralph Lee @ 610 mm, isolated segment | 15.6 J/cm² (3.7 cal/cm²) | 15.6 J/cm² |
| Ralph Lee 2nd-degree burn distance, whole bus | 4.81 m | 4.81 m |
| Spherical-spread upper bound of whole-bus event energy @ 610 mm | 6,422–7,824 J/cm² | 1,208–1,222 J/cm² |

- Crystal feeder current 96.669 kA; copper Z feed 3,470 kA.
- **IEEE 1584 is not applied:** its empirical model is limited to 106 kA bolted fault (and 15 kV); every 10 kV case here is far above 106 kA, and the legacy 100 kV is also above 15 kV. Ralph Lee theoretical (NFPA 70E Annex D.4.4), E = 2.142e6 x V x I x t / D², is used as the open-air analytical bound. Ralph Lee depends on V x I = P, so it is the same at 10 kV and 100 kV; the 10 kV penalty is conductor mass, I²R loss and stored magnetic energy.
- Clearing-time sweep, whole bus: 1 ms = 300.27–365.89 MJ; 5 ms = 516–582 MJ; 100 ms = 5,649.61–5,715.23 MJ (matches record). Dump tau = L/R = 9.114–11.54 ms (record 9.11–11.54).
- Required protection architecture: ruled N = 20 sealed segmented containment venting outward; 1 ms clearing with solid-state/hybrid DC breakers or fast fuses + pyro-disconnects; ruled resistive dump; per-segment fault-current limiting; segment isolation. Device ratings are vendor items; none is claimed qualified.
- Even the lowest analytical bound (311 J/cm² at 610 mm for a whole-bus fault) is far above the 40 cal/cm² top of ordinary arc-rated PPE, so the bus must be treated as no-approach during operation, with sealed containment and remote operation.
- **Physical arc-flash test: NOT RUN — requires a lab.** Arc behaviour in vacuum/space is untested.

## 4. Pre-fab gate audit under the closed Dec 19 rulings

| Gate | Status | Detail |
|---|---|---|
| GATE_01 ledger residual zero | **ANALYTICALLY CLOSED** | 54.03375 = 34.700 + 19.33375 GW, residual 0; Path A ship carve-out closes at 54.03375 GW |
| GATE_02 radiator sizing | **ANALYTICALLY CLOSED** | 10% allowance: 51,060 m² radiating = 25,530 m² panel; old <10,000 m² rule belonged to the 1% case |
| GATE_03 clearance floor 0.40 m | **ANALYTICALLY CLOSED** | worst gaps 0.499 / 1.025 / 0.429 m |
| GATE_04 TF-002 sensors only | **ANALYTICALLY CLOSED** | SENSORS_ONLY, actuation not permitted |
| GATE_05 strut weld knockdown | **ANALYTICALLY CLOSED** | 1.489x vs 1.39x floor, 20 crystals / 40 bays; brass yield 200 MPa is a paper default, alloy certificate still needed |
| GATE_06 bay alignment | **ANALYTICALLY CLOSED** | 4.0 bays per station |
| GATE_07 negative-energy wall | **OPEN — PHYSICAL SOURCE REQUIRED** | HOLD_SOURCE_OPEN, 37.51 orders short at 30 nm |
| GATE_08 pre-fab engineering & sign-off | **ANALYTICAL PORTION COMPLETE — PHYSICAL SIGN-OFF OPEN** | computed mass closure, fault-energy study and gate re-evaluation done |

GATE_08 items still requiring real hardware, labs or vendors:
1. Full 3D nonlinear FEA mesh sign-off (hollow shells, brass lattice, copper Z former, swashplate).
2. Physical arc-flash / fault lab test of the 10 kV segmented bus.
3. Certified vendor mass and material certificates (including brass alloy yield).
4. Bench qualification tests (crystal cone, facet behaviour, sensors).
5. Human engineering sign-off.

## 5. Verification

- test_eh_gate08.py: **37/37 PASS** (mass sums, record totals, copper Z 1,240.9 t, radiator area, bus record kg/m, stored/fault/per-segment energies, dump tau, clearing sweep, IEEE 1584 range check, gate statuses, governance flags, separation check).
- Existing Event Horizon advanced suite rerun: **73/73 PASS**. Existing test_eh_002g_prefab.py: **3/3 PASS**.
- Originals: SHA-256 of all 251 files in the advanced-test and Q9-cleanup folders compared before/after. All source, report and ruling files are unchanged. Side effect: the existing 73-check runner recompiles four generated C binaries in tests/c_bins_run/ and refreshes __pycache__ files in place; those regenerated build artefacts differ byte-for-byte from the earlier builds (no source change). No new downloads were needed; all ruling inputs were already local.
- 2026-12-21 Linux CI run [50800661448](https://github.com/briand79/Brian-Durgin/actions/runs/50800661448): the combined Gate 07/08 regression step passed, **182 passed, 3 skipped**. Skips are optional checks whose external advanced-test or baseline-checksum files are not staged in the repository. This is simulation/analytical validation, not physical sign-off.

## 6. Files
- eh_gate08_bom_closure.py, eh_gate08_electrical_arcflash.py, eh_gate08_audit.py, test_eh_gate08.py
- gate08_results_2026-12-20.json, test_output.txt, existing_73_suite_rerun.json
- Reproduce: python3 -B test_eh_gate08.py

## Honest status
Computed paper estimates only. Five of the six previously-null BOM masses are engineering estimates pending vendor quotes; the copper Z mass is record-derived. GATE_07 remains open (no negative-energy source). GATE_08 physical sign-off remains open. Manufacturing stays closed.

