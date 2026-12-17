import json
import logging
import re
from core import AuditChain,Refused
SENSITIVE_KEYS=("api_key","apikey","authorization","token","secret","password","credential","private_key","x-api-key","x-goog-api-key")
TOKEN_PATTERN=re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]+",re.IGNORECASE)
def redact(value):
    if isinstance(value,dict):
        return {key:("[REDACTED]" if key.lower() in SENSITIVE_KEYS else redact(item)) for key,item in value.items()}
    if isinstance(value,(list,tuple)):
        return [redact(item) for item in value]
    if isinstance(value,str):
        return TOKEN_PATTERN.sub(r"\1[REDACTED]",value)
    return value
class JsonFormatter(logging.Formatter):
    def format(self,record):
        payload={"level":record.levelname,"logger":record.name,"message":redact(record.getMessage()),"act":getattr(record,"act",None),"law":getattr(record,"law",None),"event":getattr(record,"event","log")}
        return json.dumps(payload,sort_keys=True)
def make_logger(name="plane_omega_prime",level=logging.INFO):
    logger=logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate=False
    if not any(isinstance(handler.formatter,JsonFormatter) for handler in logger.handlers):
        handler=logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    return logger
class AuditLogger:
    def __init__(self,act=1):
        from core import require_addressable
        self.act=require_addressable(act)
        self.chain=AuditChain()
        self.logger=make_logger()
    def event(self,event,detail=None):
        record={"event":str(event),"act":self.act,"detail":redact(detail or {})}
        entry=self.chain.append(record)
        self.logger.info(event,extra={"act":self.act,"event":str(event)})
        return entry
    def verify(self):
        return self.chain.verify()
def rotation_plan(os_family):
    plans={
        "linux":{"sink":"journald","unit":"plane-omega-prime.service","max_use":"USER_SUPPLY","retention":"USER_SUPPLY","audit_chain":"local digest chain exported by operator"},
        "macos":{"sink":"unified_log_and_file","path":"/Library/Logs/PlaneOmegaPrime","rotation":"newsyslog","retention":"USER_SUPPLY","audit_chain":"local digest chain exported by operator"},
        "windows":{"sink":"windows_event_log","source":"PlaneOmegaPrime","log_name":"Application","retention":"USER_SUPPLY","audit_chain":"local digest chain exported by operator"},
    }
    if os_family not in plans:
        raise Refused("unknown OS family")
    return dict(plans[os_family])
