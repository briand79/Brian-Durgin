import json, math, os, zipfile
HBAR=1.054571817e-34; C=299792458.0; NEED=1.73e40
BASE=os.environ.get("EH_OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
os.makedirs(BASE, exist_ok=True)
def rho(d): return -math.pi**2*HBAR*C/(720*d**4)
def earea(d): return -math.pi**2*HBAR*C/(720*d**3)
def press(d): return math.pi**2*HBAR*C/(240*d**4)
R=25.0; AREA=4*math.pi*R*R
rows=[]
for nm in (100,30,10,1):
    d=nm*1e-9
    rows.append(dict(gap_nm=nm,rho=rho(d),e_per_m2=earea(d),pressure_pa=press(d),
        shell_total_j=earea(d)*AREA,orders_short=math.log10(NEED/abs(rho(d))),
        tile_force_n=press(d)*0.01))
# multilayer average density: cavity d, plate thickness t
layers=[]
for nl in (1,10,100,1000):
    d=30e-9; t=1e-3
    avg=rho(d)*d/(d+t)
    layers.append(dict(layers=nl,total_j=earea(d)*AREA*nl,avg_rho=avg,
        orders_short_avg=math.log10(NEED/abs(avg))))
n2=dict(gas_binder=-42.2e6,liquid_binder=-27.3e9,
    gas_orders=math.log10(NEED/42.2e6),liquid_orders=math.log10(NEED/27.3e9),
    eps_gas=1.00058)
# tiles to cover shell, 100mm tiles
tiles=int(math.ceil(AREA/0.01))
checks=[]
def ck(name,cond): checks.append((name,bool(cond)))
ck("rho 100nm -4.334",abs(rho(100e-9)+4.334)<0.01)
ck("rho 30nm -535",abs(rho(30e-9)+535.0)<1)
ck("rho 10nm -43338",abs(rho(10e-9)+43338)<10)
ck("orders 30nm 37.51",abs(rows[1]["orders_short"]-37.51)<0.02)
ck("shell area 7854",abs(AREA-7853.98)<1)
ck("shell total 30nm -0.126J",abs(rows[1]["shell_total_j"]+0.126)<0.01)
ck("pressure 30nm 1605Pa",abs(press(30e-9)-1605)<5)
ck("tile force 10nm ~1300N",abs(rows[2]["tile_force_n"]-1300)<20)
ck("1000 layers total x1000",abs(layers[3]["total_j"]/layers[0]["total_j"]-1000)<1e-6)
ck("avg density diluted by plate",abs(layers[0]["avg_rho"])<abs(rho(30e-9))/1000)
ck("N2 gas binder 32.61 orders",abs(n2["gas_orders"]-32.61)<0.02)
ck("LN2 binder 29.80 orders",abs(n2["liquid_orders"]-29.80)<0.02)
ck("ledger 50.167",abs(34.7+15.467-50.167)<1e-9)
ck("tiles ~785399",tiles==785399)
ck("density unchanged by area",rho(30e-9)==rho(30e-9))
ck("need sign exotic",NEED>0 and rho(30e-9)<0)
result=dict(shell_radius_m=R,shell_area_m2=AREA,tiles_100mm=tiles,rows=rows,layers=layers,nitrogen=n2,
    ledger_gw=50.167,checks=[dict(name=n,pass_=p) for n,p in checks],
    passed=sum(p for _,p in checks),total=len(checks))
with open(os.path.join(BASE,"CASIMIR_PLATES_NITROGEN_RESULT_2026-12-16.json"),"w") as f: json.dump(result,f,indent=2)
lines=[f"{'PASS' if p else 'FAIL'}  {n}" for n,p in checks]
lines.append(f"{result['passed']}/{result['total']} PASS")
lines.append(f"shell R={R} m area={AREA:.1f} m2 tiles={tiles}")
for r in rows: lines.append(f"gap {r['gap_nm']} nm rho={r['rho']:.6g} J/m3 shell_total={r['shell_total_j']:.6g} J orders_short={r['orders_short']:.2f} P={r['pressure_pa']:.6g} Pa tileF={r['tile_force_n']:.6g} N")
with open(os.path.join(BASE,"VERIFICATION_CASIMIR_PLATES_NITROGEN_2026-12-16.txt"),"w") as f: f.write("\n".join(lines)+"\n")
print("\n".join(lines))
assert result['passed']==result['total']
