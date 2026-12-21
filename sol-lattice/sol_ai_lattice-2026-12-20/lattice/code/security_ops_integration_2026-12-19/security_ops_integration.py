#!/usr/bin/env python3
"""Plane Omega Prime — SOC 2 / security-ops / integration simulation.
Brian Durgin design/rulings; code by Muse under his orders, open source under his name.
PAPER/SIMULATION ONLY. NOT SOC 2 compliant/certified/audited. Simulated records are
NOT audit evidence. Envelope MAC here is a simulation stand-in, NOT ML-DSA-87/AES-256-GCM
(real verify code exists separately in C). Keys USER_SUPPLY, hardware-born only; none here.
"""
import hashlib, hmac, json, time
from dataclasses import dataclass, field

BANDS=[("Command",1,15,8),("Monitoring",16,95,16),("Intervention",96,165,96),
       ("Restoration",166,215,168),("Protection",216,245,216),("Science",246,255,246)]
QUORUM=7; TTL=300
def band_of(act):
    if act==0: return ("Sol",0,0,None)      # never routable
    if act==256: return ("ZeroLoopback",256,256,None)
    for n,lo,hi,v in BANDS:
        if lo<=act<=hi: return (n,lo,hi,v)
    raise ValueError(f"act out of range: {act}")
def sha(x): return hashlib.sha3_512(x if isinstance(x,bytes) else x.encode()).hexdigest()

# --- Eight Laws gate (order matters: 0,1,2,4,5,6,7,8, Law 3 last) ---
LAW_ORDER=[0,1,2,4,5,6,7,8,3]
def eight_laws(flags):
    """flags: dict law->True if violated. Returns (allow, first_violated_or_None)."""
    for law in LAW_ORDER:
        if flags.get(law): return (False,law)
    return (True,None)

# --- Hash-chained audit log (CC4/CC7 monitoring evidence shape, simulated) ---
class AuditLog:
    def __init__(self): self.rows=[]; self.head="0"*128
    def append(self,event,actor,detail,ts=None):
        row={"seq":len(self.rows)+1,"ts":ts if ts is not None else time.time(),
             "event":event,"actor":actor,"detail":detail,"prev":self.head}
        row["hash"]=sha(json.dumps(row,sort_keys=True)); self.head=row["hash"]
        self.rows.append(row); return row
    def verify(self):
        prev="0"*128
        for r in self.rows:
            if r["prev"]!=prev: return False
            body={k:v for k,v in r.items() if k!="hash"}
            if sha(json.dumps(body,sort_keys=True))!=r["hash"]: return False
            prev=r["hash"]
        return prev==self.head

# --- SIEM rules over audit log (CC4/CC7) ---
def siem_scan(rows):
    alerts=[]; fails={}
    for r in rows:
        if r["event"] in ("ENVELOPE_REJECT","LAW_DENY","QUORUM_FAIL"):
            fails[r["actor"]]=fails.get(r["actor"],0)+1
            if fails[r["actor"]]==5: alerts.append({"rule":"5 rejects/actor","actor":r["actor"],"seq":r["seq"],"severity":"high"})
        if r["event"] in ("ALL_STOP","ZEROIZE","REVOCATION"):
            alerts.append({"rule":r["event"],"actor":r["actor"],"seq":r["seq"],"severity":"critical"})
        if r["event"]=="CROSS_VLAN" and r["detail"].get("quorum",0)<QUORUM and r["detail"].get("band") in ("Command","Intervention","Protection"):
            alerts.append({"rule":"cross-VLAN without quorum","actor":r["actor"],"seq":r["seq"],"severity":"high"})
    return alerts

# --- Integration pipeline: Act->VLAN->firewall->envelope->Laws->Q9 advisory->receipt->ledger ---
@dataclass
class Envelope:
    src:int; dst:int; payload:str; nonce:int; issued:float; sig:str=""
    def body(self): return f"{self.src}|{self.dst}|{self.payload}|{self.nonce}|{self.issued}"
def sign_sim(env,key):  # SIMULATION stand-in only; production = ML-DSA-87 hardware-born
    env.sig=hmac.new(key,env.body().encode(),hashlib.sha3_512).hexdigest(); return env

class Pipeline:
    def __init__(self,key=b"SIMULATION-ONLY-NOT-A-KEY"):
        self.key=key; self.log=AuditLog(); self.seen=set(); self.revoked=set(); self.all_stop=False
    def deliver(self,env,now=None,law_flags=None,quorum=0,q9_advisory="agree"):
        now=time.time() if now is None else now; law_flags=law_flags or {}
        def deny(reason,event="ENVELOPE_REJECT"):
            self.log.append(event,f"act:{env.src}",{"reason":reason,"dst":env.dst}); return {"delivered":False,"reason":reason}
        if self.all_stop: return deny("all-stop active","ALL_STOP")
        if env.src in (0,256) or env.dst in (0,256): return deny("Sol 0 / Zero 256 never routable")
        if not (1<=env.src<=255 and 1<=env.dst<=255): return deny("act out of range")
        if env.src in self.revoked: return deny("identity revoked","REVOCATION")
        if now-env.issued>TTL or env.issued>now+60: return deny("TTL expired / clock skew")
        if env.nonce in self.seen: return deny("replay")
        expect=hmac.new(self.key,env.body().encode(),hashlib.sha3_512).hexdigest()
        if not hmac.compare_digest(expect,env.sig): return deny("bad signature (sim MAC)")
        sb,db=band_of(env.src),band_of(env.dst)
        if sb[0]!=db[0]:
            self.log.append("CROSS_VLAN",f"act:{env.src}",{"band":db[0],"quorum":quorum,"vlan_from":sb[3],"vlan_to":db[3]})
            if db[0] in ("Command","Intervention","Protection") and quorum<QUORUM:
                return deny("cross-VLAN critical band needs quorum 7-of-11","QUORUM_FAIL")
        allow,law=eight_laws(law_flags)
        if not allow: return deny(f"Eight Laws: Law {law} violated","LAW_DENY")
        # Q9 advisory only: can veto/timeout-fail-closed, can NEVER authorize alone
        if q9_advisory!="agree": return deny(f"Q9 advisory {q9_advisory}: fail closed")
        self.seen.add(env.nonce)
        receipt={"src":env.src,"dst":env.dst,"vlan":db[3],"band":db[0],"nonce":env.nonce,"ts":now}
        receipt["receipt_hash"]=sha(json.dumps(receipt,sort_keys=True))
        self.log.append("DELIVERED",f"act:{env.src}",receipt)
        return {"delivered":True,"receipt":receipt}

# --- Change management: maker != checker, quorum for critical, rollback required (CC8) ---
@dataclass
class Change:
    id:str; maker:str; critical:bool; rollback:str; approvals:list=field(default_factory=list); state:str="draft"
    def approve(self,who):
        if who==self.maker: raise ValueError("maker cannot approve own change (segregation)")
        if who not in self.approvals: self.approvals.append(who)
        need=QUORUM if self.critical else 1
        if len(self.approvals)>=need and self.rollback: self.state="approved"
        return self.state
    def apply(self):
        if self.state!="approved" or not self.rollback: raise ValueError("not approved / no rollback plan")
        self.state="applied"; return self.state

# --- Incident lifecycle (CC7): detect->triage->contain->eradicate->recover->lessons ---
INCIDENT_FLOW=["detected","triaged","contained","eradicated","recovered","lessons_learned","closed"]
@dataclass
class Incident:
    id:str; severity:str; state:str="detected"; history:list=field(default_factory=list)
    def advance(self,to):
        if INCIDENT_FLOW.index(to)!=INCIDENT_FLOW.index(self.state)+1:
            raise ValueError(f"illegal incident transition {self.state}->{to}")
        self.history.append((self.state,to)); self.state=to; return self.state

# --- Access review (CC6): stale/over-privileged access flagged, quarterly cadence shape ---
def access_review(grants,now,review_period_days=90):
    findings=[]
    for g in grants:
        if now-g["last_used"]>review_period_days*86400: findings.append((g["identity"],"stale >90d: revoke or re-justify"))
        if g["band"]=="Command" and not g.get("quorum_member"): findings.append((g["identity"],"Command band without quorum membership"))
        if g.get("shared"): findings.append((g["identity"],"shared identity forbidden: enrolled identity only"))
    return findings

# --- Vulnerability / patch SLA (CC7) ---
SLA_DAYS={"critical":7,"high":30,"medium":90,"low":180}
def vuln_overdue(vulns,now):
    return [v["id"] for v in vulns if v["state"]=="open" and now-v["found"]>SLA_DAYS[v["severity"]]*86400]

# --- Backup / restore verification (CC7/A1): hash-verified, RTO/RPO shape ---
def backup_manifest(files): return {n:sha(c) for n,c in files.items()}
def restore_verify(manifest,restored):
    return all(sha(restored.get(n,""))==h for n,h in manifest.items()) and set(restored)==set(manifest)
def rpo_ok(last_backup,now,rpo_hours=24): return now-last_backup<=rpo_hours*3600

# --- Vendor register (CC9) + risk register scoring (CC3) ---
def vendor_check(v):
    issues=[]
    if v.get("holds_keys"): issues.append("vendor must never hold keys")
    if v.get("can_act_alone"): issues.append("no vendor acts alone")
    if not v.get("reviewed"): issues.append("vendor risk review missing")
    return issues
def risk_score(likelihood,impact):  # 1-5 each
    s=likelihood*impact
    return {"score":s,"rating":"critical" if s>=20 else "high" if s>=12 else "medium" if s>=6 else "low"}

# --- Data classification / retention (C1, Privacy) ---
CLASSES={"public":None,"internal":365,"confidential":2555,"key_material":0}  # days; key_material never retained outside hardware
def retention_ok(cls,age_days):
    limit=CLASSES[cls]; return True if limit is None else age_days<=limit

# --- SOC 2 criteria map: have (paper/sim) vs missing (live evidence) ---
SOC2_MAP={
 "CC1 Control environment":("Eight Laws, roles in paper pack","signed org chart, training records, board minutes"),
 "CC2 Communication":("Law 6, receipts, ledger design","published policy, trust page, reporting channel records"),
 "CC3 Risk assessment":("risk register R1-R12 paper + scoring code","dated formal assessment, fraud-risk review, owner sign-off"),
 "CC4 Monitoring":("Monitoring band 16-95, SIEM rules + audit log code (sim)","live monitoring logs over Type II window, independent evaluation"),
 "CC5 Control activities":("envelope, quorum, TTL, replay, all-stop (sim-tested)","deployed controls on real nodes, auditor sampling"),
 "CC6 Logical access":("enrolled identity, band/VLAN separation, access-review code","live IdP/MFA records, quarterly review evidence"),
 "CC7 System operations":("incident/change/backup/vuln code + runbooks paper","incident tickets, restore tests, patch records on live system"),
 "CC8 Change management":("maker/checker + quorum code, versioned masters","change tickets with approver/test/rollback on running service"),
 "CC9 Risk mitigation":("vendor rules + register code, no-piggyback design","vendor inventory/reviews, continuity exercise records"),
 "A1 Availability":("Restoration band, RPO/RTO shape, backup verify code","uptime/capacity records, restore test evidence"),
 "C1 Confidentiality":("AES-256-GCM design, classification/retention code","live encryption config evidence, disposal records"),
 "PI1 Processing integrity":("receipts, hash ledger, pipeline tests (sim)","live processing records, error-handling evidence"),
 "P Privacy":("no personal data by design; classification paper","privacy notice, consent/DSR process if personal data ever held"),
}
def evidence_manifest():
    return {"status":"NOT SOC 2 compliant, NOT certified, NOT audited",
            "simulated_records_are_audit_evidence":False,
            "criteria":{k:{"have_paper_sim":v[0],"missing_live":v[1]} for k,v in SOC2_MAP.items()}}
if __name__=="__main__":
    p=Pipeline(); now=time.time()
    e=sign_sim(Envelope(20,30,"monitoring report",1,now),p.key)
    print(p.deliver(e,now=now)); print("ledger verify:",p.log.verify())
    print(json.dumps(evidence_manifest()["status"]))
