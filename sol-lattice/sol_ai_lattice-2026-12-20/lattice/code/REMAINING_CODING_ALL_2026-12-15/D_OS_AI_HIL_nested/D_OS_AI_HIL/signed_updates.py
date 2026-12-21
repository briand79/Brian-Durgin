from dataclasses import dataclass,field
from core import AuditChain,Refused,digest_bytes,require_addressable
ML_DSA_87_PUBLIC_KEY_BYTES=2592
ML_DSA_87_SIGNATURE_BYTES=4627
SEED_BYTES=32
@dataclass(frozen=True)
class UpdateManifest:
    name:str
    version:int
    act:int
    payload_digest:str
    payload_bytes:int
    signer:str="USER_SUPPLY"
    signature:bytes=b""
    channel:str="stable"
    def validate(self):
        require_addressable(self.act)
        if self.version<1 or self.payload_bytes<1:
            raise Refused("update version and payload are required")
        if len(self.payload_digest)!=64 or any(c not in "0123456789abcdef" for c in self.payload_digest):
            raise Refused("payload digest must be lowercase sha256 hex")
        if self.channel not in ("stable","candidate"):
            raise Refused("unknown update channel")
        return True
    def signing_bytes(self):
        return (self.name+"|"+str(self.version)+"|"+str(self.act)+"|"+self.payload_digest+"|"+str(self.payload_bytes)+"|"+self.channel).encode()
def make_manifest(name,version,act,payload,channel="stable"):
    manifest=UpdateManifest(name,version,act,digest_bytes(payload),len(payload),channel=channel)
    manifest.validate()
    return manifest
class SignatureVerifier:
    def __init__(self,verify_callable=None,public_key_source="USER_SUPPLY"):
        self.verify_callable=verify_callable
        self.public_key_source=public_key_source
    def verify(self,manifest):
        manifest.validate()
        if manifest.signer=="USER_SUPPLY" or self.public_key_source=="USER_SUPPLY" or self.verify_callable is None:
            raise Refused("update signing key is USER_SUPPLY and not enrolled")
        if len(manifest.signature)!=ML_DSA_87_SIGNATURE_BYTES:
            raise Refused("ML-DSA-87 signature must be 4627 bytes")
        return bool(self.verify_callable(manifest.signing_bytes(),manifest.signature))
class SimulationVerifier(SignatureVerifier):
    def __init__(self):
        super().__init__(verify_callable=lambda message,signature: signature==b"S"*ML_DSA_87_SIGNATURE_BYTES,public_key_source="simulation_only")
    def verify(self,manifest):
        manifest.validate()
        if len(manifest.signature)!=ML_DSA_87_SIGNATURE_BYTES:
            raise Refused("ML-DSA-87 signature must be 4627 bytes")
        return bool(self.verify_callable(manifest.signing_bytes(),manifest.signature))
@dataclass
class Slot:
    name:str
    version:int=0
    manifest:object=None
    healthy:bool=False
@dataclass
class UpdateManager:
    act:int=1
    verifier:object=None
    slots:dict=field(default_factory=lambda:{"A":Slot("A",1,None,True),"B":Slot("B",0,None,False)})
    active:str="A"
    floor_version:int=1
    audit:AuditChain=field(default_factory=AuditChain)
    def __post_init__(self):
        require_addressable(self.act)
        self.verifier=self.verifier or SignatureVerifier()
    def inactive(self):
        return "B" if self.active=="A" else "A"
    def stage(self,manifest,payload):
        manifest.validate()
        if manifest.act!=self.act:
            raise Refused("update act does not match this node")
        if digest_bytes(payload)!=manifest.payload_digest or len(payload)!=manifest.payload_bytes:
            raise Refused("update payload digest mismatch")
        if manifest.version<=self.slots[self.active].version:
            raise Refused("update version must advance; downgrade staging refused")
        if manifest.version<self.floor_version:
            raise Refused("update is below the anti-rollback floor")
        if not self.verifier.verify(manifest):
            raise Refused("update signature verification failed")
        target=self.inactive()
        self.slots[target]=Slot(target,manifest.version,manifest,False)
        self.audit.append({"event":"update_staged","act":self.act,"slot":target,"version":manifest.version,"simulation":isinstance(self.verifier,SimulationVerifier)})
        return {"staged_slot":target,"version":manifest.version,"active_slot":self.active}
    def commit(self,health_ok):
        target=self.inactive()
        slot=self.slots[target]
        if slot.manifest is None:
            raise Refused("no staged update to commit")
        if not health_ok:
            return self.rollback(reason="health_check_failed")
        previous=self.active
        self.active=target
        slot.healthy=True
        self.floor_version=max(self.floor_version,slot.version)
        self.audit.append({"event":"update_committed","act":self.act,"from_slot":previous,"to_slot":target,"version":slot.version})
        return {"active_slot":self.active,"version":slot.version,"rolled_back":False}
    def rollback(self,reason="operator_request",operator_permission=False):
        target=self.inactive()
        slot=self.slots[target]
        if reason=="operator_request" and not operator_permission:
            raise Refused("manual rollback needs operator permission")
        if slot.version<1 and reason!="health_check_failed":
            raise Refused("no previous slot to roll back to")
        if reason=="health_check_failed":
            self.slots[target]=Slot(target,0,None,False)
            self.audit.append({"event":"update_rolled_back","act":self.act,"reason":reason,"active_slot":self.active,"version":self.slots[self.active].version})
            return {"active_slot":self.active,"version":self.slots[self.active].version,"rolled_back":True,"reason":reason}
        previous=self.active
        self.active=target
        self.audit.append({"event":"update_rolled_back","act":self.act,"reason":reason,"from_slot":previous,"to_slot":target,"version":slot.version})
        return {"active_slot":self.active,"version":slot.version,"rolled_back":True,"reason":reason}
    def status(self):
        return {"act":self.act,"active_slot":self.active,"active_version":self.slots[self.active].version,"inactive_slot":self.inactive(),"inactive_version":self.slots[self.inactive()].version,"floor_version":self.floor_version,"audit_verified":self.audit.verify(),"signer":"USER_SUPPLY" if not isinstance(self.verifier,SimulationVerifier) else "simulation_only"}
def validate_seed(seed):
    if not isinstance(seed,(bytes,bytearray)) or len(seed)!=SEED_BYTES:
        raise Refused("seed must be 32 bytes")
    return True
