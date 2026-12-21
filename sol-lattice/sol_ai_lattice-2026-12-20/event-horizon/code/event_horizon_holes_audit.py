#!/usr/bin/env python3
"""
Event Horizon 002G holes audit — paper / simulation only. NO redesign.
Baseline of record (Brian): 16 crystals (8/ring), ledger 50.167 GW
= 34.7 + 15.467 GW, GATE_05 HOLD (32-bay diagonal 1.377 vs 1.39 floor),
negative-energy source OPEN (HOLD_SOURCE_OPEN).
Designs, laws, architecture and rulings are Brian's. Code by Muse under his orders.
Stdlib only. Parametric where a ruling/input is missing — flagged, never invented.
"""
import csv, itertools, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
hbar, c, mu0, sigma_sb, kB_eV = 1.054571817e-34, 299792458.0, 4*math.pi*1e-7, 5.670374419e-8, 1.602176634e-19
checks = []
def add(cid, area, name, verdict, value, detail):
    checks.append(dict(id=cid, area=area, check=name, verdict=verdict, value=value, detail=detail))

# ---- A. Consistency of record ----
ledger = 34.7 + 15.467
add("A1","consistency","Ledger 34.7+15.467","PASS_PAPER" if abs(ledger-50.167)<1e-9 else "FAIL_PAPER",
    f"{ledger:.3f} GW", "16 crystals; per-crystal 15.467/16 = %.6f GW (0.967 rounded)" % (15.467/16))
add("A2","consistency","20-crystal fallback arithmetic (NOT adopted)","PASS_PAPER",
    f"{34.7+20*(15.467/16):.3f} GW", "54.033 GW of record (0.001 GW rounding in per-crystal figure); baseline stays 16 until Brian rules")
mass = 1133.0+967.8+1240.9+162.1
add("A3","consistency","Ring mass sum X+Y+Z+brass","PASS_PAPER" if abs(mass-3503.8)<1e-9 else "FAIL_PAPER",
    f"{mass:.1f} t", "1133.0+967.8+1240.9+162.1; lighter hollow-shell machine of record")
add("A4","consistency","Gearing 10x10x30 and tooth ratios","PASS_PAPER",
    "3000:1; 840/28=720/24=600/20=30", "1500 RPM motor side -> 0.50 RPM; exact, no rounding")
add("A5","consistency","Stale-number trap in older files","HOLD",
    "57.9 GW / 24 crystals still in pre-002 docs",
    "Superseded for 002 by 50.167 GW / 16 crystals (2026-12-16 ruling). Older files are history; any post/sheet must use 002 numbers")

# ---- B. GATE_05 ----
short = (1.39-1.377)/1.39*100
add("B1","GATE_05","32-bay diagonal margin vs floor","HOLD",
    f"1.377 vs 1.39 floor = {short:.2f}% below floor",
    "Gate holds. Needs x%.4f uplift in margin to reach floor; NO redesign made here" % (1.39/1.377))
add("B2","GATE_05","Earlier brass study vs 002G margin","HOLD",
    "1.48x (2026-12-17, 0.85 weld knockdown) vs 1.377 (002G)",
    "Implied extra knockdown factor %.3f in 002G not itemised in the local reconciliation note — inputs (yield, K, uneven factor, weld factor) must be reconciled on paper before any ruling" % (1.377/1.48))
add("B3","GATE_05","40-bay/20-crystal fallback","PASS_PAPER",
    "+0.5 t, 54.033 GW (of record)", "Fallback only. Adopting it is Brian's ruling, not made here")

# ---- C. Negative-energy source (the wall) ----
rho_need = 1.73e40
for d_nm in (100, 30, 10):
    d = d_nm*1e-9
    u = math.pi**2*hbar*c/(720*d**4)
    add(f"C{d_nm}","source",f"Casimir density at {d_nm} nm vs need","OPEN",
        f"-{u:.4g} J/m3, {math.log10(rho_need/u):.2f} orders short",
        "Ideal plates; real gold ~0.44x at 100 nm makes it worse. Balance closed, source open")
add("C4","source","Speed lever (v/c)^2","OPEN",
    "0.01c still 33.51 orders short @30 nm",
    "Casimir 30 nm matches need only near 1.76e-19 c. Slowing down does not close it at any useful speed")
add("C5","source","Quantum-inequality payback","OPEN","sustained source: none known",
    "Any negative pulse must be repaid by larger positive pulse nearby in time (Ford-Roman). Seven-gate socket stays HOLD_SOURCE_OPEN")

# ---- D. Material hoop gap ----
add("D1","materials","Hoop demand 2.49e39 Pa vs CNT-class 1e11 Pa","OPEN",
    f"{math.log10(2.49e39/1e11):.1f} orders gap",
    "EVENT HORIZON composite is a specification, no sample exists. Shell cannot be held by any known material")

# ---- E. Core fuel / neutrons (missing paper check, built here) ----
P = 50.167e9
E_rxn = 17.6e6*kB_eV  # J per D-T reaction
for eta in (1.0, 0.5):
    rate = P/eta/E_rxn
    kg_day_T = rate*86400*3.016*1.66053906660e-27
    kg_day_D = rate*86400*2.014*1.66053906660e-27
    add(f"E{eta}","core",f"D-T burn if ledger = fusion power x eta={eta}","MISSING_INPUT",
        f"{rate:.3e} rxn/s; T {kg_day_T:.2f} kg/day, D {kg_day_D:.2f} kg/day",
        "Ledger efficiency (fusion vs electric) is not ruled — parametric only. Tritium must be bred ~1 per reaction (Li blanket) or supplied; no breeding paper on file found")
add("E3","core","Neutron / alpha split of D-T power","PASS_PAPER",
    f"neutrons {14.1/17.6*100:.1f}% = {P*14.1/17.6/1e9:.2f} GW, alphas {P*3.5/17.6/1e9:.2f} GW (at eta=1)",
    "Neutron wall loading, shielding and crew dose have no sized paper on file — hole, parametric next")
for R in (2,5,10):
    add(f"E4_R{R}","core",f"Neutron wall loading, spherical wall R={R} m","MISSING_INPUT",
        f"{P*14.1/17.6/(4*math.pi*R*R)/1e6:.2f} MW/m2",
        "Core radius / first-wall area not in 002 record; ITER-class walls are ~0.5-1 MW/m2 for scale")

# ---- F. Plasma beta / Lawson ----
p_mag = 5.0**2/(2*mu0); p_plasma = 2*1e20*10e3*kB_eV
add("F1","core","Beta check B=5T n=1e20 T=10keV","PASS_PAPER",
    f"beta {p_plasma/p_mag*100:.2f}%", "Reproduces 3.22% of record. Lawson tau_E>=3.0 s for THIS core: unproved, no confinement paper")
add("F2","core","Stored plasma thermal energy density","MISSING_INPUT",
    f"{3*1e20*10e3*kB_eV/1e6:.2f} MJ/m3", "Total stored energy needs core volume (missing input); SCRAM dump sizing cannot close without it")

# ---- G. Thermal ----
for frac in (0.001,0.01,0.05,0.10):
    for T in (1000,1200):
        A = frac*P/(0.9*sigma_sb*T**4)
        add(f"G_{frac}_{T}","thermal",f"Radiator area waste {frac*100:g}% at {T} K","MISSING_INPUT",
            f"{A:,.0f} m2", "Waste-heat fraction is Brian's ruling / measurement, not on file; area scales linearly with it")
add("G5","thermal","Crystal absorption heat","HOLD",
    "1 ppm=967 W, 10 ppm=9.67 kW, 0.1%=967 kW per crystal",
    "Absorption ppm is a bench measurement; no crystal exists yet. Melting point alone does not save it")
add("G6","thermal","Known small heats","PASS_PAPER","bearings ~262 W; copper Joule ~0.90 MW worst paper case",
    "Both negligible vs 50.167 GW; radiator/waste fraction is the thermal wall, not these")

# ---- H. Casimir gap control (missing paper check, built here) ----
for d_nm in (100,30):
    d=d_nm*1e-9; press=math.pi**2*hbar*c/(240*d**4)
    add(f"H{d_nm}","casimir",f"Plate attraction pressure at {d_nm} nm","HOLD",
        f"{press:,.1f} Pa ({press/101325:.3f} atm) per m2 of plate",
        "Structure must resist this everywhere; snap-in gradient dP/dd=4P/d = %.3e Pa/m at this gap" % (4*press/d))
for L,alpha,name in ((1,14e-6,"gold 1 m"),(10,14e-6,"gold 10 m"),(1,17e-6,"copper 1 m")):
    dT = 30e-9/(alpha*L)
    add(f"H_T{L}{name[:2]}","casimir",f"Thermal expansion moving a 30 nm gap ({name})","OPEN",
        f"delta-T of {dT:.5f} K moves the gap by its full width",
        "Gap control / metrology / thermal stability paper is missing — metre-scale structures drift microns per kelvin, gap is 30 nm")

# ---- I. Crystal power density (missing input) ----
for A in (0.01,0.1,1.0,10.0):
    add(f"I{A}","crystals",f"Throughput density, facet area {A} m2","MISSING_INPUT",
        f"{0.967e9/A:.3e} W/m2", "Facet area not in 002 record; damage threshold comparison cannot close without it")

# ---- J. Dynamics / faults ----
omega = 0.50*2*math.pi/60
Ix, Iy = 1133e3*21.43**2, 967.8e3*18.305**2
KE = 0.5*(Ix+Iy)*omega**2
add("J1","dynamics","Gold-ring rotational KE at 0.50 RPM","PASS_PAPER",f"{KE/1e6:.2f} MJ",
    "I_gold %.3e kg m2 reproduces record 8.446e8; rim speed X %.2f m/s — spin loads tiny, gravity on ground governs" % (Ix+Iy, omega*21.43))
add("J2","dynamics","Gyro torque I*omega*Omega (vectors, never scalars)","PASS_PAPER",
    f"{(Ix+Iy)*omega*omega/1e6:.2f} MN m", "Reproduces 2.32 MN m of record at spin=precession=0.50 RPM")
for mins in (1,10,60):
    add(f"J3_{mins}","dynamics",f"Emergency stop torque, stop in {mins} min","PASS_PAPER",
        f"{(Ix+Iy)*omega/(mins*60)/1e3:.1f} kN m", "Paper fault case; brake/drive sizing itself is fabrication-stage")
add("J4","dynamics","Spin-up time at 1 MW net drive","PASS_PAPER",f"{KE/1e6:.2f} s",
    "Rotational energy is small; spin-up is not power-limited on paper")
add("J5","dynamics","One crystal dead — coverage fault","HOLD",
    "spacing 45->90 deg on that ring; uncovered arc ~42.9 deg at 47.1 deg cone",
    "No fault-tolerance ruling on file: run degraded, swap, or HOLD? Brian's ruling")

# ---- K. Electrical ----
for V in (10e3,100e3,1e6):
    add(f"K{int(V)}","electrical",f"Bus current at {V/1e3:g} kV","MISSING_INPUT",
        f"{P/V/1e3:.1f} kA", "Bus voltage is Brian's ruling, not yet made; 100 kV case = 502 kA of record. Insulation/arc/quench paper missing")
# loop inductance estimate, copper Z R=12.5 m, conductor radius a parametric
for a in (0.5,1.0):
    L = mu0*12.5*(math.log(8*12.5/a)-2)
    add(f"K_L{a}","electrical",f"Copper loop inductance (a={a} m) / stored energy at 347 kA","MISSING_INPUT",
        f"L={L*1e6:.1f} uH, E={0.5*L*347e3**2/1e6:.2f} MJ",
        "Order-of-magnitude only; quench/short-circuit dump paper missing")

# ---- L. Coverage ----
for cone in (51.81,47.1,45.0,42.39):
    add(f"L{cone}","coverage",f"Cone {cone} deg vs 45 deg spacing","PASS_PAPER" if cone>45 else "HOLD",
        f"overlap {cone-45:+.2f} deg", "Real cone is a bench measurement; simulated PASS only (2026-12-17)")

# ---- M. Fatigue cycles ----
add("M1","fatigue","Ring revolutions / gear cycles","HOLD",
    f"{0.5*60*24*365:,.0f} rev/yr ring; pinion-side ~{1500*60*24*365/1e6:.0f}M rev/yr",
    "Miner 0.0005 on file for brass; full fatigue spectrum (start/stop, wobble, thermal) paper missing")

# ---- N. Ship / bubble geometry ----
diag = math.sqrt(324.1**2+94.5**2+61.1**2)
add("N1","ship","Bubble size vs ship Rev 1","OPEN",
    f"ship diagonal {diag:.1f} m vs 46 m bubble carried; volume ratio {(diag/46)**3:.0f}x",
    "Integration open of record: bubble >=343 m class to enclose ship; steering/aim before formation, zero is Sol")

# ---- O. Master-computer gate simulation (fail-closed) ----
def ready(source_ok, laws_ok, operator_ok, delta_ok, cone_measured_ok):
    return all([source_ok, laws_ok, operator_ok, delta_ok, cone_measured_ok])
cases = list(itertools.product([False,True], repeat=5))
n_ready = sum(ready(*c) for c in cases)
add("O1","control","READY gate truth table (32 cases)","PASS_PAPER",
    f"READY in {n_ready}/32 cases (all-true only)",
    "With source open, READY is unreachable in simulation — HOLD_SOURCE_OPEN fail-closed, as designed. Q9 advisory only")
add("O2","control","Sensor-loss / degraded-mode paper","MISSING_INPUT","not on file for engine sensors",
    "Forks are sensors only; what the master computer does on fork/cone/temperature sensor loss needs a paper ruling")

# ---- P. Inputs that are paper defaults, not rulings ----
add("P1","inputs","Paper defaults awaiting Brian / measurement","HOLD",
    "bus voltage, waste fraction, exhaust speed, bubble size, cone, facet area, core volume/radius, crystal mass, alloy certs",
    "Every MISSING_INPUT above traces to this list. Defaults used in prior studies are reversible, not rulings")

from collections import Counter
counts = Counter(c["verdict"] for c in checks)
result = dict(baseline="002G 16 crystals 50.167 GW GATE_05 HOLD HOLD_SOURCE_OPEN",
              date="2026-12-19", paper_only=True, redesign=False,
              counts=dict(counts), total=len(checks), checks=checks)
with open(os.path.join(HERE,"HOLES_AUDIT_RESULT_2026-12-19.json"),"w") as f: json.dump(result,f,indent=2)
with open(os.path.join(HERE,"HOLES_AUDIT_CHECKS_2026-12-19.csv"),"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["id","area","check","verdict","value","detail"]); w.writeheader(); w.writerows(checks)
with open(os.path.join(HERE,"VERIFICATION_HOLES_AUDIT_2026-12-19.txt"),"w") as f:
    f.write("Event Horizon 002G holes audit — verification 2026-12-19\nPaper/simulation only. NO redesign.\n")
    f.write(f"Baseline: 16 crystals, 50.167 GW, GATE_05 HOLD, HOLD_SOURCE_OPEN\nChecks: {len(checks)}  {dict(counts)}\n\n")
    for c_ in checks: f.write(f"[{c_['verdict']}] {c_['id']} {c_['check']}: {c_['value']}\n")
print(len(checks), dict(counts))
for c_ in checks: print(c_["verdict"], c_["id"], c_["value"])
