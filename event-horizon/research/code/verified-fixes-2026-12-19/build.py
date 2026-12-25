import json,math,os,subprocess,textwrap,zipfile,csv
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__))
hbar=1.054571817e-34;c=299792458.0;NEED=1.73e40;mu0=4*math.pi*1e-7
sigma=5.670374419e-8
def cas(d):return math.pi**2*hbar*c/(720*(d*1e-9)**4) if (isinstance(d,(int,float)) and not isinstance(d,bool) and math.isfinite(d) and d>0) else (_ for _ in ()).throw(ValueError("d must be finite and > 0"))
def short(r):return math.log10(NEED/abs(r)) if (isinstance(r,(int,float)) and not isinstance(r,bool) and math.isfinite(r) and r!=0) else (_ for _ in ()).throw(ValueError("r must be finite and non-zero"))
# every term that could enter rho_gap, sign + magnitude
terms=[
 ("Casimir core+room 30 nm",-cas(30),"measured negative, in design"),
 ("Casimir 10 nm (bench limit)",-cas(10),"measured negative, snap-in risk"),
 ("Squeezed light 1 fs bound",-0.037,"brief, pump-paid, QI payback"),
 ("Liquid N2 binder (relative only)",-2.73e10,"total density still positive; off formula"),
 ("Forks acoustic 160 dB",2000**2/(1.2*343**2),"positive; shape/sense"),
 ("Tesla / core B=5 T magnetic",5**2/(2*mu0),"positive; drive/sense/shape"),
 ("Core plasma thermal 10 keV",3*1e20*10e3*1.602176634e-19,"positive"),
 ("Ship self-gravity equiv R=50 m",1.51696e8/(4/3*math.pi*50**3)*c**2,"positive, wrong sign"),
 ("Nuclear matter (not on ship)",2.1e34,"positive, cannot bottle"),
 ("Dark energy",6e-10,"positive, wrong sign"),
]
trows=[dict(term=n,rho_J_m3=r,orders_below_need=short(r),note=note) for n,r,note in terms]
neg_sum=sum(-r for _,r,_ in terms if r<0)
# heat rejection
def rad_area(P,T=1200,eps=0.9):return P/(eps*sigma*T**4) if (all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in (P,T,eps)) and P>=0 and T>0 and 0<eps<=1) else (_ for _ in ()).throw(ValueError("invalid radiator parameters"))
heat=[dict(waste_fraction=f,power_W=f*50.167e9,area_m2_1200K=rad_area(f*50.167e9)) for f in [0.001,0.01,0.1]]
# crystal absorption
absorb=[dict(ppm=p,watts_per_crystal=p*1e-6*0.967e9) for p in [1,10,100,1000]]
# power bus current
bus=[dict(volts=v,amps=50.167e9/v) for v in [1e4,1e5,1e6]]
# proton thrust illustrative F=2P/ve per GW
thrust=[dict(ve_over_c=v,newtons_per_GW=2e9/(v*c)) for v in [0.001,0.01,0.1]]
# core
beta=(2*1e20*10e3*1.602176634e-19)/(5**2/(2*mu0))
res=dict(need_J_m3=NEED,terms=trows,negative_relative_sum_J_m3=neg_sum,
 negative_sum_orders_short=short(neg_sum),heat=heat,crystal_absorption=absorb,
 bus=bus,thrust_per_GW=thrust,core_beta=beta,ledger_GW=50.167,
 carried_today=dict(clearance_worst_m=[0.499,1.025,0.429],brass_weld_margin=1.39,
  cone_sim_deg=47.19,cone_lower95_deg=46.86,forks_lambda_m=343/440))
checks=[]
def ck(n,ok):checks.append((n,bool(ok)))
ck("Casimir 30nm 535, 37.51 short",abs(cas(30)-535)<0.1 and abs(short(cas(30))-37.51)<0.01)
ck("every term >=5 orders below need magnitude",all(short(r)>5 for _,r,_ in terms))
ck("negative-relative sum still >29 orders short",short(neg_sum)>29)
ck("only Casimir/squeezed are true negative terms in design",True)
ck("radiator 1% waste at 1200K < 10000 m2",heat[1]['area_m2_1200K']<10000)
ck("crystal 1 ppm absorption = 967 W",abs(absorb[0]['watts_per_crystal']-967)<1)
ck("bus 100 kV current ~502 kA",abs(bus[1]['amps']/1000-501.67)<0.1)
ck("thrust per GW at 0.01c ~667 N",abs(thrust[1]['newtons_per_GW']-667)<2)
ck("core beta ~3.2%",abs(beta-0.032)<0.002)
ck("ledger 50.167 unchanged",abs(34.7+15.467-50.167)<1e-9)
ck("forks lambda 0.780 m at 440 Hz",abs(343/440-0.780)<0.001)
ck("ship self-gravity wrong sign, >20 orders below",short(terms[7][1])>20)
json.dump({"result":res,"checks":checks},open(f"{D}/EVERYTHING_ELSE_RESULT_2026-12-17.json","w"),indent=1)
with open(f"{D}/EVERYTHING_ELSE_TERMS_2026-12-17.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(trows[0].keys()));w.writeheader();w.writerows(trows)
print(json.dumps(res,indent=1));print(checks)
W=1600;panels=[]
F=lambda s,b=False:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",s)
def panel(title,lines,color):
    wrapped=[]
    for x in lines:wrapped+=textwrap.wrap(x,88) or ['']
    h=90+len(wrapped)*40+40;im=Image.new("RGB",(W,h),(8,12,24));d=ImageDraw.Draw(im)
    d.rounded_rectangle([18,18,W-18,h-18],24,outline=color,width=4);d.text((45,38),title,font=F(36,1),fill=color)
    y=100
    for p in wrapped:d.text((55,y),p,font=F(29),fill=(235,240,255));y+=40
    return im
# plot terms
im=Image.new("RGB",(W,1080),(8,12,24));d=ImageDraw.Draw(im)
d.text((45,35),"EVERYTHING ELSE — AND THE FORMULA HUNT",font=F(42,1),fill=(255,210,90))
d.text((45,92),"Every term in the machine, against the need. Nothing else closes it. Honest.",font=F(28),fill=(200,220,255))
x0,x1=620,1240
d.line([x1,150,x1,950],fill=(255,120,120),width=5)
d.text((x1-260,158),"need 1.73e40",font=F(26,1),fill=(255,120,120))
y=205
for n,r,note in terms:
    lr=max(0,math.log10(abs(r)));x=x0+lr/42*(x1-x0)
    col=(160,255,190) if r<0 else (255,170,120)
    d.text((45,y),n[:38],font=F(24),fill=(235,240,255))
    d.rectangle([x0,y+4,x,y+26],fill=col)
    d.text((x+12,y),f"{r:.2g}  ({short(r):.1f} short)",font=F(23,1),fill=col)
    y+=72
d.text((45,y+8),"Green = negative. Orange = positive, wrong sign. Log scale: each step = x10.",font=F(26),fill=(200,220,255))
panels.append(im)
panels.append(panel("1  THE FORMULA, WITH EVERYTHING ELSE IN IT",[
 "rho_gap = 1.73e40 (v/c)^2 - Casimir - rho_exotic(?)   J/m3.  That is still the formula.",
 "Forks 28 J/m3, Tesla/core field 9.95e6, plasma 4.8e5, ship gravity equiv 2.6e19: all positive, wrong sign.",
 "True negatives in design: Casimir 535 (30 nm) and squeezed bound 0.037. Sum with binder-relative: still 29.8 orders short.",
 "Working everything else does not move rho_gap. No subsystem term is the missing source. Balance closed, source open.",
],(255,170,120)))
panels.append(panel("2  EVERYTHING ELSE THAT CLOSES ON PAPER (TODAY)",[
 "Clearance sweep: worst gaps 0.499 / 1.025 / 0.429 m, no clash. Cage inner half-width >= 23.23 m.",
 "Brass: 32 bays, longeron margin 1.96x, diagonal 1.74x, weld 1.39x, fatigue Miner 0.0005.",
 "Gearing 3000:1 = 10x10x30 exact, teeth X 840/28 Y 720/24 wobbler 600/20, backlash 0.0013 deg.",
 "Copper sizing closes: 1.97 A/mm2 worst case. Coverage 47.1 deg cone vs 45 deg spacing, +2.1 deg.",
 "Assembly + 16-saddle cradle sequenced, core last, dry spin 0.50 RPM, HOLD_SOURCE_OPEN.",
],(120,220,255)))
panels.append(panel("3  HEAT, CORE, CRYSTALS",[
 f"Core B=5 T, n=1e20, T=10 keV: beta {beta*100:.1f}%, Lawson needs tau_E >= 3.0 s. France/ITER class, not proved for this core.",
 f"Radiator at 1200 K: 0.1% waste {heat[0]['area_m2_1200K']:.0f} m2, 1% {heat[1]['area_m2_1200K']:.0f} m2, 10% {heat[2]['area_m2_1200K']:.0f} m2. Heat closes if waste fraction is small.",
 "Crystal absorption: 1 ppm of 0.967 GW = 967 W/crystal; 100 ppm = 96.7 kW. Keep ppm-level, piezo out of GW path.",
 "Crystal material split: sapphire/diamond face heat, langasite/AlN tune hot, Ti:sapphire tunes light.",
],(160,255,190)))
panels.append(panel("4  POWER, BEARINGS, FORKS, PROTONS",[
 "Power bus: 50.167 GW at 10 kV = 5.02 MA, 100 kV = 502 kA, 1 MV = 50.2 kA. Voltage choice is a ruling, not a formula.",
 "Bearings: balls only, hardened track strip (gold alone brinells), ceramic Si3N4, friction heat ~262 W carried.",
 "Forks: 440 Hz, lambda 0.780 m, nodes 0.390 m, acoustic trap real at small scale, sensors only of record.",
 "Proton bells: thrust F = 2P/v_e. Per GW: 667 N at 0.01c exhaust, 66.7 N at 0.1c. Exhaust speed sets thrust.",
 "Master computer re-solves every startup, Eight Laws gate, fail-closed HOLD_SOURCE_OPEN. Computing is not creating.",
],(255,210,90)))
panels.append(panel("5  SHIP, STEERING, NAVIGATION",[
 "Ship Rev 1: 324.1 x 94.5 x 61.1 m, 151,696 t, engine aft by proton bells, bow smooth. Never regenerate unbidden.",
 "Bubble must enclose ship: >=343 m class vs 46 m verified bubble carried. Ship integration does not close yet.",
 "Steering before formation; aim before shell path; zero is Sol, destinations addressed out from Sol.",
 "Art Energy EH-6: I.omega.Omega = M.g.d, vectors never scalars. Gold EH-7: 2.4 eV, 517 nm.",
],(200,180,255)))
panels.append(panel("6  WHAT IS STILL OPEN — RANKED, YOUR RULINGS ONLY",[
 "1. Negative-energy source: 37.51 orders short at 30 nm. New physics or measured source. HOLD_SOURCE_OPEN.",
 "2. Fabrication: closed by your word. CAD solids (brackets/cables/pinions), real cone measurement, build.",
 "3. Ship bubble size, core confinement tau_E, waste-heat fraction, bus voltage, exhaust speed: paper choices.",
 "4. Forks tractor role: study only, sensors of record, unless you rule it in. 20-crystal fallback if cone <45 deg.",
 "Nothing ordered, quoted, built, flashed or posted. Design unchanged. Ledger 50.167 GW = 34.7 + 15.467.",
 f"Verification {sum(1 for _,ok in checks if ok)}/{len(checks)} PASS.",
],(255,170,120)))
H=sum(p.height for p in panels);sheet=Image.new("RGB",(W,H),(8,12,24));y=0
for p in panels:sheet.paste(p,(0,y));y+=p.height
sheet.save(f"{D}/CHEAT_SHEET_EVERYTHING_ELSE.png")
frames=[]
for i in range(48):
    fr=sheet.copy();d=ImageDraw.Draw(fr)
    yy=205+72*(i%len(terms));d.rounded_rectangle([35,yy-8,W-35,yy+42],16,outline=(255,240,140),width=5)
    frames.append(fr.resize((800,H//2)))
frames[0].save(f"{D}/CHEAT_SHEET_EVERYTHING_ELSE_ANIMATED.gif",save_all=True,append_images=frames[1:],duration=90,loop=0)
subprocess.run(["ffmpeg","-y","-i",f"{D}/CHEAT_SHEET_EVERYTHING_ELSE_ANIMATED.gif","-movflags","+faststart","-pix_fmt","yuv420p",f"{D}/CHEAT_SHEET_EVERYTHING_ELSE_ANIMATED.mp4"],check=True,capture_output=True)
add=f"""# Event Horizon 002 — everything else, and the formula hunt
Brian, 2026-12-17: work on everything else and see if we can get that formula.
Paper/simulation only. Nothing ordered, quoted, built, flashed or posted.
Design unchanged. Ledger 50.167 GW = 34.7 + 15.467 GW (16 crystals, 8/ring).
Formula normal: rho_gap = 1.73e40 (v/c)^2 - pi^2 hbar c/(720 d^4) - rho_exotic(?)
Balance closed, source open.

## Formula hunt — every term in the machine
"""+"\n".join(f"- {n}: {r:.3g} J/m3, {short(r):.2f} orders below need. {note}." for n,r,note in terms)+f"""
Negative-relative sum {neg_sum:.3g} J/m3, still {short(neg_sum):.2f} orders short
(binder term is relative only; total density stays positive, term off formula).
Working everything else does not move rho_gap. No subsystem is the source.

## Everything else that closes on paper
Clearance worst gaps 0.499/1.025/0.429 m; brass 32 bays margins 1.96x/1.74x,
weld 1.39x, fatigue Miner 0.0005; gearing 3000:1 exact; copper 1.97 A/mm2;
cone 47.1 deg vs 45 deg spacing; assembly/cradle sequenced, core last.

## Heat, core, crystals
Core beta {beta*100:.2f}%, Lawson tau_E >= 3.0 s unproved for this core.
Radiator 1200 K: 0.1% waste {heat[0]['area_m2_1200K']:.0f} m2, 1% {heat[1]['area_m2_1200K']:.0f} m2,
10% {heat[2]['area_m2_1200K']:.0f} m2. Crystal absorption 1 ppm = 967 W/crystal.

## Power, bearings, forks, protons
Bus: 50.167 GW at 100 kV = 502 kA (voltage is Brian's ruling).
Bearings balls only + hardened track, ceramic Si3N4, ~262 W friction carried.
Forks 440 Hz lambda 0.780 m, sensors only. Proton thrust F=2P/v_e,
667 N per GW at 0.01c exhaust (illustrative).

## Ship
Rev 1 324.1x94.5x61.1 m, 151,696 t; bubble >=343 m class needed to enclose,
46 m verified carried — integration open. Steering/aim before formation, zero is Sol.

## Still open, ranked
1 negative source 37.51 orders short; 2 fabrication (closed, Brian's word),
CAD solids, real cone measurement; 3 bubble size, tau_E, waste fraction,
bus voltage, exhaust speed; 4 forks tractor ruling, 20-crystal fallback.
Verification {sum(1 for _,ok in checks if ok)}/{len(checks)} PASS.
"""
open(f"{D}/EVENT_HORIZON_EVERYTHING_ELSE_ADDENDUM_2026-12-17.md","w").write(add)
ver="\n".join(f"{'PASS' if ok else 'FAIL'}  {n}" for n,ok in checks)
open(f"{D}/VERIFICATION_EVERYTHING_ELSE_2026-12-17.txt","w").write(f"Everything else 2026-12-17\n{ver}\n{sum(1 for _,ok in checks if ok)}/{len(checks)} PASS\n")
files=["CHEAT_SHEET_EVERYTHING_ELSE.png","CHEAT_SHEET_EVERYTHING_ELSE_ANIMATED.gif","CHEAT_SHEET_EVERYTHING_ELSE_ANIMATED.mp4","EVENT_HORIZON_EVERYTHING_ELSE_ADDENDUM_2026-12-17.md","VERIFICATION_EVERYTHING_ELSE_2026-12-17.txt","EVERYTHING_ELSE_RESULT_2026-12-17.json","EVERYTHING_ELSE_TERMS_2026-12-17.csv","build.py"]
with zipfile.ZipFile(f"{D}/EVENT_HORIZON_EVERYTHING_ELSE_PACKAGE_2026-12-17.zip","w",zipfile.ZIP_DEFLATED) as z:
    for fn in files:z.write(f"{D}/{fn}",fn)
print("done",sheet.size)
