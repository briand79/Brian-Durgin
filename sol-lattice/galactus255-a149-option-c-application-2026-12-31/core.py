import hashlib
import json
from dataclasses import dataclass, field
UDP_PORT=50255
SOL_ACT=0
SCIENCE_ACT=255
LOOPBACK_ACT=256
USER_SUPPLY="USER_SUPPLY"
BANDS=(("command",1,15),("monitoring",16,95),("intervention",96,165),("restoration",166,215),("protection",216,245),("science",246,255))
LAWS=("earth","plant_life","signature","self_preservation","plane_integrity","chips","transparency","succession","final_command")
SECTORS={"finance":(16,95),"postal":(16,95),"telephone":(16,95),"transport":(16,95),"emergency":(16,95),"plane_core":(168,175),"power":(176,183),"water":(184,189),"gas":(190,195),"sewer":(196,201),"airports":(202,207),"plane_other":(208,215)}
FORBIDDEN_ROLES=("law","quorum","keys","ledger","all_stop","act","approve","execute","control","scada","utility_control")
class Refused(ValueError):
    pass
def validate_act(act):
    if isinstance(act,bool) or not isinstance(act,int):
        raise Refused("act must be a whole number")
    return act
def band_for_act(act):
    value=validate_act(act)
    for band in BANDS:
        if band[1]<=value<=band[2]:
            return band[0]
    raise Refused("act has no addressable band")
def require_addressable(act):
    value=validate_act(act)
    if value==SOL_ACT:
        raise Refused("Sol 0 is never routable")
    if value==LOOPBACK_ACT:
        raise Refused("Act 256 is loopback only")
    band_for_act(value)
    return value
def is_addressable(act):
    return isinstance(act,int) and not isinstance(act,bool) and 1<=act<=255
def law_index(law):
    if law not in LAWS:
        raise Refused("unknown law")
    return LAWS.index(law)
def law_gate(law,act):
    require_addressable(act)
    law_index(law)
    return True
def law_priority(first,second):
    return first if law_index(first)<=law_index(second) else second
def law8_path_check(acts):
    if list(acts)!=[8,255,256,0]:
        raise Refused("Law 8 path must be 8 to 255 to 256 to 0")
    return True
def refuse_control(record):
    if isinstance(record,dict):
        for key in ("control","scada","utility_control","actuate","approve","execute"):
            if record.get(key) is True:
                raise Refused("control payloads are refused")
    return True
def sector_act(sector,prefix):
    if sector not in SECTORS:
        raise Refused("unknown sector")
    if not isinstance(prefix,str) or len(prefix)!=3 or not prefix.isdigit():
        raise Refused("prefix must be exactly three digits")
    first,last=SECTORS[sector]
    return first+(int(prefix)%(last-first+1))
def zero_barrier_observe(sector,prefix,note=""):
    act=sector_act(sector,prefix)
    return {"sector":sector,"prefix":prefix,"act":act,"band":band_for_act(act),"observation_only":True,"control":False,"scada":False,"utility_control":False,"note":str(note)[:200]}
def digest_bytes(payload):
    return hashlib.sha256(bytes(payload)).hexdigest()
def canonical_json(record):
    return json.dumps(record,sort_keys=True,separators=(",",":"),default=str).encode()
@dataclass
class AuditChain:
    capacity:int=100000
    records:list=field(default_factory=list)
    head:str="0"*64
    def append(self,record):
        refuse_control(record)
        if len(self.records)>=self.capacity:
            raise Refused("audit capacity reached")
        body=canonical_json(record)
        digest=hashlib.sha256(self.head.encode()+body).hexdigest()
        entry={"index":len(self.records),"previous":self.head,"digest":digest,"record":dict(record)}
        self.records.append(entry)
        self.head=digest
        return entry
    def verify(self):
        previous="0"*64
        for entry in self.records:
            digest=hashlib.sha256(previous.encode()+canonical_json(entry["record"])).hexdigest()
            if entry["previous"]!=previous or entry["digest"]!=digest:
                return False
            previous=digest
        return previous==self.head
def require_user_supply(value,name):
    if value is None or value=="" or value==USER_SUPPLY:
        raise Refused(name+" is USER_SUPPLY and not enrolled")
    return value
