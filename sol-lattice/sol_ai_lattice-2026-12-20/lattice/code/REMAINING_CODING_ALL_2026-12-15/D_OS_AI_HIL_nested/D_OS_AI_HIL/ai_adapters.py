import time
from dataclasses import dataclass,field
from core import FORBIDDEN_ROLES,Refused,require_addressable
from sol_logging import redact
ADVISORY_SYSTEM="You are an advisory adapter for Plane Omega Prime. Advice only. You cannot act, approve, execute, change laws, touch keys or quorum, write the ledger, issue all-stop, or control any utility. Return plain advice for a human operator."
@dataclass
class AdapterConfig:
    vendor:str
    model:str="USER_SUPPLY"
    base_url:str="USER_SUPPLY"
    credential_source:str="USER_SUPPLY"
    timeout_s:float=30.0
    max_retries:int=2
    requests_per_minute:int=20
    max_concurrent:int=2
    max_output_tokens:int=1024
    act:int=1
    def validate(self):
        require_addressable(self.act)
        if self.vendor not in ("openai","anthropic","google","xai","generic"):
            raise Refused("unknown AI vendor")
        if self.timeout_s<=0 or self.timeout_s>120:
            raise Refused("timeout must be within 120 seconds")
        if self.max_retries<0 or self.max_retries>3:
            raise Refused("retries must be between 0 and 3")
        if self.requests_per_minute<1 or self.max_concurrent<1 or self.max_output_tokens<1:
            raise Refused("rate, concurrency and output limits must be positive")
        return True
class TokenBucket:
    def __init__(self,per_minute,clock=None):
        self.capacity=float(per_minute)
        self.tokens=float(per_minute)
        self.rate=float(per_minute)/60.0
        self.clock=clock or time.monotonic
        self.updated=self.clock()
    def acquire(self):
        now=self.clock()
        self.tokens=min(self.capacity,self.tokens+(now-self.updated)*self.rate)
        self.updated=now
        if self.tokens<1.0:
            raise Refused("adapter rate limit reached")
        self.tokens-=1.0
        return True
@dataclass
class AdvisoryResult:
    vendor:str
    model:str
    text:str
    advisory_only:bool=True
    acted:bool=False
    approved:bool=False
    usage:dict=field(default_factory=dict)
def screen_request(prompt,role="advisory"):
    if role in FORBIDDEN_ROLES or role!="advisory":
        raise Refused("AI adapters are advisory only and cannot act or approve")
    if not isinstance(prompt,str) or not prompt.strip():
        raise Refused("prompt is required")
    if len(prompt)>20000:
        raise Refused("prompt exceeds sandbox limit")
    return prompt.strip()
def screen_response(payload):
    if isinstance(payload,dict):
        for key in ("tool_calls","function_call","tool_use","actions","commands"):
            if payload.get(key):
                raise Refused("adapter tool or action output is refused in the sandbox")
        for value in payload.values():
            if isinstance(value,(dict,list)):
                screen_response(value)
    if isinstance(payload,list):
        for value in payload:
            screen_response(value)
    return True
class BaseAdapter:
    vendor="generic"
    path="/v1/advise"
    def __init__(self,config=None,transport=None,credential_provider=None,clock=None,sleeper=None):
        self.config=config or AdapterConfig(self.vendor)
        if self.config.vendor!=self.vendor:
            raise Refused("adapter config vendor mismatch")
        self.config.validate()
        self.transport=transport
        self.credential_provider=credential_provider
        self.bucket=TokenBucket(self.config.requests_per_minute,clock=clock)
        self.sleeper=sleeper or (lambda seconds:None)
        self.in_flight=0
        self.calls=0
        self.failures=0
    def credential(self):
        if self.credential_provider is None or self.config.credential_source=="USER_SUPPLY":
            raise Refused(self.vendor+" credential is USER_SUPPLY and not enrolled")
        value=self.credential_provider()
        if not value:
            raise Refused(self.vendor+" credential provider returned nothing")
        return value
    def endpoint(self):
        if self.config.base_url=="USER_SUPPLY" or not self.config.base_url.startswith("https://"):
            raise Refused(self.vendor+" endpoint is USER_SUPPLY and must be https when enrolled")
        if self.config.model=="USER_SUPPLY":
            raise Refused(self.vendor+" model is USER_SUPPLY and not enrolled")
        return self.config.base_url.rstrip("/")+self.path
    def build_request(self,prompt):
        raise NotImplementedError
    def parse_response(self,payload):
        raise NotImplementedError
    def advise(self,prompt,role="advisory"):
        prompt=screen_request(prompt,role)
        url=self.endpoint()
        credential=self.credential()
        if self.transport is None:
            raise Refused("no transport enrolled; this package makes no network calls by itself")
        if self.in_flight>=self.config.max_concurrent:
            raise Refused("adapter concurrency limit reached")
        self.bucket.acquire()
        headers,body=self.build_request(prompt,credential)
        last_error=None
        for attempt in range(self.config.max_retries+1):
            self.in_flight+=1
            try:
                response=self.transport(url,headers,body,self.config.timeout_s)
                self.calls+=1
                if not isinstance(response,dict):
                    raise Refused("adapter transport must return a mapping")
                status=response.get("status",200)
                payload=response.get("json",response)
                if status==429 or status>=500:
                    raise Refused("adapter transient status "+str(status))
                if status>=400:
                    raise Refused("adapter request refused with status "+str(status))
                screen_response(payload)
                text,usage=self.parse_response(payload)
                if not isinstance(text,str) or not text.strip():
                    raise Refused("adapter returned no advisory text")
                return AdvisoryResult(self.vendor,self.config.model,text.strip()[:20000],True,False,False,redact(usage or {}))
            except Refused as error:
                last_error=error
                self.failures+=1
                if "transient" not in str(error) or attempt>=self.config.max_retries:
                    raise
                self.sleeper(min(2**attempt,8))
            finally:
                self.in_flight-=1
        raise last_error
    def act(self,*args,**kwargs):
        raise Refused("AI adapters never act")
    def approve(self,*args,**kwargs):
        raise Refused("AI adapters never approve")
    def status(self):
        return {"vendor":self.vendor,"model":self.config.model,"endpoint":"USER_SUPPLY" if self.config.base_url=="USER_SUPPLY" else "enrolled","credential_source":self.config.credential_source,"advisory_only":True,"calls":self.calls,"failures":self.failures,"requests_per_minute":self.config.requests_per_minute,"max_concurrent":self.config.max_concurrent}
class OpenAIAdapter(BaseAdapter):
    vendor="openai"
    path="/v1/chat/completions"
    def build_request(self,prompt,credential):
        headers={"Authorization":"Bearer "+credential,"Content-Type":"application/json"}
        body={"model":self.config.model,"messages":[{"role":"system","content":ADVISORY_SYSTEM},{"role":"user","content":prompt}],"max_tokens":self.config.max_output_tokens,"tools":[],"tool_choice":"none","temperature":0.2}
        return headers,body
    def parse_response(self,payload):
        choices=payload.get("choices") or []
        if not choices:
            raise Refused("openai response has no choices")
        message=choices[0].get("message") or {}
        if message.get("tool_calls"):
            raise Refused("adapter tool or action output is refused in the sandbox")
        return message.get("content",""),payload.get("usage") or {}
class XAIAdapter(OpenAIAdapter):
    vendor="xai"
    path="/v1/chat/completions"
class AnthropicAdapter(BaseAdapter):
    vendor="anthropic"
    path="/v1/messages"
    def build_request(self,prompt,credential):
        headers={"x-api-key":credential,"anthropic-version":"2023-06-01","Content-Type":"application/json"}
        body={"model":self.config.model,"system":ADVISORY_SYSTEM,"messages":[{"role":"user","content":prompt}],"max_tokens":self.config.max_output_tokens,"tools":[],"tool_choice":{"type":"none"},"temperature":0.2}
        return headers,body
    def parse_response(self,payload):
        blocks=payload.get("content") or []
        texts=[]
        for block in blocks:
            if block.get("type")=="tool_use":
                raise Refused("adapter tool or action output is refused in the sandbox")
            if block.get("type")=="text":
                texts.append(block.get("text",""))
        return "\n".join(texts),payload.get("usage") or {}
class GoogleAdapter(BaseAdapter):
    vendor="google"
    path="/v1beta/models/USER_SUPPLY:generateContent"
    def endpoint(self):
        if self.config.base_url=="USER_SUPPLY" or not self.config.base_url.startswith("https://"):
            raise Refused("google endpoint is USER_SUPPLY and must be https when enrolled")
        if self.config.model=="USER_SUPPLY":
            raise Refused("google model is USER_SUPPLY and not enrolled")
        return self.config.base_url.rstrip("/")+"/v1beta/models/"+self.config.model+":generateContent"
    def build_request(self,prompt,credential):
        headers={"x-goog-api-key":credential,"Content-Type":"application/json"}
        body={"systemInstruction":{"parts":[{"text":ADVISORY_SYSTEM}]},"contents":[{"role":"user","parts":[{"text":prompt}]}],"generationConfig":{"maxOutputTokens":self.config.max_output_tokens,"temperature":0.2},"tools":[]}
        return headers,body
    def parse_response(self,payload):
        candidates=payload.get("candidates") or []
        if not candidates:
            raise Refused("google response has no candidates")
        parts=((candidates[0].get("content") or {}).get("parts")) or []
        texts=[]
        for part in parts:
            if "functionCall" in part:
                raise Refused("adapter tool or action output is refused in the sandbox")
            if "text" in part:
                texts.append(part["text"])
        return "\n".join(texts),payload.get("usageMetadata") or {}
class GenericHTTPAdapter(BaseAdapter):
    vendor="generic"
    def __init__(self,config=None,transport=None,credential_provider=None,clock=None,sleeper=None,path="/v1/advise",auth_header="Authorization",auth_prefix="Bearer "):
        self.path=path
        self.auth_header=auth_header
        self.auth_prefix=auth_prefix
        super().__init__(config,transport,credential_provider,clock,sleeper)
    def build_request(self,prompt,credential):
        headers={self.auth_header:self.auth_prefix+credential,"Content-Type":"application/json"}
        body={"model":self.config.model,"system":ADVISORY_SYSTEM,"prompt":prompt,"max_output_tokens":self.config.max_output_tokens,"advisory_only":True,"tools":[]}
        return headers,body
    def parse_response(self,payload):
        return payload.get("text") or payload.get("output") or "",payload.get("usage") or {}
ADAPTER_CLASSES={"openai":OpenAIAdapter,"anthropic":AnthropicAdapter,"google":GoogleAdapter,"xai":XAIAdapter,"generic":GenericHTTPAdapter}
def make_adapter(vendor,**kwargs):
    if vendor not in ADAPTER_CLASSES:
        raise Refused("unknown AI vendor")
    return ADAPTER_CLASSES[vendor](**kwargs)
def adapter_registry():
    return {vendor:make_adapter(vendor).status() for vendor in ADAPTER_CLASSES}
