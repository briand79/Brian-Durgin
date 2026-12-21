import itertools, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lattice" / "code" / "grok_audit_fixes_2026_12_18"))
sys.path.insert(0, str(ROOT / "q9" / "code"))
from grok_audit_fixes import gate, quorum_ok, LedgerGuard, law1_plant_harm, gyroscope_balance_exact
from quantum_nine_prime import q9_coupling, q9_probability, h9

neg = 0
pos = 0
def expect(cond):
    global neg, pos
    assert cond
    pos += 1
def reject(cond):
    global neg
    assert cond
    neg += 1

for bits in itertools.product([0,1], repeat=9):
    ok, why = gate(10, list(bits))
    if any(bits):
        reject(not ok)
    else:
        expect(ok)
for act in [0,256,257,1000,-1]:
    reject(not gate(act,[0]*9)[0])
for act in range(1,256):
    expect(gate(act,[0]*9)[0])
reject(not gate(10,[0]*9,effects_auth=False)[0])
reject(not gate(10,[0]*9,sig_ok=False)[0])
reject(not gate(10,[0]*9,law5_viol=True)[0])
reject(not gate(10,[0]*9,law7_hash_ok=False)[0])
expect(gate(10,[0]*9,law7_hash_ok=False,law7_patch=True,quorum=True,test_ok=True,law7_not_weaker=True,congress_auth=True)[0])
reject(not gate(10,[0]*9,law7_hash_ok=False,law7_patch=True,quorum=True,test_ok=False,law7_not_weaker=True,congress_auth=True)[0])
reject(not law1_plant_harm(True,True,False))
expect(law1_plant_harm(True,True,True))

passes = [v for v in itertools.product([0,1],repeat=11) if quorum_ok(list(v))]
print("quorum_pass", len(passes), "of 2048")
assert 0 < len(passes) < 562
for v in passes:
    expect(sum(v)>=7)

led = LedgerGuard(capacity=3, rate=2)
for _ in range(1000):
    reject(not led.submit(False)[0])
assert led.used == 0
expect(led.submit(True)[0]); expect(led.submit(True)[0])
reject(not led.submit(True)[0])
led.tick(); expect(led.submit(True)[0])
led.tick(); reject(not led.submit(True)[0])

w=0.50*2*math.pi/60
g = gyroscope_balance_exact(1.0, [w*math.sin(math.radians(15)),0,w*math.cos(math.radians(15))], [0,0,w])
print(g)
assert g["unit"]=="N*m" and 0<g["exact_torque_nm"]<g["approx_torque_nm"]

for args in [(1000,1,0,1,0,0),(1000,1,1,1,-1,0),(1000,-1,1,1,0,0),(float("nan"),1,1,1,0,0),(1000,1,1,1,0,float("inf"))]:
    try:
        q9_coupling(*args); raise AssertionError(args)
    except ValueError:
        neg += 1
try:
    q9_coupling(1000,1,1,1,0,0,tau=0); raise AssertionError("tau")
except ValueError:
    neg += 1
try:
    q9_probability(1000,0,1,-1,0,math.pi); raise AssertionError("prob")
except ValueError:
    neg += 1
expect(math.isfinite(q9_coupling(1000,1,1,0.1,1,0)))
expect(h9([1]+[0]*8)[0] < 0)
print("negative_rejected",neg,"positive_accepted",pos,"failures []")
