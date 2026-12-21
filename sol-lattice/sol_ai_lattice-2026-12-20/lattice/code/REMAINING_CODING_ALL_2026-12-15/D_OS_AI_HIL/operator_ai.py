import hashlib
import hmac
import secrets
import time
from dataclasses import dataclass,field
from core import AuditChain,Refused,canonical_json,refuse_control,require_addressable
PROPOSAL_KINDS=("firewall","wifi","patch","hardening")
class AuthenticatorInterface:
    def get_assertion(self,challenge,proposal_digest):
        raise Refused("authenticator is USER_SUPPLY; operator physical chip is not enrolled here")
    def verify_assertion(self,challenge,proposal_digest,assertion):
        raise Refused("authenticator verifier is USER_SUPPLY and not enrolled")
class EnrolledAuthenticator(AuthenticatorInterface):
    def __init__(self,assertion_provider=None,verify_callable=None,credential_id="USER_SUPPLY"):
        self.assertion_provider=assertion_provider
        self.verify_callable=verify_callable
        self.credential_id=credential_id
    def get_assertion(self,challenge,proposal_digest):
        if self.assertion_provider is None or self.credential_id=="USER_SUPPLY":
            raise Refused("authenticator is USER_SUPPLY; operator physical chip is not enrolled here")
        assertion=self.assertion_provider(challenge,proposal_digest)
        if not assertion:
            raise Refused("authenticator returned no assertion")
        return assertion
    def verify_assertion(self,challenge,proposal_digest,assertion):
        if self.verify_callable is None or self.credential_id=="USER_SUPPLY":
            raise Refused("authenticator verifier is USER_SUPPLY and not enrolled")
        return bool(self.verify_callable(challenge,proposal_digest,assertion))
class SimulationAuthenticator(AuthenticatorInterface):
    def __init__(self,test_key=b"simulation-only-test-key"):
        self.test_key=test_key
        self.credential_id="simulation_only"
    def get_assertion(self,challenge,proposal_digest):
        material=challenge+bytes.fromhex(proposal_digest)
        return {"credential_id":self.credential_id,"signature":hmac.new(self.test_key,material,hashlib.sha256).hexdigest(),"user_presence":True,"simulation":True}
    def verify_assertion(self,challenge,proposal_digest,assertion):
        if not isinstance(assertion,dict) or assertion.get("user_presence") is not True:
            return False
        expected=self.get_assertion(challenge,proposal_digest)["signature"]
        return hmac.compare_digest(str(assertion.get("signature","")),expected)
@dataclass
class Proposal:
    proposal_id:str
    kind:str
    title:str
    detail:dict
    act:int
    state:str="draft"
    created_at:float=0.0
    expires_at:float=0.0
    challenge:bytes=b""
    permission:dict=None
    def digest(self):
        return hashlib.sha256(canonical_json({"id":self.proposal_id,"kind":self.kind,"title":self.title,"detail":self.detail,"act":self.act})).hexdigest()
class OperatorAI:
    def __init__(self,act=1,authenticator=None,clock=None,proposal_ttl_s=900):
        self.act=require_addressable(act)
        self.authenticator=authenticator or AuthenticatorInterface()
        self.clock=clock or time.time
        self.proposal_ttl_s=proposal_ttl_s
        self.proposals={}
        self.used_challenges=set()
        self.audit=AuditChain()
        self.counter=0
    def propose(self,kind,title,detail,advisory_source="operator_ai"):
        if kind not in PROPOSAL_KINDS:
            raise Refused("operator AI proposals are firewall, wifi, patch or hardening only")
        if not isinstance(detail,dict) or not title:
            raise Refused("proposal title and detail are required")
        refuse_control(detail)
        self.counter+=1
        now=self.clock()
        proposal=Proposal("proposal-"+str(self.counter),kind,str(title)[:200],dict(detail),self.act,"proposed",now,now+self.proposal_ttl_s)
        self.proposals[proposal.proposal_id]=proposal
        self.audit.append({"event":"proposal_created","act":self.act,"proposal_id":proposal.proposal_id,"kind":kind,"advisory_source":str(advisory_source),"executed":False})
        return proposal
    def request_permission(self,proposal_id):
        proposal=self._get(proposal_id)
        if proposal.state!="proposed":
            raise Refused("proposal is not awaiting operator permission")
        if self.clock()>proposal.expires_at:
            proposal.state="expired"
            raise Refused("proposal expired before operator permission")
        proposal.challenge=secrets.token_bytes(32)
        return {"proposal_id":proposal_id,"challenge":proposal.challenge.hex(),"proposal_digest":proposal.digest(),"expires_at":proposal.expires_at,"final_permission":"operator_physical_chip"}
    def grant_final_permission(self,proposal_id,assertion=None,self_approved=False):
        proposal=self._get(proposal_id)
        if self_approved:
            raise Refused("operator AI cannot approve its own proposal")
        if proposal.state!="proposed" or not proposal.challenge:
            raise Refused("request permission before granting final permission")
        if self.clock()>proposal.expires_at:
            proposal.state="expired"
            raise Refused("proposal expired before operator permission")
        challenge_key=proposal.challenge.hex()
        if challenge_key in self.used_challenges:
            raise Refused("authenticator challenge replay refused")
        if assertion is None:
            assertion=self.authenticator.get_assertion(proposal.challenge,proposal.digest())
        if not self.authenticator.verify_assertion(proposal.challenge,proposal.digest(),assertion):
            self.audit.append({"event":"permission_refused","act":self.act,"proposal_id":proposal_id,"executed":False})
            raise Refused("operator physical chip assertion did not verify")
        self.used_challenges.add(challenge_key)
        proposal.state="permitted_for_operator"
        proposal.permission={"proposal_id":proposal_id,"proposal_digest":proposal.digest(),"granted_by":"operator_physical_chip","simulation":isinstance(self.authenticator,SimulationAuthenticator),"executed":False,"executor":"operator_outside_this_package"}
        self.audit.append({"event":"final_permission_granted","act":self.act,"proposal_id":proposal_id,"executed":False})
        return dict(proposal.permission)
    def execute(self,proposal_id):
        self._get(proposal_id)
        raise Refused("operator AI never executes; the operator executes outside this package after final permission")
    def reject(self,proposal_id,reason="operator_rejected"):
        proposal=self._get(proposal_id)
        if proposal.state=="permitted_for_operator":
            raise Refused("permitted proposal cannot be rejected through the proposal gate")
        proposal.state="rejected"
        self.audit.append({"event":"proposal_rejected","act":self.act,"proposal_id":proposal_id,"reason":str(reason),"executed":False})
        return proposal.state
    def status(self):
        return {"act":self.act,"proposals":{key:value.state for key,value in self.proposals.items()},"authenticator":"simulation_only" if isinstance(self.authenticator,SimulationAuthenticator) else "USER_SUPPLY","audit_verified":self.audit.verify(),"executed":False}
    def _get(self,proposal_id):
        if proposal_id not in self.proposals:
            raise Refused("unknown proposal")
        return self.proposals[proposal_id]
