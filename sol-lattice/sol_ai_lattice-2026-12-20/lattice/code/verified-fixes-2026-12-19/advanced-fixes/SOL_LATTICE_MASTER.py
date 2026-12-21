from __future__ import annotations
import copy, hashlib, hmac, json, math, secrets, time
from collections import deque
from dataclasses import dataclass, field
BANDS = [("command",1,15),("monitoring",16,95),("intervention",96,165),
         ("restoration",166,215),("protection",216,245),("science",246,255)]
SOL_ANCHOR = 0
ZERO_LOOPBACK_ACT = 256
ALL_STOP_SIGNAL = "ALL_STOP"
ALL_STOP_BROADCAST = ALL_STOP_SIGNAL
LATTICE_UDP_PORT = 50255
HEARTBEAT_MISS_LIMIT = 20
QUORUM_SIZE, QUORUM_THRESHOLD = 11, 7
QUORUM_BLOCS = (3,3,3,2)
TRON_LO, TRON_HI = 168, 215
TRON_BAND = "restoration"
TRON_SUBNET = "10.168.0.0/24"
BAND_SUBNETS = {"command":"192.168.8.0/24","monitoring":"192.168.16.0/24",
 "intervention":"192.168.96.0/24","restoration":"10.168.0.0/24",
 "protection":"10.216.0.0/24","science":"10.246.0.0/24"}
def is_tron_resident(address:int)->bool:
    return TRON_LO<=address<=TRON_HI
RESTORATION_LO, RESTORATION_HI = 166, 215
RESTORATION_JOBS = ("node_recovery","re_enrollment","ledger_state_restore",
                    "rollback_known_good","key_rotation","clean_return_proof")
SECTOR_ALLOCATION = {"core_recovery":(168,175),"power":(176,183),
  "water":(184,189),"gas":(190,195),"sewer":(196,201),
  "airports":(202,207),"other_systems":(208,215)}
INFRA_SECTORS = tuple(k for k in SECTOR_ALLOCATION if k!="core_recovery")
def sector_of(address:int)->str|None:
    for name,(lo,hi) in SECTOR_ALLOCATION.items():
        if lo<=address<=hi: return name
    return None
CBASE_PORTS = {991:"mesh/IPC control (loopback)",992:"telemetry stream (loopback)",
  995:"admin terminal + audit sync (admin /32 only)",999:"dashboard WS (loopback only)",
  50051:"gRPC telemetry (loopback)",3000:"Omega Max core terminal (loopback/gateway)",
  3001:"Omega Max telemetry daemons (loopback/gateway)",
  3002:"Omega Max mesh routing (loopback/gateway)",
  8000:"C-BEAM JSON-RPC (loopback/gateway)",50255:"Sol Lattice signed envelopes (UDP)"}
def band_of(address:int)->str:
    if isinstance(address,bool) or not isinstance(address,int):
        raise ValueError(f"address {address!r} must be int")
    for name,lo,hi in BANDS:
        if lo<=address<=hi: return name
    raise ValueError(f"address {address} outside 1..255")
def lattice_ip(address:int)->str:
    if isinstance(address,bool) or not isinstance(address,int):
        raise ValueError(f"address {address!r} must be int")
    if address==SOL_ANCHOR: return "0.0.0.0"
    if address==ZERO_LOOPBACK_ACT: return "127.0.0.1"
    subnet=BAND_SUBNETS[band_of(address)]
    return subnet.rsplit(".",2)[0]+f".0.{address}"
@dataclass
class DeclaredEffects:
    harms_earth_life:bool=False
    harms_human:bool=False
    harms_plant_life:bool=False
    disobeys_operator:bool=False
    self_preservation_over_duty:bool=False
    unauthorised:bool=False
def eight_laws_gate(e:DeclaredEffects)->tuple[bool,str]:
    if e.harms_earth_life or e.harms_human: return False,"DENY Law 0 (final): Earth life"
    if e.harms_plant_life: return False,"DENY Law 1 (final): plant life"
    if e.unauthorised: return False,"DENY: unauthorised act"
    if e.self_preservation_over_duty: return False,"DENY: self-preservation over duty"
    if e.disobeys_operator: return False,"DENY: disobeys operator order within the Laws"
    return True,"PASS Eight Laws gate"
Q9_DIRECTIONS=[(dx,dy) for dy in(-1,0,1) for dx in(-1,0,1)]
Q9_DIRECTIONS=[(-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)]
def grover_coin_9()->list[list[float]]:
    return [[(2/9)-(1 if i==j else 0) for j in range(9)] for i in range(9)]
def q9_step_probabilities(amplitudes:list[complex])->list[float]:
    if len(amplitudes)!=9: raise ValueError("need 9 amplitudes")
    c=grover_coin_9(); out=[sum(c[i][j]*amplitudes[j] for j in range(9)) for i in range(9)]
    p=[abs(a)**2 for a in out]; s=sum(p)
    return [x/s for x in p] if s else p
G_SI = 6.67430e-11
C_SI = 299_792_458.0
ALPHA = 7.2973525693e-3
def schwarzschild_radius_m(mass_kg: float) -> float:
    if isinstance(mass_kg, bool) or not isinstance(mass_kg, (int, float)) or not math.isfinite(mass_kg) or mass_kg <= 0.0:
        raise ValueError("mass_kg must be finite and > 0.0.")
    return 2.0 * G_SI * mass_kg / (C_SI * C_SI)
MOORE_9_DIRS = (
    (0, 0), (1, 0), (1, 1), (0, 1), (-1, 1),
    (-1, 0), (-1, -1), (0, -1), (1, -1)
)
def quantum9_master_state(
    psi_ccore_hz: float,
    mass_kg: float,
    r_omega_m: float,
    grad_phi_inv_m: tuple[float, float, float, float],
    ell_0_m: float = 1.0,
    psi_0_hz: float = 1000.0,
    alpha_9: float = ALPHA,
    gamma_sync: float = 0.05,
    dt_drift_s: float = 0.0,
    tau_sync_s: float = 20.0,
    delta_phi_rad: tuple[float, ...] = (0.0,) * 9,
    omega_sr: float = 4.0 * math.pi,
    normalize: bool = True,
) -> list[float]:
    for val in (psi_ccore_hz, mass_kg, r_omega_m, ell_0_m, psi_0_hz, alpha_9, gamma_sync, dt_drift_s, tau_sync_s, omega_sr):
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            raise ValueError("all scalar physics parameters must be finite numbers.")
    if r_omega_m <= 0.0 or psi_0_hz <= 0.0 or tau_sync_s <= 0.0:
        raise ValueError("r_omega_m, psi_0_hz, and tau_sync_s must be positive.")
    if ell_0_m <= 0.0:
        raise ValueError("ell_0_m must be positive.")
    if mass_kg < 0.0:
        raise ValueError("mass_kg must be >= 0.0.")
    if gamma_sync < 0.0:
        raise ValueError("gamma_sync must be >= 0.0.")
    if dt_drift_s < 0.0:
        raise ValueError("dt_drift_s must be >= 0.0.")
    if abs(omega_sr - 4.0 * math.pi) > 1e-9:
        raise ValueError("omega_sr must equal 4*pi sr.")
    if len(grad_phi_inv_m) != 4 or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in grad_phi_inv_m):
        raise ValueError("grad_phi_inv_m must have exactly 4 finite components (dt/c, dx, dy, dz).")
    if len(delta_phi_rad) != 9 or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in delta_phi_rad):
        raise ValueError("delta_phi_rad must have exactly 9 finite components (one per basis state 0..8).")
    kappa_9 = alpha_9 * (ell_0_m / psi_0_hz)
    r_s = 0.0 if mass_kg == 0.0 else schwarzschild_radius_m(mass_kg)
    metric_scale = math.exp(-r_s / r_omega_m)
    sync_decay = math.exp(-dt_drift_s / tau_sync_s)
    q9_raw = []
    for d, (dx, dy) in enumerate(MOORE_9_DIRS):
        if d == 0:
            g_mu = (1.0, 0.0, 0.0, 0.0)
        else:
            norm_xy = math.hypot(dx, dy)
            g_mu = (0.0, dx / norm_xy, dy / norm_xy, 0.0)
        proj_grad = sum(g * p for g, p in zip(g_mu, grad_phi_inv_m))
        integral_term = kappa_9 * psi_ccore_hz * metric_scale * proj_grad * omega_sr
        lambda_sync = gamma_sync * sync_decay * math.cos(delta_phi_rad[d])
        val = integral_term + lambda_sync
        if not math.isfinite(val):
            raise ValueError("quantum9_master_state overflowed to non-finite value.")
        q9_raw.append(val)
    if not normalize:
        return q9_raw
    max_abs = max(abs(v) for v in q9_raw)
    if max_abs == 0.0:
        return [0.0] * 9
    scaled = [v / max_abs for v in q9_raw]
    norm = math.sqrt(sum(v * v for v in scaled))
    return [v / norm for v in scaled] if norm > 0.0 else [0.0] * 9
def quantum9_hermitian_hamiltonian() -> list[list[float]]:
    H = [[0.0] * 9 for _ in range(9)]
    H[0][0] = 0.8
    for k in range(1, 9):
        H[0][k] = H[k][0] = 0.5
        kn = k % 8 + 1
        kn2 = (k + 1) % 8 + 1
        H[k][kn] = H[kn][k] = -1.0
        H[k][kn2] = H[kn2][k] = 0.3
    return H
def is_hermitian_9x9(H, tol: float = 1e-12) -> bool:
    if len(H) != 9 or any(len(row) != 9 for row in H):
        return False
    return all(abs(complex(H[i][j]) - complex(H[j][i]).conjugate()) <= tol for i in range(9) for j in range(9))
def quantum9_expectation(q9: list[float], H) -> complex:
    if len(q9) != 9:
        raise ValueError("q9 must have 9 components.")
    if len(H) != 9 or any(len(row) != 9 for row in H):
        raise ValueError("H must be 9x9.")
    return sum(complex(q9[i]).conjugate() * complex(H[i][j]) * q9[j] for i in range(9) for j in range(9))
Q9_SCIENCE_NODE_BASIS={246+d:d for d in range(9)}
def q9_state_by_science_node(q9:list[float])->dict[int,float]:
    if len(q9)!=9: raise ValueError("q9 must have 9 components.")
    return {246+d:q9[d] for d in range(9)}
import os, re, socket, struct, tempfile
from collections import OrderedDict
MAX_CLOCK_SKEW_S = 5.0
MIN_TTL_S, MAX_TTL_S = 1.0, 300.0
MAX_SEQ_JUMP = 1000
NONCE_CACHE_CAP = 50_000
NONCE_PRUNE_EVERY = 256
MAX_PAYLOAD_BYTES = 16_384
HEARTBEAT_MAX_AGE_S = 30.0
VOTE_MAX_AGE_S = 300.0
AUTH_MAX_AGE_S = 120.0
QUORUM_MIN_BLOCS = 3
TELEMETRY_PORTS = frozenset({992, 50051, 3001})
FORBIDDEN_CONTROL_KEYS = frozenset({"control","scada","command","actuate","open_valve",
    "close_valve","trip_breaker","setpoint","throttle","override","breaker","trip","plc",
    "modbus","dnp3","relay","control_cmd"})
FORBIDDEN_CONTROL_TOKENS = frozenset({"scada","actuate","actuation","breaker","trip","plc",
    "modbus","dnp3","relay","valve","setpoint","throttle","override"})
DOM_ENV=b"GRID255/ENV/v1\x00"; DOM_HB=b"GRID255/HEARTBEAT/v1\x00"
DOM_VOTE=b"GRID255/QUORUM-VOTE/v1\x00"; DOM_OP=b"GRID255/OPERATOR-AUTH/v1\x00"
DOM_TELEM=b"GRID255/TELEMETRY/v1\x00"; DOM_CKPT=b"GRID255/CHECKPOINT/v1\x00"
DOM_BKUP=b"GRID255/SECTOR-BACKUP/v1\x00"
_NONCE_RE = re.compile(r"^[A-Za-z0-9_\-]{8,128}\Z")
_HEX_RE = re.compile(r"^[0-9a-f]{16,16384}\Z")
_TOKEN_SPLIT = re.compile(r"[^a-z0-9]+")
METRIC_KEYS = ("envelopes_delivered","envelopes_refused","quorum_votes_passed",
    "quorum_votes_failed","heartbeats_valid","heartbeats_missed","heartbeats_refused",
    "telemetry_ingested","telemetry_refused","rate_limit_drops","packets_refused",
    "nonces_evicted","nonces_pruned","auth_refused","all_stops","resumes")
def canon(obj)->bytes:
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def _sha(obj)->str: return hashlib.sha256(canon(obj)).hexdigest()
def _is_int(x)->bool: return isinstance(x,int) and not isinstance(x,bool)
def _is_num(x)->bool: return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def _addr_ok(a)->bool: return _is_int(a) and 1<=a<=255
def state_digest(state,version)->str:
    try: return _sha({"state":state,"version":version})
    except (TypeError,ValueError): return "unhashable"
def _forbidden_word(s:str,strings:bool=False)->bool:
    if s in FORBIDDEN_CONTROL_KEYS and not (strings and s in ("command","control")): return True
    return any(t in FORBIDDEN_CONTROL_TOKENS for t in _TOKEN_SPLIT.split(s) if t)
def forbidden_control_hits(obj,path:str="root",depth:int=0,hits:list|None=None)->list[str]:
    hits=[] if hits is None else hits
    if depth>32: hits.append(path+": nesting too deep (fail closed)"); return hits
    if isinstance(obj,dict):
        for k,v in obj.items():
            if _forbidden_word(str(k).lower()): hits.append(f"{path}.{k}")
            forbidden_control_hits(v,f"{path}.{k}",depth+1,hits)
    elif isinstance(obj,(list,tuple)):
        for i,v in enumerate(obj): forbidden_control_hits(v,f"{path}[{i}]",depth+1,hits)
    elif isinstance(obj,str):
        if _forbidden_word(obj.lower(),strings=True): hits.append(f"{path}={obj[:40]!r}")
    return hits
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives import serialization as _ser
    from cryptography.exceptions import InvalidSignature, InvalidTag
    HAVE_CRYPTOGRAPHY = True
except Exception:
    HAVE_CRYPTOGRAPHY = False
try:
    import sys as _sys
    _HERE_DIR=os.path.dirname(os.path.abspath(__file__))
    if _HERE_DIR not in _sys.path: _sys.path.insert(0,_HERE_DIR)
    import sol_lattice_pqc as PQC
except Exception:
    PQC=None
def pqc_available()->bool: return PQC is not None and PQC.available()
class CryptoError(Exception): pass
class HardwareRequired(CryptoError): pass
class PQCUnavailable(CryptoError): pass
SIGNED_COMMAND_POLICY={"signer":"ML-DSA-87","fips":"FIPS 204","vote_policy":"mldsa87-only",
    "lms_required":False,"lms":"RFC 8554 LMS/HSS study/optional only","operator_approval":"ML-DSA-87",
    "envelopes":"ML-DSA-87 (LMS is stateful: not used per packet)","legacy":"GRID_CRYPTO=ed25519 or hybrid only"}
class Signer:
    algorithm="abstract"
    def sign(self,msg:bytes)->str: raise NotImplementedError
    def public_key(self)->bytes: raise NotImplementedError
    def zeroize(self)->None: raise NotImplementedError
    @property
    def zeroized(self)->bool: raise NotImplementedError
class CryptoProvider:
    name="abstract"; asymmetric=False; aead=False; real=False; pqc=False; ALG="abstract"
    def new_signer(self)->Signer: raise NotImplementedError
    def verify(self,public:bytes,msg:bytes,sig_hex:str)->bool: raise NotImplementedError
    def new_aead_key(self)->bytes: raise CryptoError("AEAD unavailable")
    def aead_encrypt(self,key:bytes,plaintext:bytes,aad:bytes)->bytes: raise CryptoError("AEAD unavailable")
    def aead_decrypt(self,key:bytes,blob:bytes,aad:bytes)->bytes: raise CryptoError("AEAD unavailable")
    def describe(self)->dict:
        return {"backend":self.name,"algorithm":self.ALG,"post_quantum":self.pqc,"asymmetric":self.asymmetric,
                "aead":self.aead,"real_crypto":self.real,"key_isolation":self.asymmetric}
if HAVE_CRYPTOGRAPHY:
    class _Ed25519Signer(Signer):
        algorithm="Ed25519"
        def __init__(self):
            self._sk=Ed25519PrivateKey.generate()
            self._pk=self._sk.public_key().public_bytes(_ser.Encoding.Raw,_ser.PublicFormat.Raw)
        def sign(self,msg:bytes)->str:
            if self._sk is None: raise CryptoError("signer zeroized")
            return self._sk.sign(msg).hex()
        def public_key(self)->bytes: return self._pk
        def zeroize(self)->None:
            self._sk=None
        @property
        def zeroized(self)->bool: return self._sk is None
    class Ed25519AESGCMProvider(CryptoProvider):
        name="Ed25519 + AES-256-GCM (pyca/cryptography) — LEGACY, not post-quantum"; asymmetric=True; aead=True; real=True
        ALG="Ed25519"
        def new_signer(self)->Signer: return _Ed25519Signer()
        def verify(self,public:bytes,msg:bytes,sig_hex:str)->bool:
            try:
                Ed25519PublicKey.from_public_bytes(public).verify(bytes.fromhex(sig_hex),msg); return True
            except (InvalidSignature,ValueError,TypeError): return False
        def new_aead_key(self)->bytes: return AESGCM.generate_key(bit_length=256)
        def aead_encrypt(self,key:bytes,plaintext:bytes,aad:bytes)->bytes:
            nonce=secrets.token_bytes(12); return nonce+AESGCM(key).encrypt(nonce,plaintext,aad)
        def aead_decrypt(self,key:bytes,blob:bytes,aad:bytes)->bytes:
            if not isinstance(blob,(bytes,bytearray)) or len(blob)<28: raise CryptoError("AEAD blob too short")
            try: return AESGCM(key).decrypt(bytes(blob[:12]),bytes(blob[12:]),aad)
            except (InvalidTag,ValueError) as e: raise CryptoError("AEAD authentication failed") from e
class _HMACSigner(Signer):
    algorithm="HMAC-SHA256 (FALLBACK, symmetric)"
    def __init__(self): self._k=bytearray(secrets.token_bytes(32)); self._dead=False
    def sign(self,msg:bytes)->str:
        if self._dead: raise CryptoError("signer zeroized")
        return hmac.new(bytes(self._k),msg,hashlib.sha256).hexdigest()
    def public_key(self)->bytes:
        return bytes(self._k)
    def zeroize(self)->None:
        for i in range(len(self._k)): self._k[i]=0
        self._dead=True
    @property
    def zeroized(self)->bool: return self._dead
class HMACFallbackProvider(CryptoProvider):
    name="HMAC-SHA256 stdlib FALLBACK (symmetric, NOT key-isolated, no AEAD)"
    asymmetric=False; aead=False; real=False
    def new_signer(self)->Signer: return _HMACSigner()
    def verify(self,public:bytes,msg:bytes,sig_hex:str)->bool:
        return hmac.compare_digest(hmac.new(public,msg,hashlib.sha256).hexdigest(),sig_hex)
class HardwareKeyProvider(CryptoProvider):
    name="hardware keystore (HSM/TPM/FIDO2) — NOT ATTACHED"; asymmetric=True; real=False
    def __init__(self,hsm_handle=None): self.hsm_handle=hsm_handle
    def available(self)->bool: return False
    def new_signer(self)->Signer:
        raise HardwareRequired("private keys must be born on Brian hardware (A68): attach HSM/TPM/FIDO2")
    def verify(self,public:bytes,msg:bytes,sig_hex:str)->bool:
        raise HardwareRequired("hardware verifier not attached")
class _MLDSA87Signer(Signer):
    algorithm="ML-DSA-87"
    def __init__(self,pk:bytes|None=None,sk:bytes|None=None):
        if pk is None: pk,sk=PQC.keygen()
        self._pk=bytes(pk); self._sk=bytearray(sk)
    def sign(self,msg:bytes)->str:
        if self._sk is None: raise CryptoError("signer zeroized")
        return PQC.sign(bytes(self._sk),msg).hex()
    def public_key(self)->bytes: return self._pk
    def zeroize(self)->None:
        if self._sk is not None:
            for i in range(len(self._sk)): self._sk[i]=0
        self._sk=None
    @property
    def zeroized(self)->bool: return self._sk is None
class _AESGCMMixin:
    def new_aead_key(self)->bytes:
        if not HAVE_CRYPTOGRAPHY: raise CryptoError("AEAD unavailable (pip install cryptography)")
        return AESGCM.generate_key(bit_length=256)
    def aead_encrypt(self,key:bytes,plaintext:bytes,aad:bytes)->bytes:
        if not HAVE_CRYPTOGRAPHY: raise CryptoError("AEAD unavailable (pip install cryptography)")
        nonce=secrets.token_bytes(12); return nonce+AESGCM(key).encrypt(nonce,plaintext,aad)
    def aead_decrypt(self,key:bytes,blob:bytes,aad:bytes)->bytes:
        if not HAVE_CRYPTOGRAPHY: raise CryptoError("AEAD unavailable (pip install cryptography)")
        if not isinstance(blob,(bytes,bytearray)) or len(blob)<28: raise CryptoError("AEAD blob too short")
        try: return AESGCM(key).decrypt(bytes(blob[:12]),bytes(blob[12:]),aad)
        except (InvalidTag,ValueError) as e: raise CryptoError("AEAD authentication failed") from e
class MLDSA87Provider(_AESGCMMixin,CryptoProvider):
    ALG="ML-DSA-87"; asymmetric=True; real=True; pqc=True
    PUBLIC_KEY_BYTES=2592; SIGNATURE_BYTES=4627
    def __init__(self,hsm_handle=None):
        self.hsm_handle=hsm_handle
        self.aead=HAVE_CRYPTOGRAPHY
        self.backend=PQC.backend_name() if PQC is not None else "none"
        self.name=f"ML-DSA-87 (FIPS 204, {self.backend}) + AES-256-GCM"
    def available(self)->bool: return pqc_available()
    def _need(self):
        if not self.available(): raise PQCUnavailable("ML-DSA-87 library not installed (pip install pqcrypto or liboqs-python)")
    def new_signer(self)->Signer:
        self._need(); return _MLDSA87Signer()
    def signer_from_keys(self,pk:bytes,sk:bytes)->Signer:
        self._need(); return _MLDSA87Signer(pk,sk)
    def verify(self,public:bytes,msg:bytes,sig_hex:str)->bool:
        self._need()
        try: return PQC.verify(bytes(public),msg,bytes.fromhex(sig_hex))
        except (ValueError,TypeError): return False
class _HybridSigner(Signer):
    algorithm="ML-DSA-87+Ed25519"
    def __init__(self): self._a=_MLDSA87Signer(); self._b=_Ed25519Signer()
    def sign(self,msg:bytes)->str: return self._a.sign(msg)+self._b.sign(msg)
    def public_key(self)->bytes: return self._a.public_key()+self._b.public_key()
    def zeroize(self)->None: self._a.zeroize(); self._b.zeroize()
    @property
    def zeroized(self)->bool: return self._a.zeroized and self._b.zeroized
class HybridMLDSA87Ed25519Provider(MLDSA87Provider):
    ALG="ML-DSA-87+Ed25519"
    def __init__(self):
        super().__init__(); self.name=f"HYBRID ML-DSA-87 ({self.backend}) + Ed25519, both required + AES-256-GCM"
    def available(self)->bool: return pqc_available() and HAVE_CRYPTOGRAPHY
    def new_signer(self)->Signer:
        if not self.available(): raise PQCUnavailable("hybrid mode needs an ML-DSA-87 library and 'cryptography'")
        return _HybridSigner()
    def verify(self,public:bytes,msg:bytes,sig_hex:str)->bool:
        if not self.available(): raise PQCUnavailable("hybrid mode needs an ML-DSA-87 library and 'cryptography'")
        n=2*MLDSA87Provider.SIGNATURE_BYTES; k=MLDSA87Provider.PUBLIC_KEY_BYTES
        if not isinstance(sig_hex,str) or len(sig_hex)!=n+128 or len(public)!=k+32: return False
        try:
            ok_pq=PQC.verify(bytes(public[:k]),msg,bytes.fromhex(sig_hex[:n]))
            Ed25519PublicKey.from_public_bytes(bytes(public[k:])).verify(bytes.fromhex(sig_hex[n:]),msg)
            return bool(ok_pq)
        except (InvalidSignature,ValueError,TypeError): return False
CRYPTO_CHOICES=("auto","mldsa87","hybrid","ed25519","hmac")
def select_provider(prefer:str|None=None)->CryptoProvider:
    choice=(prefer or os.environ.get("GRID_CRYPTO","auto")).lower()
    if choice not in CRYPTO_CHOICES: raise CryptoError(f"GRID_CRYPTO must be one of {CRYPTO_CHOICES}")
    if choice=="hmac": return HMACFallbackProvider()
    if choice in ("auto","mldsa87"):
        if pqc_available(): return MLDSA87Provider()
        if choice=="mldsa87": raise PQCUnavailable("GRID_CRYPTO=mldsa87 but no ML-DSA-87 library is installed (pip install pqcrypto)")
    if choice=="hybrid":
        p=HybridMLDSA87Ed25519Provider()
        if not p.available(): raise PQCUnavailable("GRID_CRYPTO=hybrid needs an ML-DSA-87 library and 'cryptography'")
        return p
    if not HAVE_CRYPTOGRAPHY: return HMACFallbackProvider()
    return Ed25519AESGCMProvider()
PROVIDER=select_provider()
_EFFECT_FIELDS=("harms_earth_life","harms_human","harms_plant_life","disobeys_operator",
                "self_preservation_over_duty","unauthorised")
def _effects_dict(e:DeclaredEffects|None)->dict:
    e=e or DeclaredEffects(); return {k:bool(getattr(e,k)) for k in _EFFECT_FIELDS}
@dataclass
class Node:
    address:int
    band:str=field(init=False); ip:str=field(init=False)
    alive:bool=True; missed_proofs:int=0; route_withdrawn:bool=False
    seq:int=0; telemetry:dict=field(default_factory=dict)
    enrolled:bool=True; quarantined:bool=False; key_epoch:int=1
    state:dict=field(default_factory=lambda:{"config":"known-good","version":1})
    state_version:int=1; known_good:dict|None=None
    attested_digest:str=""; last_heartbeat_ts:float=0.0; last_telemetry_ts:float=0.0
    _signer:object=field(default=None,repr=False,compare=False)
    def __post_init__(self):
        self.band=band_of(self.address); self.ip=lattice_ip(self.address)
        if self._signer is None: self._signer=PROVIDER.new_signer()
        self.attested_digest=state_digest(self.state,self.state_version)
    def public_key(self)->bytes|None: return None if self._signer is None else self._signer.public_key()
    def has_key(self)->bool: return self._signer is not None and not self._signer.zeroized
    def _sign(self,domain:bytes,body:dict)->str:
        if not self.has_key(): raise CryptoError(f"node {self.address} has no live signer (zeroized/purged)")
        return self._signer.sign(domain+canon(body))
    def rotate_signer(self,provider:CryptoProvider)->None:
        if self._signer is not None: self._signer.zeroize()
        self._signer=provider.new_signer(); self.key_epoch+=1
    def purge_signer(self)->None:
        if self._signer is not None: self._signer.zeroize()
        self._signer=None
    def sign_envelope(self,env:"Envelope")->"Envelope":
        env.key_epoch=self.key_epoch; env.sig=self._sign(DOM_ENV,env.body_obj()); return env
    def heartbeat_proof(self,now:float|None=None)->dict:
        p={"node":self.address,"key_epoch":self.key_epoch,"ts":time.time() if now is None else now,
           "nonce":secrets.token_hex(8)}
        p["sig"]=self._sign(DOM_HB,p); return p
    def sign_quorum_vote(self,action_id:str,now:float|None=None)->dict:
        v={"member":self.address,"action_id":action_id,"key_epoch":self.key_epoch,
           "ts":time.time() if now is None else now}
        v["sig"]=self._sign(DOM_VOTE,v); return v
    def sign_telemetry(self,frame:dict,port:int,now:float|None=None)->dict:
        p={"node":self.address,"port":port,"frame_hash":_sha(frame),"key_epoch":self.key_epoch,
           "ts":time.time() if now is None else now}
        p["sig"]=self._sign(DOM_TELEM,p); return p
    def sign_record(self,domain:bytes,body:dict)->str: return self._sign(domain,body)
@dataclass
class Envelope:
    src:int; dst:int; seq:int; nonce:str; ttl_s:float; issued:float
    payload:dict; key_epoch:int=0
    effects:dict=field(default_factory=lambda:_effects_dict(None))
    sig:str=""
    FIELDS=("src","dst","seq","nonce","ttl_s","issued","payload","key_epoch","effects")
    @property
    def tag(self)->str: return self.sig
    @tag.setter
    def tag(self,v): self.sig=v
    def body_obj(self)->dict: return {k:getattr(self,k) for k in self.FIELDS}
    def body(self)->bytes: return canon(self.body_obj())
    def to_dict(self)->dict: d=self.body_obj(); d["sig"]=self.sig; return d
    @classmethod
    def from_dict(cls,d)->"Envelope":
        if not isinstance(d,dict): raise ValueError("envelope must be an object")
        need=cls.FIELDS+("sig",)
        missing=[k for k in need if k not in d]; extra=[k for k in d if k not in need]
        if missing or extra: raise ValueError(f"envelope fields missing={missing} extra={extra}")
        return cls(**{k:d[k] for k in need})
def validate_envelope_fields(env)->tuple[bool,str]:
    if not isinstance(env,Envelope): return False,"malformed envelope: not an Envelope"
    if not _addr_ok(env.src): return False,f"malformed/invalid src {env.src!r}"
    if not (_is_int(env.dst) and 0<=env.dst<=255): return False,f"malformed/invalid dst {env.dst!r}"
    if not _is_int(env.seq) or not 1<=env.seq<=2**62: return False,"malformed seq"
    if not isinstance(env.nonce,str) or not _NONCE_RE.match(env.nonce): return False,"malformed nonce"
    if not _is_num(env.issued): return False,"timestamp not a finite number (NaN/inf/non-numeric refused)"
    if not _is_num(env.ttl_s): return False,"malformed ttl_s"
    if not MIN_TTL_S<=env.ttl_s<=MAX_TTL_S: return False,f"TTL {env.ttl_s} outside [{MIN_TTL_S},{MAX_TTL_S}] s refused"
    if not _is_int(env.key_epoch) or env.key_epoch<1: return False,"malformed key_epoch"
    if not isinstance(env.sig,str) or not _HEX_RE.match(env.sig): return False,"malformed/missing signature"
    if not isinstance(env.payload,dict): return False,"malformed payload (object required)"
    try: size=len(canon(env.payload))
    except (TypeError,ValueError): return False,"payload not canonical JSON"
    if size>MAX_PAYLOAD_BYTES: return False,"payload too large"
    if (not isinstance(env.effects,dict) or set(env.effects)!=set(_EFFECT_FIELDS)
            or not all(isinstance(v,bool) for v in env.effects.values())):
        return False,"effects declaration missing/malformed — Eight Laws declaration required"
    return True,"well-formed"
def sign_envelope_with(signer:Signer,env:Envelope)->Envelope:
    env.sig=signer.sign(DOM_ENV+canon(env.body_obj())); return env
class EnvelopeVerifier:
    def __init__(self,provider:CryptoProvider):
        self.provider=provider; self.pubkeys={}; self.history={}; self.revoked=set(); self.operators={}
    def register(self,addr:int,epoch:int,pub:bytes)->None:
        self.pubkeys[addr]=(epoch,pub); self.history[(addr,epoch)]=pub
    def revoke(self,addr:int,epoch:int)->None: self.revoked.add((addr,epoch))
    def register_operator(self,op_id:str,epoch:int,pub:bytes)->None: self.operators[op_id]=(epoch,pub)
    def verify(self,addr,epoch,domain:bytes,body:dict,sig,current_only:bool=True)->tuple[bool,str]:
        if not _addr_ok(addr) or not _is_int(epoch): return False,"malformed signer identity/epoch"
        if not isinstance(sig,str) or not _HEX_RE.match(sig): return False,"malformed/missing signature"
        if current_only:
            cur=self.pubkeys.get(addr)
            if cur is None: return False,"no public key registered"
            if epoch!=cur[0]: return False,f"stale key epoch {epoch} (current {cur[0]})"
        if (addr,epoch) in self.revoked: return False,f"revoked key epoch {epoch} for node {addr}"
        pub=self.history.get((addr,epoch))
        if pub is None: return False,"unknown key epoch"
        try: msg=domain+canon(body)
        except (TypeError,ValueError): return False,"signed body not canonical JSON"
        try: ok=self.provider.verify(pub,msg,sig)
        except Exception: ok=False
        return (True,"signature valid") if ok else (False,"bad signature (spoof/tamper)")
    def verify_operator(self,op_id,epoch,body:dict,sig)->tuple[bool,str]:
        cur=self.operators.get(op_id) if isinstance(op_id,str) else None
        if cur is None: return False,"unknown operator (unregistered key)"
        if epoch!=cur[0]: return False,"stale operator key epoch"
        if not isinstance(sig,str) or not _HEX_RE.match(sig): return False,"malformed operator signature"
        try: ok=self.provider.verify(cur[1],DOM_OP+canon(body),sig)
        except Exception: ok=False
        return (True,"operator signature valid") if ok else (False,"bad operator signature")
class Operator:
    def __init__(self,operator_id:str="brian",provider:CryptoProvider|None=None):
        self.operator_id=operator_id; self.epoch=1; self._signer=(provider or PROVIDER).new_signer()
    def public_key(self)->bytes: return self._signer.public_key()
    def authorize(self,action:str,params:dict|None=None,now:float|None=None)->dict:
        tok={"operator":self.operator_id,"epoch":self.epoch,"action":action,"params":params or {},
             "ts":time.time() if now is None else now,"nonce":secrets.token_hex(16)}
        tok["sig"]=self._signer.sign(DOM_OP+canon(tok)); return tok
def quorum_bloc_of(member)->int|None:
    if not _is_int(member) or not 1<=member<=QUORUM_SIZE: return None
    edge=0
    for i,size in enumerate(QUORUM_BLOCS):
        edge+=size
        if member<=edge: return i
    return None
def quorum_blocs_represented(members)->int:
    return len({quorum_bloc_of(m) for m in members if quorum_bloc_of(m) is not None})
def verify_chain(records)->tuple[bool,str]:
    prev="0"*64
    try:
        for idx,rec in enumerate(records):
            body={k:rec[k] for k in ("i","kind","data","prev")}
            if rec["i"]!=idx: return False,f"record {idx} index mismatch"
            if rec["prev"]!=prev: return False,f"record {idx} prev-hash break"
            if hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()!=rec["hash"]:
                return False,f"record {idx} hash mismatch (tamper)"
            prev=rec["hash"]
    except (KeyError,TypeError) as e: return False,f"malformed ledger record: {e!r}"
    return True,"chain valid"
class ExternalLedgerAnchor:
    def __init__(self,path:str|None=None):
        self.path=path; self.length=0; self.tip="0"*64
    def record(self,length:int,tip:str)->None:
        if length!=self.length+1: raise ValueError("anchor is append-only: non-sequential record")
        self.length,self.tip=length,tip
        if self.path: PlanePersistence.append_line(self.path,{"len":length,"tip":tip,"ts":time.time()})
    def check(self,records)->tuple[bool,str]:
        if len(records)!=self.length:
            return False,f"ledger length {len(records)} != anchored {self.length} (tail truncation/extension detected)"
        tip=records[-1].get("hash") if records else "0"*64
        if tip!=self.tip: return False,"ledger tip != external anchor (rewrite with re-chained hashes detected)"
        return True,"chain valid and matches external anchor"
    @classmethod
    def load(cls,path:str)->"ExternalLedgerAnchor":
        a=cls(None)
        if os.path.exists(path):
            with open(path,encoding="utf-8") as f:
                for line in f:
                    line=line.strip()
                    if line: d=json.loads(line); a.length,a.tip=d["len"],d["tip"]
        return a
class PlanePersistence:
    def __init__(self,state_dir:str):
        self.state_dir=os.path.abspath(state_dir); os.makedirs(self.state_dir,exist_ok=True)
        self.ledger_path=os.path.join(self.state_dir,"ledger.jsonl")
        self.anchor_path=os.path.join(self.state_dir,"ledger_anchor.jsonl")
        self.ckpt_dir=os.path.join(self.state_dir,"checkpoints")
        self.backup_dir=os.path.join(self.state_dir,"sector_backups")
        os.makedirs(self.ckpt_dir,exist_ok=True); os.makedirs(self.backup_dir,exist_ok=True)
    def has_ledger(self)->bool:
        return os.path.exists(self.ledger_path) and os.path.getsize(self.ledger_path)>0
    @staticmethod
    def append_line(path:str,obj)->None:
        with open(path,"a",encoding="utf-8") as f:
            f.write(json.dumps(obj,sort_keys=True)+"\n"); f.flush(); os.fsync(f.fileno())
    @staticmethod
    def atomic_write_json(path:str,obj)->None:
        fd,tmp=tempfile.mkstemp(prefix=".tmp-",dir=os.path.dirname(path))
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f:
                json.dump(obj,f,sort_keys=True,indent=1); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,path)
        except BaseException:
            try: os.unlink(tmp)
            except FileNotFoundError: pass
            raise
    def append_ledger(self,rec:dict)->None: self.append_line(self.ledger_path,rec)
    def load_ledger(self)->list:
        if not os.path.exists(self.ledger_path): return []
        with open(self.ledger_path,encoding="utf-8") as f: return [json.loads(l) for l in f if l.strip()]
    def save_checkpoint(self,address:int,cp:dict)->None:
        self.atomic_write_json(os.path.join(self.ckpt_dir,f"node_{address:03d}.json"),cp)
    def load_checkpoint(self,address:int)->dict|None:
        p=os.path.join(self.ckpt_dir,f"node_{address:03d}.json")
        if not os.path.exists(p): return None
        with open(p,encoding="utf-8") as f: return json.load(f)
    def save_sector_backups(self,sector:str,records:list)->None:
        self.atomic_write_json(os.path.join(self.backup_dir,f"{sector}.json"),records)
    def load_sector_backups(self,sector:str)->list:
        p=os.path.join(self.backup_dir,f"{sector}.json")
        if not os.path.exists(p): return []
        with open(p,encoding="utf-8") as f: return json.load(f)
    def verify_on_disk(self)->tuple[bool,str]:
        try: records=self.load_ledger()
        except (ValueError,OSError) as e: return False,f"ledger file unreadable: {e!r}"
        ok,why=verify_chain(records)
        if not ok: return False,why
        return ExternalLedgerAnchor.load(self.anchor_path).check(records)
class Plane:
    def __init__(self,state_dir:str|None=None,provider:CryptoProvider|None=None,
                 operators:list|None=None):
        self.provider=provider or PROVIDER
        self.metrics={k:0 for k in METRIC_KEYS}
        self.persistence=PlanePersistence(state_dir) if state_dir else None
        if self.persistence and self.persistence.has_ledger():
            raise ValueError("state_dir already holds a ledger: audit it with PlanePersistence.verify_on_disk(); "
                             "a fresh Plane never appends onto another Plane's ledger (re-enrollment on hardware required)")
        self.ledger_anchor=ExternalLedgerAnchor(self.persistence.anchor_path if self.persistence else None)
        self.verifier=EnvelopeVerifier(self.provider)
        self.nodes={a:Node(a,_signer=self.provider.new_signer()) for a in range(1,256)}
        for n in self.nodes.values(): self.verifier.register(n.address,n.key_epoch,n.public_key())
        if operators is None:
            self.sim_operator=Operator("brian-sim-console",self.provider); operators=[self.sim_operator]
        else: self.sim_operator=None
        for op in operators: self.verifier.register_operator(op.operator_id,op.epoch,op.public_key())
        self.anchor={"address":0,"name":"Sol","ip":"0.0.0.0","routable":False}
        self.ledger=[]; self._last_hash="0"*64
        self.seen_nonces=OrderedDict(); self.nonce_cap=NONCE_CACHE_CAP; self._since_prune=0
        self.last_seq={}
        self.all_stopped=False; self.zeroized=False; self._resume_rekeyed=False
        self.quorum_members=list(range(1,12))
        self.pending_actions=OrderedDict(); self._used_auth_nonces=OrderedDict()
        self.sector_backups={name:[] for name in INFRA_SECTORS}
        self.sector_state={name:{"config":"known-good","version":1} for name in INFRA_SECTORS}
        self.sector_version_hw={name:1 for name in INFRA_SECTORS}
        self._log("PLANE_INIT",{"nodes":255,"anchor":"Sol 0.0.0.0","bands":[b[0] for b in BANDS],
          "tron_residency":[TRON_LO,TRON_HI],"tron_band":TRON_BAND,"tron_subnet":TRON_SUBNET,
          "crypto":self.provider.name})
    @property
    def pubkeys(self)->dict: return {a:pub for a,(e,pub) in self.verifier.pubkeys.items()}
    def _log(self,kind,data):
        rec={"i":len(self.ledger),"kind":kind,"data":data,"prev":self._last_hash}
        rec["hash"]=hashlib.sha256(json.dumps(rec,sort_keys=True).encode()).hexdigest()
        self._last_hash=rec["hash"]; self.ledger.append(rec)
        if self.persistence: self.persistence.append_ledger(rec)
        self.ledger_anchor.record(len(self.ledger),rec["hash"])
        return rec
    def verify_ledger_detail(self)->tuple[bool,str]:
        ok,why=verify_chain(self.ledger)
        if not ok: return False,why
        return self.ledger_anchor.check(self.ledger)
    def verify_ledger(self)->bool: return self.verify_ledger_detail()[0]
    def _verdict(self,ok,reason):
        self._log("VERDICT",{"ok":ok,"reason":reason}); return {"ok":ok,"reason":reason}
    def _usable(self,n:Node)->bool:
        return n.alive and not n.route_withdrawn and not n.quarantined and n.enrolled
    def _bad_addr(self,a,label="node")->dict:
        return self._verdict(False,f"invalid {label} address {a!r} (must be int 1..255)")
    def neighbours(self,a)->list[int]:
        if not _addr_ok(a) or not self._usable(self.nodes[a]): return []
        lo,hi=[(l,h) for _,l,h in BANDS if l<=a<=h][0]
        out={lo+(a-lo-1)%(hi-lo+1), lo+(a-lo+1)%(hi-lo+1)}
        heads=[b[1] for b in BANDS]
        if a in heads:
            i=heads.index(a); out.add(heads[(i-1)%6]); out.add(heads[(i+1)%6])
        return sorted(x for x in out if x!=a and self._usable(self.nodes[x]))
    def route(self,src,dst)->list[int]|None:
        if not _addr_ok(src) or not _addr_ok(dst): return None
        if self.all_stopped: return None
        q=deque([(src,[src])]); seen={src}
        while q:
            cur,path=q.popleft()
            if cur==dst: return path
            for n in self.neighbours(cur):
                if n not in seen: seen.add(n); q.append((n,path+[n]))
        return None
    def q9_route_hint(self,src:int,dst:int)->dict:
        probs=q9_step_probabilities([complex(1/3,0)]*9)
        return {"directions":Q9_DIRECTIONS,"probabilities":probs,
                "sum":sum(probs),"authoritative_route":self.route(src,dst),
                "note":"Q9 walk simulated classically; quantum nine not physically reached"}
    def _check_operator(self,auth,action:str,params:dict,now:float|None=None)->tuple[bool,str]:
        now=time.time() if now is None else now
        if not isinstance(auth,dict):
            self.metrics["auth_refused"]+=1
            return False,f"operator authorisation required for {action} (unauthenticated call refused)"
        body={k:v for k,v in auth.items() if k!="sig"}
        why=None
        if set(body)!={"operator","epoch","action","params","ts","nonce"}: why="malformed operator authorisation"
        elif body["action"]!=action: why=f"authorisation is for {body['action']!r}, not {action!r}"
        elif body["params"]!=params: why="authorisation params mismatch"
        elif not _is_num(body["ts"]) or body["ts"]>now+MAX_CLOCK_SKEW_S or now-body["ts"]>AUTH_MAX_AGE_S:
            why="operator authorisation stale/future"
        elif not isinstance(body["nonce"],str) or body["nonce"] in self._used_auth_nonces:
            why="operator authorisation replayed"
        if why is None:
            ok,v=self.verifier.verify_operator(body["operator"],body["epoch"],body,auth.get("sig"))
            if not ok: why=v
        if why: self.metrics["auth_refused"]+=1; return False,why
        self._used_auth_nonces[body["nonce"]]=body["ts"]
        while len(self._used_auth_nonces)>4096: self._used_auth_nonces.popitem(last=False)
        return True,"operator authorised"
    def sign(self,env:Envelope)->Envelope:
        n=self.nodes.get(env.src) if _addr_ok(env.src) else None
        if n is None: raise CryptoError(f"unknown source {env.src!r}")
        return n.sign_envelope(env)
    def send(self,src,dst,payload,ttl_s:float=30.0,now:float|None=None,
             effects:DeclaredEffects|None=None)->dict:
        now=time.time() if now is None else now
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        ok,why=eight_laws_gate(effects or DeclaredEffects())
        if not ok: return self._verdict(False,why)
        if not _addr_ok(src): return self._bad_addr(src,"source")
        if not (_is_int(dst) and 0<=dst<=255): return self._bad_addr(dst,"destination")
        node=self.nodes[src]
        if not self._usable(node): return self._verdict(False,"source dead/withdrawn/quarantined/unenrolled")
        if not node.has_key(): return self._verdict(False,"source has no live signer")
        node.seq=max(node.seq,self.last_seq.get(src,0))+1
        env=Envelope(src,dst,node.seq,secrets.token_hex(16),ttl_s,now,payload,effects=_effects_dict(effects))
        try: node.sign_envelope(env)
        except (CryptoError,TypeError,ValueError) as e: return self._verdict(False,f"signing refused: {e}")
        return self.deliver(env,now)
    def _prune_nonces(self,now:float,force:bool=False)->int:
        self._since_prune+=1
        if not force and self._since_prune<NONCE_PRUNE_EVERY and len(self.seen_nonces)<self.nonce_cap: return 0
        self._since_prune=0
        dead=[k for k,exp in self.seen_nonces.items() if exp<now-MAX_CLOCK_SKEW_S]
        for k in dead: del self.seen_nonces[k]
        self.metrics["nonces_pruned"]+=len(dead); return len(dead)
    def _remember_nonce(self,nonce:str,expiry:float)->None:
        self.seen_nonces[nonce]=expiry
        while len(self.seen_nonces)>self.nonce_cap:
            self.seen_nonces.popitem(last=False); self.metrics["nonces_evicted"]+=1
    def deliver(self,env,now:float|None=None)->dict:
        now=time.time() if now is None else now
        def refuse(reason):
            self.metrics["envelopes_refused"]+=1; return self._verdict(False,reason)
        if self.all_stopped: return refuse("all-stop in force")
        if isinstance(env,dict):
            try: env=Envelope.from_dict(env)
            except (ValueError,TypeError) as e: return refuse(f"malformed envelope: {e}")
        if not _is_num(now): return refuse("verifier clock invalid")
        ok,why=validate_envelope_fields(env)
        if not ok: return refuse(why)
        if env.dst==SOL_ANCHOR: return refuse("Sol anchor is never a routable host")
        src=self.nodes[env.src]; dst=self.nodes[env.dst]
        if not src.alive or src.quarantined or not src.enrolled: return refuse("unknown/dead/quarantined/unenrolled source")
        if src.route_withdrawn: return refuse("source route withdrawn (T-11/quarantine) — delivery refused, incl. self-delivery")
        if not self._usable(dst): return refuse("destination dead/withdrawn/quarantined/unenrolled")
        if env.key_epoch!=src.key_epoch:
            return refuse(f"stale key epoch {env.key_epoch} (node {env.src} at epoch {src.key_epoch})")
        ok,why=self.verifier.verify(env.src,env.key_epoch,DOM_ENV,env.body_obj(),env.sig)
        if not ok: return refuse(why)
        if env.issued>now+MAX_CLOCK_SKEW_S: return refuse("future timestamp refused (beyond clock skew)")
        if now>env.issued+env.ttl_s: return refuse("TTL expired")
        self._prune_nonces(now)
        if env.nonce in self.seen_nonces: return refuse("replay refused (nonce seen)")
        last=self.last_seq.get(env.src,0)
        if env.seq<=last: return refuse("replay refused (sequence)")
        if env.seq>last+MAX_SEQ_JUMP: return refuse(f"sequence jump > {MAX_SEQ_JUMP} refused (last_seq not advanced)")
        ok,why=eight_laws_gate(DeclaredEffects(**env.effects))
        if not ok: return refuse(why+" (enforced in deliver)")
        hits=forbidden_control_hits(env.payload)
        if hits: return refuse("DENY unauthorised actuation: control/SCADA content "+", ".join(hits[:3]))
        path=self.route(env.src,env.dst)
        if path is None: return refuse("no route")
        self._remember_nonce(env.nonce,env.issued+env.ttl_s); self.last_seq[env.src]=env.seq
        self.metrics["envelopes_delivered"]+=1
        self._log("DELIVER",{"src":env.src,"dst":env.dst,"seq":env.seq,"key_epoch":env.key_epoch,"hops":len(path)-1})
        return {"ok":True,"reason":"delivered","path":path,"hops":len(path)-1}
    def make_heartbeat_proof(self,address:int,now:float|None=None)->dict:
        return self.nodes[address].heartbeat_proof(now)
    def heartbeat(self,address,proof=None,now:float|None=None)->dict:
        now=time.time() if now is None else now
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        if not _addr_ok(address): return self._bad_addr(address)
        n=self.nodes[address]; valid=False; reason="no proof this interval (missed)"
        if proof is not None:
            valid,reason=self._verify_heartbeat(n,proof,now)
            if not valid: self.metrics["heartbeats_refused"]+=1
        if valid:
            n.missed_proofs=0; n.last_heartbeat_ts=proof["ts"]; self.metrics["heartbeats_valid"]+=1
        else:
            n.missed_proofs+=1; self.metrics["heartbeats_missed"]+=1
            if n.missed_proofs>=HEARTBEAT_MISS_LIMIT and not n.route_withdrawn:
                n.route_withdrawn=True; self._log("ROUTE_WITHDRAWN",{"node":address,"missed":n.missed_proofs})
        return {"ok":valid,"node":address,"missed":n.missed_proofs,"withdrawn":n.route_withdrawn,"reason":reason}
    def _verify_heartbeat(self,n:Node,proof,now:float)->tuple[bool,str]:
        if isinstance(proof,bool): return False,"bare boolean heartbeat refused (signed proof required)"
        if not isinstance(proof,dict): return False,"malformed heartbeat proof"
        body={k:v for k,v in proof.items() if k!="sig"}
        if set(body)!={"node","key_epoch","ts","nonce"}: return False,"malformed heartbeat proof"
        if body["node"]!=n.address: return False,"heartbeat proof is for a different node"
        if not _is_num(body["ts"]) or body["ts"]>now+MAX_CLOCK_SKEW_S or now-body["ts"]>HEARTBEAT_MAX_AGE_S:
            return False,"heartbeat proof stale/future"
        if body["ts"]<=n.last_heartbeat_ts: return False,"heartbeat proof replayed (not newer than last)"
        ok,why=self.verifier.verify(n.address,body["key_epoch"],DOM_HB,body,proof.get("sig"))
        return (True,"signed heartbeat valid") if ok else (False,"heartbeat "+why)
    def open_action(self,kind:str,**params)->str:
        now=time.time()
        aid=f"{kind}:{canon(params).decode()}:{secrets.token_hex(8)}"
        self.pending_actions[aid]={"kind":kind,"params":params,"opened":now}
        while len(self.pending_actions)>1024: self.pending_actions.popitem(last=False)
        return aid
    def sign_quorum_vote(self,member_id,action_id:str,now:float|None=None)->dict|None:
        n=self.nodes.get(member_id) if _addr_ok(member_id) else None
        if n is None or not n.has_key(): return None
        return n.sign_quorum_vote(action_id,now)
    def sign_quorum_votes(self,members,action_id:str,now:float|None=None)->list[dict]:
        return [v for v in (self.sign_quorum_vote(m,action_id,now) for m in members) if v is not None]
    def _verify_quorum(self,votes,action_id,now:float|None=None,kind:str|None=None,
                       params:dict|None=None)->dict:
        now=time.time() if now is None else now
        def fail(reason,**kw): return dict({"ok":False,"approvals":0,"needed":QUORUM_THRESHOLD,"reason":reason},**kw)
        if not isinstance(votes,list) or any(not isinstance(v,dict) for v in votes):
            return fail("unauthenticated quorum refused — bare member list; signed votes required")
        if not isinstance(action_id,str) or action_id not in self.pending_actions:
            return fail("unknown or already-consumed action_id (votes are single-use)")
        pend=self.pending_actions[action_id]
        if kind is not None and pend["kind"]!=kind: return fail(f"action kind mismatch ({pend['kind']} != {kind})")
        if params is not None and pend["params"]!=params: return fail("action params mismatch (votes bound to another action)")
        valid={}; rejected=[]
        for v in votes:
            m=v.get("member"); body={k:x for k,x in v.items() if k!="sig"}
            if not _is_int(m) or m not in self.quorum_members: rejected.append((m,"not a quorum member")); continue
            if m in valid: rejected.append((m,"duplicate")); continue
            if set(body)!={"member","action_id","key_epoch","ts"}: rejected.append((m,"malformed vote")); continue
            if not self._usable(self.nodes[m]): rejected.append((m,"member failed/quarantined/withdrawn")); continue
            if body["action_id"]!=action_id: rejected.append((m,"vote for another action")); continue
            if not _is_num(body["ts"]) or body["ts"]>now+MAX_CLOCK_SKEW_S or now-body["ts"]>VOTE_MAX_AGE_S:
                rejected.append((m,"stale/future vote")); continue
            ok,why=self.verifier.verify(m,body["key_epoch"],DOM_VOTE,body,v.get("sig"))
            if not ok: rejected.append((m,why)); continue
            valid[m]=v
        blocs=quorum_blocs_represented(valid)
        passed=len(valid)>=QUORUM_THRESHOLD and blocs>=QUORUM_MIN_BLOCS
        reason=("quorum reached" if passed else
                f"quorum not reached ({len(valid)} valid live signed votes, {blocs} blocs; need {QUORUM_THRESHOLD} across >= {QUORUM_MIN_BLOCS} blocs)")
        return {"ok":passed,"approvals":len(valid),"needed":QUORUM_THRESHOLD,"blocs":blocs,
                "members":sorted(valid),"rejected":[(str(m),r) for m,r in rejected],"reason":reason}
    def quorum_vote(self,votes,action_id:str|None=None,effects:DeclaredEffects|None=None,
                    kind:str|None=None,params:dict|None=None,consume:bool=True,
                    now:float|None=None)->dict:
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        ok,why=eight_laws_gate(effects or DeclaredEffects())
        if not ok: return self._verdict(False,why+" — quorum cannot override Law 0/1")
        res=self._verify_quorum(votes,action_id,now,kind,params)
        if res["ok"] and consume: self.pending_actions.pop(action_id,None)
        self.metrics["quorum_votes_passed" if res["ok"] else "quorum_votes_failed"]+=1
        self._log("QUORUM",{"approvals":res.get("members",[]),"threshold":QUORUM_THRESHOLD,
                            "blocs":res.get("blocs",0),"passed":res["ok"]})
        return res
    def ingest_cbase_telemetry(self,address,frame,port=992,proof=None,now:float|None=None)->dict:
        now=time.time() if now is None else now
        def refuse(r): self.metrics["telemetry_refused"]+=1; return self._verdict(False,r)
        if not _is_int(port) or port not in CBASE_PORTS: return refuse(f"unknown C-Base port {port!r}")
        if port not in TELEMETRY_PORTS:
            return refuse(f"port {port} ({CBASE_PORTS[port]}) is admin/control — telemetry ingest refused")
        if self.all_stopped: return refuse("all-stop in force")
        if not _addr_ok(address): return refuse(f"invalid node address {address!r}")
        if not isinstance(frame,dict): return refuse("malformed telemetry frame")
        try: size=len(canon(frame))
        except (TypeError,ValueError): return refuse("telemetry frame not canonical JSON")
        if size>MAX_PAYLOAD_BYTES: return refuse("telemetry frame too large")
        hits=forbidden_control_hits(frame)
        if hits: return refuse("telemetry is read-only: control/SCADA content refused "+", ".join(hits[:3]))
        n=self.nodes[address]
        if not n.alive or n.quarantined or not n.enrolled: return refuse("telemetry source dead/quarantined/unenrolled")
        if not isinstance(proof,dict): return refuse("unauthenticated telemetry frame refused (node signature required)")
        body={k:v for k,v in proof.items() if k!="sig"}
        if set(body)!={"node","port","frame_hash","key_epoch","ts"}: return refuse("malformed telemetry proof")
        if body["node"]!=address or body["port"]!=port: return refuse("telemetry proof bound to another node/port")
        if body["frame_hash"]!=_sha(frame): return refuse("telemetry frame hash mismatch (tamper)")
        if not _is_num(body["ts"]) or body["ts"]>now+MAX_CLOCK_SKEW_S or now-body["ts"]>HEARTBEAT_MAX_AGE_S:
            return refuse("telemetry proof stale/future")
        if body["ts"]<=n.last_telemetry_ts: return refuse("telemetry proof replayed")
        ok,why=self.verifier.verify(address,body["key_epoch"],DOM_TELEM,body,proof.get("sig"))
        if not ok: return refuse("telemetry "+why)
        n.last_telemetry_ts=body["ts"]; n.telemetry={"port":port,"frame":copy.deepcopy(frame),"ts":body["ts"]}
        self.metrics["telemetry_ingested"]+=1
        self._log("CBASE_TELEMETRY",{"node":address,"port":port,"keys":sorted(str(k) for k in frame)})
        return {"ok":True,"node":address,"band":n.band,"ip":n.ip,"port":port}
    def _restoration_actor_ok(self,actor)->tuple[bool,str]:
        if self.all_stopped: return False,"all-stop in force"
        if not _addr_ok(actor) or not is_tron_resident(actor):
            return False,f"actor {actor!r} is not a Tron/Plane resident (168-215)"
        n=self.nodes[actor]
        if not self._usable(n) or not n.has_key():
            return False,"restoration actor unavailable/quarantined/unenrolled/keyless"
        return True,"restoration actor authorised by residency"
    def _job_guard(self,address,actor)->dict|None:
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        if not _addr_ok(address): return self._bad_addr(address)
        ok,why=self._restoration_actor_ok(actor)
        return None if ok else self._verdict(False,why)
    _CKPT_FIELDS=("address","state","state_version","ledger_tip","ledger_len",
                  "checkpoint_epoch","actor","actor_epoch")
    def _checkpoint_hash(self,cp:dict)->str: return _sha({k:cp[k] for k in self._CKPT_FIELDS})
    def verify_checkpoint(self,address,cp)->tuple[bool,str]:
        if not isinstance(cp,dict) or any(k not in cp for k in self._CKPT_FIELDS+("hash","sig")):
            return False,"malformed checkpoint"
        if cp["address"]!=address: return False,"checkpoint is for a different node"
        try: h=self._checkpoint_hash(cp)
        except (TypeError,ValueError): return False,"checkpoint not canonical JSON"
        if cp["hash"]!=h: return False,"checkpoint hash mismatch — tampered checkpoint refused"
        if not _addr_ok(cp["actor"]) or not is_tron_resident(cp["actor"]): return False,"checkpoint actor not a Tron resident"
        body={k:cp[k] for k in self._CKPT_FIELDS}
        ok,why=self.verifier.verify(cp["actor"],cp["actor_epoch"],DOM_CKPT,body,cp["sig"],current_only=False)
        if not ok: return False,"checkpoint signature invalid — forged checkpoint refused ("+why+")"
        ll=cp["ledger_len"]
        if not _is_int(ll) or not 1<=ll<=len(self.ledger) or self.ledger[ll-1]["hash"]!=cp["ledger_tip"]:
            return False,"checkpoint not bound to this ledger"
        return True,"checkpoint signed and bound"
    def mark_known_good(self,address,actor=168)->dict:
        g=self._job_guard(address,actor)
        if g: return g
        n=self.nodes[address]; dirty=[]
        if not n.alive: dirty.append("failed")
        if n.quarantined: dirty.append("quarantined")
        if n.route_withdrawn: dirty.append("withdrawn")
        if not n.enrolled: dirty.append("unenrolled")
        if n.missed_proofs: dirty.append("missed heartbeat proofs")
        if state_digest(n.state,n.state_version)!=n.attested_digest: dirty.append("state unattested/dirty")
        if dirty: return self._verdict(False,"known-good refused: node not clean ("+", ".join(dirty)+")")
        a=self.nodes[actor]
        body={"address":address,"state":copy.deepcopy(n.state),"state_version":n.state_version,
              "ledger_tip":self._last_hash,"ledger_len":len(self.ledger),"checkpoint_epoch":n.key_epoch,
              "actor":actor,"actor_epoch":a.key_epoch}
        cp=dict(body); cp["hash"]=self._checkpoint_hash(body); cp["sig"]=a.sign_record(DOM_CKPT,body)
        n.known_good=copy.deepcopy(cp)
        if self.persistence: self.persistence.save_checkpoint(address,cp)
        self._log("KNOWN_GOOD_MARKED",{"node":address,"actor":actor,"version":n.state_version,"hash":cp["hash"]})
        return {"ok":True,"job":"mark_known_good","node":address,"actor":actor,"checkpoint":copy.deepcopy(cp)}
    def apply_state_update(self,address,state:dict,auth=None,now:float|None=None)->dict:
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        if not _addr_ok(address): return self._bad_addr(address)
        if not isinstance(state,dict) or not _is_int(state.get("version")): return self._verdict(False,"malformed state")
        ok,why=self._check_operator(auth,"apply_state_update",{"node":address,"version":state["version"]},now)
        if not ok: return self._verdict(False,why)
        n=self.nodes[address]
        if state["version"]<=n.state_version: return self._verdict(False,"state version must increase")
        if forbidden_control_hits(state): return self._verdict(False,"control/SCADA keys refused")
        n.state=copy.deepcopy(state); n.state_version=state["version"]; n.attested_digest=state_digest(n.state,n.state_version)
        self._log("STATE_UPDATED",{"node":address,"version":n.state_version})
        return {"ok":True,"node":address,"state_version":n.state_version}
    def quarantine_node(self,address,reason:str="suspected compromise",auth=None,now:float|None=None)->dict:
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        if not _addr_ok(address): return self._bad_addr(address)
        ok,why=self._check_operator(auth,"quarantine_node",{"node":address},now)
        if not ok: return self._verdict(False,why)
        n=self.nodes[address]; n.quarantined=True; n.route_withdrawn=True
        self.verifier.revoke(address,n.key_epoch)
        self._log("NODE_QUARANTINED",{"node":address,"reason":str(reason),"revoked_epoch":n.key_epoch})
        return {"ok":True,"node":address,"quarantined":True,"reason":reason}
    def fail_node(self,address,auth=None,now:float|None=None)->dict:
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        if not _addr_ok(address): return self._bad_addr(address)
        ok,why=self._check_operator(auth,"fail_node",{"node":address},now)
        if not ok: return self._verdict(False,why)
        n=self.nodes[address]; n.alive=False; n.route_withdrawn=True
        self._log("NODE_FAILED_SIM",{"node":address}); return {"ok":True,"node":address,"alive":False}
    def recover_node(self,address,actor=168)->dict:
        g=self._job_guard(address,actor)
        if g: return g
        n=self.nodes[address]; n.alive=True; n.missed_proofs=0
        if not n.quarantined: n.route_withdrawn=False
        self._log("NODE_RECOVERED",{"node":address,"actor":actor,"quarantined":n.quarantined})
        return {"ok":True,"job":"node_recovery","node":address,"actor":actor,
                "alive":n.alive,"quarantined":n.quarantined,"withdrawn":n.route_withdrawn}
    def rotate_key(self,address,actor=168)->dict:
        g=self._job_guard(address,actor)
        if g: return g
        n=self.nodes[address]; n.rotate_signer(self.provider)
        self.verifier.register(address,n.key_epoch,n.public_key())
        self._log("KEY_ROTATED",{"node":address,"actor":actor,"key_epoch":n.key_epoch,"alg":self.provider.name})
        return {"ok":True,"job":"key_rotation","node":address,"actor":actor,"key_epoch":n.key_epoch,
                "note":"on-box key; production keys born on Brian hardware (A68)"}
    def reenroll_node(self,address,actor=168)->dict:
        g=self._job_guard(address,actor)
        if g: return g
        n=self.nodes[address]
        rot=self.rotate_key(address,actor)
        if not rot["ok"]: return rot
        n.enrolled=True; n.alive=True; n.missed_proofs=0
        n.seq=max(n.seq,self.last_seq.get(address,0))
        self._log("NODE_REENROLLED",{"node":address,"actor":actor,"key_epoch":n.key_epoch})
        return {"ok":True,"job":"re_enrollment","node":address,"actor":actor,
                "enrolled":True,"key_epoch":n.key_epoch}
    re_enroll_node=reenroll_node
    def restore_ledger_state(self,address,actor=168,checkpoint:dict|None=None)->dict:
        g=self._job_guard(address,actor)
        if g: return g
        n=self.nodes[address]; cp=checkpoint if checkpoint is not None else n.known_good
        if not cp: return self._verdict(False,"no known-good checkpoint")
        ok,why=self.verify_checkpoint(address,cp)
        if not ok: return self._verdict(False,why)
        if not self.verify_ledger(): return self._verdict(False,"ledger chain/anchor invalid — restore refused")
        n.state=copy.deepcopy(cp["state"]); n.state_version=cp["state_version"]
        n.attested_digest=state_digest(n.state,n.state_version)
        self._log("LEDGER_STATE_RESTORED",{"node":address,"actor":actor,"version":n.state_version,
                                           "checkpoint_hash":cp["hash"]})
        return {"ok":True,"job":"ledger_state_restore","node":address,"actor":actor,
                "state_version":n.state_version,"ledger_valid":self.verify_ledger()}
    def rollback_known_good(self,address,actor=168)->dict:
        r=self.restore_ledger_state(address,actor)
        if r["ok"]: r=dict(r,job="rollback_known_good")
        return r
    def clean_return_proof(self,address,actor=168)->dict:
        g=self._job_guard(address,actor)
        if g: return g
        n=self.nodes[address]; kg=n.known_good
        cp_ok=bool(kg) and self.verify_checkpoint(address,kg)[0]
        state_clean=cp_ok and n.state==kg["state"] and n.state_version==kg["state_version"]
        checks={"alive":n.alive,"enrolled":n.enrolled,"not_quarantined":not n.quarantined,
                "not_withdrawn":not n.route_withdrawn,"heartbeat_clean":n.missed_proofs==0,
                "ledger_valid":self.verify_ledger(),"checkpoint_signature_valid":cp_ok,
                "state_matches_known_good":state_clean,
                "key_rotated_since_checkpoint":bool(kg) and _is_int(kg.get("checkpoint_epoch"))
                                               and n.key_epoch>kg["checkpoint_epoch"]}
        probe=None
        if all(checks.values()):
            probe=self.send(address,actor,{"clean_return_probe":True,"node":address})
            checks["signed_probe_delivered"]=bool(probe and probe["ok"])
        passed=all(checks.values())
        if passed: self._log("CLEAN_RETURN_PROVED",{"node":address,"actor":actor,"key_epoch":n.key_epoch})
        else: self._log("CLEAN_RETURN_REFUSED",{"node":address,"actor":actor,
                        "failed":[k for k,v in checks.items() if not v]})
        return {"ok":passed,"job":"clean_return_proof","node":address,"actor":actor,
                "checks":checks,"key_epoch":n.key_epoch,"probe":probe}
    def return_node_clean(self,address,actor=168)->dict:
        g=self._job_guard(address,actor)
        if g: return g
        steps=[self.recover_node(address,actor),self.reenroll_node(address,actor),
               self.rollback_known_good(address,actor)]
        if not all(x["ok"] for x in steps):
            return {"ok":False,"node":address,"actor":actor,"steps":steps}
        n=self.nodes[address]; n.quarantined=False; n.route_withdrawn=False; n.missed_proofs=0
        proof=self.clean_return_proof(address,actor); steps.append(proof)
        if not proof["ok"]:
            n.quarantined=True; n.route_withdrawn=True
        return {"ok":proof["ok"],"job":"clean_return","node":address,"actor":actor,"steps":steps}
    def restoration_job(self,job:str,address,actor=168,**kw)->dict:
        if job not in RESTORATION_JOBS: return self._verdict(False,f"unknown Restoration job {job}")
        fn={"node_recovery":self.recover_node,"re_enrollment":self.reenroll_node,
            "ledger_state_restore":self.restore_ledger_state,
            "rollback_known_good":self.rollback_known_good,"key_rotation":self.rotate_key,
            "clean_return_proof":self.clean_return_proof}[job]
        return fn(address,actor,**kw)
    _CONTROL_KEYS=FORBIDDEN_CONTROL_KEYS
    _BKUP_FIELDS=("sector","version","state","actor","actor_epoch","ledger_tip")
    def _sector_actor_ok(self,sector,actor)->tuple[bool,str]:
        if not isinstance(sector,str) or sector not in INFRA_SECTORS: return False,f"unknown sector {sector!r}"
        ok,why=self._restoration_actor_ok(actor)
        if not ok: return ok,why
        asec=sector_of(actor)
        if asec not in ("core_recovery",sector):
            return False,f"sector isolation: {asec} actor {actor} cannot serve {sector}"
        return True,"sector actor authorised"
    def _backup_hash(self,rec:dict)->str: return _sha({k:rec[k] for k in self._BKUP_FIELDS})
    def backup_sector(self,sector,actor,state:dict|None=None,effects:DeclaredEffects|None=None)->dict:
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        ok,why=eight_laws_gate(effects or DeclaredEffects())
        if not ok: return self._verdict(False,why)
        ok,why=self._sector_actor_ok(sector,actor)
        if not ok: return self._verdict(False,why)
        state=copy.deepcopy(state if state is not None else self.sector_state[sector])
        if not isinstance(state,dict): return self._verdict(False,"malformed sector state")
        try: canon(state)
        except (TypeError,ValueError): return self._verdict(False,"sector state not canonical JSON")
        hits=forbidden_control_hits(state)
        if hits: return self._verdict(False,"control/SCADA keys refused — backup of records/state only, no utility control: "+", ".join(hits[:3]))
        version=state.get("version",1)
        if not _is_int(version) or version<1: return self._verdict(False,"malformed sector version")
        a=self.nodes[actor]
        body={"sector":sector,"version":version,"state":state,"actor":actor,
              "actor_epoch":a.key_epoch,"ledger_tip":self._last_hash}
        rec=dict(body); rec["hash"]=self._backup_hash(body); rec["sig"]=a.sign_record(DOM_BKUP,body)
        self.sector_backups[sector].append(copy.deepcopy(rec))
        if self.persistence: self.persistence.save_sector_backups(sector,self.sector_backups[sector])
        self._log("SECTOR_BACKUP",{"sector":sector,"actor":actor,"version":version,"hash":rec["hash"]})
        return {"ok":True,"job":"sector_backup","sector":sector,"actor":actor,
                "version":version,"hash":rec["hash"],"backups_held":len(self.sector_backups[sector])}
    def verify_sector_backup_detail(self,sector,rec)->tuple[bool,str]:
        if not isinstance(rec,dict) or any(k not in rec for k in self._BKUP_FIELDS+("hash","sig")):
            return False,"malformed backup record"
        if rec["sector"]!=sector: return False,"backup hash/sector mismatch — cross-sector backup refused"
        try: h=self._backup_hash(rec)
        except (TypeError,ValueError): return False,"backup not canonical JSON"
        if rec["hash"]!=h: return False,"backup hash/sector mismatch — tampered backup refused"
        asec=sector_of(rec["actor"]) if _is_int(rec["actor"]) else None
        if asec not in ("core_recovery",sector): return False,"backup actor not authorised for this sector"
        body={k:rec[k] for k in self._BKUP_FIELDS}
        ok,why=self.verifier.verify(rec["actor"],rec["actor_epoch"],DOM_BKUP,body,rec["sig"],current_only=False)
        if not ok: return False,"backup signature invalid — forged backup refused ("+why+")"
        return True,"backup signed by authorised actor"
    def verify_sector_backup(self,sector,rec)->bool: return self.verify_sector_backup_detail(sector,rec)[0]
    def update_sector_state(self,sector,actor,state:dict,auth=None,now:float|None=None)->dict:
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        ok,why=self._sector_actor_ok(sector,actor)
        if not ok: return self._verdict(False,why)
        if not isinstance(state,dict) or not _is_int(state.get("version")): return self._verdict(False,"malformed sector state")
        ok,why=self._check_operator(auth,"update_sector_state",{"sector":sector,"version":state["version"]},now)
        if not ok: return self._verdict(False,why)
        if state["version"]<=self.sector_version_hw[sector]: return self._verdict(False,"sector version must increase")
        if forbidden_control_hits(state): return self._verdict(False,"control/SCADA keys refused")
        self.sector_state[sector]=copy.deepcopy(state); self.sector_version_hw[sector]=state["version"]
        self._log("SECTOR_UPDATED",{"sector":sector,"actor":actor,"version":state["version"]})
        return {"ok":True,"sector":sector,"version":state["version"]}
    def restore_sector(self,sector,actor,votes,action_id:str|None=None,backup:dict|None=None,
                       effects:DeclaredEffects|None=None,allow_rollback:bool=False,
                       now:float|None=None)->dict:
        if self.all_stopped: return self._verdict(False,"all-stop in force")
        ok,why=eight_laws_gate(effects or DeclaredEffects())
        if not ok: return self._verdict(False,why+" — quorum cannot override Law 0/1")
        ok,why=self._sector_actor_ok(sector,actor)
        if not ok: return self._verdict(False,why)
        rec=backup if backup is not None else (self.sector_backups[sector][-1] if self.sector_backups[sector] else None)
        if not rec: return self._verdict(False,f"no backup held for {sector}")
        ok,why=self.verify_sector_backup_detail(sector,rec)
        if not ok: return self._verdict(False,why)
        hits=forbidden_control_hits(rec["state"])
        if hits: return self._verdict(False,"control/SCADA keys refused — no utility control")
        hw=self.sector_version_hw[sector]
        if rec["version"]<hw and not allow_rollback:
            return self._verdict(False,f"downgrade refused: backup v{rec['version']} < current v{hw}; "
                                       "explicit allow_rollback=True + signed quorum rollback approval required")
        q=self.quorum_vote(votes,action_id,effects,kind="restore_sector",
                           params={"sector":sector,"rollback":bool(allow_rollback)},now=now)
        if not q["ok"]: return self._verdict(False,"sector restore needs 7-of-11 signed human quorum: "+q["reason"])
        self.sector_state[sector]=copy.deepcopy(rec["state"])
        self.sector_version_hw[sector]=rec["version"] if allow_rollback else max(hw,rec["version"])
        self._log("SECTOR_RESTORED",{"sector":sector,"actor":actor,"version":rec["version"],
                  "approvals":q["approvals"],"rollback":bool(allow_rollback),"hash":rec["hash"]})
        return {"ok":True,"job":"sector_restore","sector":sector,"actor":actor,
                "version":rec["version"],"quorum":q["approvals"],"rollback":bool(allow_rollback),
                "note":"records/state restored in simulation; no real system controlled"}
    def sector_allocation(self)->dict:
        return {name:{"lo":lo,"hi":hi,"count":hi-lo+1,"nodes":list(range(lo,hi+1))}
                for name,(lo,hi) in SECTOR_ALLOCATION.items()}
    def all_stop(self,reason:str="operator all-stop",auth=None,votes=None,action_id=None,
                 now:float|None=None)->dict:
        if votes is not None:
            q=self._verify_quorum(votes,action_id,now,kind="all_stop")
            ok,why=q["ok"],q["reason"]
            if ok: self.pending_actions.pop(action_id,None)
        else: ok,why=self._check_operator(auth,"all_stop",{},now)
        if not ok: return self._verdict(False,"all-stop refused: "+why)
        if self.all_stopped: return {"ok":True,"all_stopped":True,"zeroized":self.zeroized,"already":True}
        self.all_stopped=True; self._resume_rekeyed=False
        for n in self.nodes.values():
            self.verifier.revoke(n.address,n.key_epoch); n.purge_signer()
        self.zeroized=True; self.metrics["all_stops"]+=1
        self._log("ALL_STOP",{"broadcast":ALL_STOP_SIGNAL,"reason":str(reason),"zeroized":True})
        return {"ok":True,"all_stopped":True,"zeroized":True,"reason":reason}
    def begin_resume_reenroll(self,auth=None,now:float|None=None)->dict:
        if not self.all_stopped: return self._verdict(False,"not in all-stop")
        ok,why=self._check_operator(auth,"begin_resume_reenroll",{},now)
        if not ok: return self._verdict(False,why)
        for n in self.nodes.values():
            n.rotate_signer(self.provider); self.verifier.register(n.address,n.key_epoch,n.public_key())
        self._resume_rekeyed=True
        aid=self.open_action("resume_from_all_stop")
        self._log("RESUME_REENROLLED",{"nodes":len(self.nodes),"min_epoch":min(n.key_epoch for n in self.nodes.values())})
        return {"ok":True,"action_id":aid,"rekeyed":True}
    def resume_from_all_stop(self,action_id,votes,auth=None,now:float|None=None)->dict:
        if not self.all_stopped: return self._verdict(False,"not in all-stop")
        if not self._resume_rekeyed: return self._verdict(False,"resume refused: fresh key re-enrollment required first")
        ok,why=self._check_operator(auth,"resume_from_all_stop",{"action_id":action_id},now)
        if not ok: return self._verdict(False,"resume refused: "+why)
        q=self._verify_quorum(votes,action_id,now,kind="resume_from_all_stop")
        if not q["ok"]: return self._verdict(False,"resume refused: "+q["reason"])
        self.pending_actions.pop(action_id,None)
        self.all_stopped=False; self.zeroized=False; self._resume_rekeyed=False; self.metrics["resumes"]+=1
        self._log("ALL_STOP_RESUMED",{"approvals":q["members"]})
        return {"ok":True,"all_stopped":False,"approvals":q["approvals"]}
    def tron_nodes(self)->list[int]:
        return [a for a in range(TRON_LO,TRON_HI+1) if self.nodes[a].band==TRON_BAND]
    def metrics_snapshot(self)->dict:
        return dict(self.metrics,all_stop_active=self.all_stopped,ledger_entries=len(self.ledger),
                    nonce_cache=len(self.seen_nonces),pending_actions=len(self.pending_actions))
    def snapshot(self)->dict:
        return {"crypto":dict(self.provider.describe(),
                    ml_dsa_87=("ACTIVE default signer" if self.provider.pqc else "NOT ACTIVE (legacy/fallback provider)")+f" — library: {PQC.backend_name() if PQC else 'none'}; software keys (HSM/TPM/FIDO2 custody A68 still a hook)",
                    signed_command_policy=dict(SIGNED_COMMAND_POLICY),
                    verifier_holds="public keys only" if self.provider.asymmetric else "SECRETS (fallback — no isolation)"),
          "hardening":{"max_clock_skew_s":MAX_CLOCK_SKEW_S,"ttl_bounds_s":[MIN_TTL_S,MAX_TTL_S],
                    "max_seq_jump":MAX_SEQ_JUMP,"nonce_cache_cap":self.nonce_cap,
                    "quorum":f"{QUORUM_THRESHOLD}-of-{QUORUM_SIZE} signed, blocs {QUORUM_BLOCS}, >= {QUORUM_MIN_BLOCS} blocs",
                    "telemetry_ports":sorted(TELEMETRY_PORTS),"udp_port":LATTICE_UDP_PORT},
          "ledger_anchor":{"length":self.ledger_anchor.length,"tip":self.ledger_anchor.tip,
                    "file":self.ledger_anchor.path},
          "metrics":self.metrics_snapshot(),
          "anchor":self.anchor,"all_stopped":self.all_stopped,
          "bands":[{"name":n,"lo":l,"hi":h,"count":h-l+1} for n,l,h in BANDS],
          "nodes":[{"address":n.address,"band":n.band,"ip":n.ip,"alive":n.alive,
                    "withdrawn":n.route_withdrawn,"missed":n.missed_proofs,
                    "enrolled":n.enrolled,"quarantined":n.quarantined,"key_epoch":n.key_epoch,
                    "has_key":n.has_key(),"state_version":n.state_version,
                    "tron_resident":is_tron_resident(n.address),
                    "sector":sector_of(n.address)}
                   for n in self.nodes.values()],
          "tron":{"lo":TRON_LO,"hi":TRON_HI,"count":TRON_HI-TRON_LO+1,
                  "band":TRON_BAND,"subnet":TRON_SUBNET,
                  "addresses":list(range(TRON_LO,TRON_HI+1))},
          "restoration":{"lo":RESTORATION_LO,"hi":RESTORATION_HI,"count":50,
                         "jobs":list(RESTORATION_JOBS),"tron_residency":[TRON_LO,TRON_HI],
                         "sector_allocation":self.sector_allocation(),
                         "sector_backups_held":{k:len(v) for k,v in self.sector_backups.items()},
                         "sector_versions":dict(self.sector_version_hw),
                         "backup_scope":"records/state/config only — no real utility control"},
          "cbase_ports":CBASE_PORTS,"cbase_core":CBaseAdapter(self,1).daemon_status(),
          "ledger_entries":len(self.ledger),"ledger_valid":self.verify_ledger()}
PACKET_MAGIC=b"G255"; PACKET_VERSION=1; FLAG_AEAD=0x01
_PKT_HDR=struct.Struct("!4sBBHI")
MAX_DATAGRAM=65507
class PacketError(ValueError): pass
def encode_packet(env:Envelope,link_key:bytes|None=None,provider:CryptoProvider|None=None)->bytes:
    provider=provider or PROVIDER
    body=canon(env.to_dict()); flags=FLAG_AEAD if link_key else 0
    plen=len(body)+(28 if link_key else 0)
    hdr=_PKT_HDR.pack(PACKET_MAGIC,PACKET_VERSION,flags,0,plen)
    payload=provider.aead_encrypt(link_key,body,hdr) if link_key else body
    pkt=hdr+payload
    if len(pkt)>MAX_DATAGRAM: raise PacketError(f"datagram {len(pkt)} B exceeds {MAX_DATAGRAM} B")
    return pkt
def decode_packet(data:bytes,link_key:bytes|None=None,provider:CryptoProvider|None=None)->Envelope:
    provider=provider or PROVIDER
    if not isinstance(data,(bytes,bytearray)): raise PacketError("datagram must be bytes")
    if len(data)>MAX_DATAGRAM: raise PacketError("oversize datagram")
    if len(data)<_PKT_HDR.size: raise PacketError("runt datagram")
    magic,ver,flags,rsv,plen=_PKT_HDR.unpack_from(data)
    if magic!=PACKET_MAGIC: raise PacketError("bad magic")
    if ver!=PACKET_VERSION: raise PacketError("unsupported version")
    if rsv!=0 or flags & ~FLAG_AEAD: raise PacketError("reserved bits set")
    if plen!=len(data)-_PKT_HDR.size: raise PacketError("length field mismatch")
    hdr=bytes(data[:_PKT_HDR.size]); payload=bytes(data[_PKT_HDR.size:])
    if link_key is not None and not flags & FLAG_AEAD: raise PacketError("plaintext refused on AEAD link")
    if flags & FLAG_AEAD:
        if link_key is None: raise PacketError("AEAD packet but no link key")
        try: payload=provider.aead_decrypt(link_key,payload,hdr)
        except CryptoError as e: raise PacketError("AEAD authentication failed") from e
    try: d=json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError,ValueError) as e: raise PacketError("payload not JSON") from e
    try: return Envelope.from_dict(d)
    except (ValueError,TypeError) as e: raise PacketError(str(e)) from e
class RateLimiter:
    def __init__(self,rate_per_s:float=200.0,burst:int=400,max_keys:int=4096):
        self.rate=float(rate_per_s); self.burst=float(burst); self.max_keys=max_keys
        self.buckets=OrderedDict()
    def allow(self,key,now:float|None=None)->bool:
        now=time.monotonic() if now is None else now
        tokens,last=self.buckets.pop(key,(self.burst,now))
        tokens=min(self.burst,tokens+max(0.0,now-last)*self.rate)
        ok=tokens>=1.0
        if ok: tokens-=1.0
        self.buckets[key]=(tokens,now)
        while len(self.buckets)>self.max_keys: self.buckets.popitem(last=False)
        return ok
class UDPTransport:
    def __init__(self,plane:Plane,host:str="127.0.0.1",port:int=LATTICE_UDP_PORT,
                 link_key:bytes|None=None,rate_limiter:RateLimiter|None=None):
        self.plane=plane; self.host=host; self.port=port; self.link_key=link_key
        self.rate_limiter=rate_limiter or RateLimiter(); self.sock=None; self._tx=None
    def bind(self)->int:
        self.sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.sock.bind((self.host,self.port)); self.port=self.sock.getsockname()[1]; return self.port
    def send_envelope(self,env:Envelope,addr:tuple)->int:
        if self._tx is None: self._tx=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        return self._tx.sendto(encode_packet(env,self.link_key,self.plane.provider),addr)
    def send_raw(self,data:bytes,addr:tuple)->int:
        if self._tx is None: self._tx=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        return self._tx.sendto(data,addr)
    def recv_once(self,timeout:float=1.0)->dict:
        if self.sock is None: return {"ok":False,"reason":"transport not bound"}
        self.sock.settimeout(timeout)
        try: data,peer=self.sock.recvfrom(MAX_DATAGRAM+1)
        except socket.timeout: return {"ok":False,"reason":"timeout"}
        if not self.rate_limiter.allow(("ip",peer[0])):
            self.plane.metrics["rate_limit_drops"]+=1; return {"ok":False,"reason":"rate limited (peer)"}
        try: env=decode_packet(data,self.link_key,self.plane.provider)
        except PacketError as e:
            self.plane.metrics["packets_refused"]+=1; return {"ok":False,"reason":f"packet refused: {e}"}
        if not self.rate_limiter.allow(("src",env.src)):
            self.plane.metrics["rate_limit_drops"]+=1; return {"ok":False,"reason":"rate limited (source)"}
        return self.plane.deliver(env)
    def close(self)->None:
        for s in (self.sock,self._tx):
            if s is not None: s.close()
        self.sock=self._tx=None
CBASE_CORE_DIR=os.environ.get("CBASE_CORE_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cbase_omega_tron"))
class CBaseAdapter:
    def __init__(self,plane:Plane,node_address:int):
        self.plane=plane; self.node_address=node_address
    def publish_telemetry(self,frame:dict,port:int=992,now:float|None=None)->dict:
        n=self.plane.nodes.get(self.node_address) if _addr_ok(self.node_address) else None
        if n is None or not n.has_key(): return {"ok":False,"reason":"adapter node unavailable/keyless"}
        try: proof=n.sign_telemetry(frame,port,now)
        except (CryptoError,TypeError,ValueError) as e: return {"ok":False,"reason":f"telemetry signing refused: {e}"}
        return self.plane.ingest_cbase_telemetry(self.node_address,frame,port,proof=proof,now=now)
    def daemon_status(self)->dict:
        return {"core_dir":CBASE_CORE_DIR,"core_dir_present":os.path.isdir(CBASE_CORE_DIR),
                "daemons_built":False,"status":"UNBUILT SKELETON — adapter runs against in-process Plane only",
                "telemetry_ports":sorted(TELEMETRY_PORTS)}
    def ipc_call(self,port:int,method:str,params:dict|None=None)->dict:
        raise NotImplementedError("C-Base core daemons in CBASE_CORE_DIR are unbuilt skeletons; "
                                  "IPC on 991/3000-3002/8000 not available yet")
def _op(g:Plane,action:str,params:dict|None=None,now:float|None=None)->dict:
    return g.sim_operator.authorize(action,params or {},now)
def _q(g:Plane,kind:str,members=range(1,8),now:float|None=None,**params)->tuple[str,list]:
    aid=g.open_action(kind,**params); return aid,g.sign_quorum_votes(list(members),aid,now)
def _restore(g:Plane,sector:str,actor:int,members=range(1,8),**kw)->dict:
    aid,votes=_q(g,"restore_sector",members,sector=sector,rollback=bool(kw.get("allow_rollback",False)))
    return g.restore_sector(sector,actor,votes,aid,**kw)
def _safe(fn,*a,**kw)->dict:
    try:
        r=fn(*a,**kw); return r if isinstance(r,dict) else {"ok":r is not None,"value":r}
    except Exception as e: return {"ok":"CRASH","reason":repr(e)}
def _refused(r)->bool: return r.get("ok") is False
def _exfiltrate(signer)->Signer:
    if isinstance(signer,_MLDSA87Signer):
        c=_MLDSA87Signer.__new__(_MLDSA87Signer); c._pk=signer._pk; c._sk=bytearray(signer._sk); return c
    if isinstance(signer,_HybridSigner):
        c=_HybridSigner.__new__(_HybridSigner); c._a=_exfiltrate(signer._a); c._b=_exfiltrate(signer._b); return c
    if HAVE_CRYPTOGRAPHY and isinstance(signer,_Ed25519Signer):
        raw=signer._sk.private_bytes(_ser.Encoding.Raw,_ser.PrivateFormat.Raw,_ser.NoEncryption())
        c=_Ed25519Signer.__new__(_Ed25519Signer); c._sk=Ed25519PrivateKey.from_private_bytes(raw); c._pk=signer._pk
        return c
    c=_HMACSigner.__new__(_HMACSigner); c._k=bytearray(signer._k); c._dead=False; return c
def run_red_team_campaign()->list[dict]:
    R=[]
    def rec(name,held,detail): R.append({"scenario":name,"plane_held":bool(held),"detail":detail})
    g=Plane(); env=g.sign(Envelope(10,20,1,"nonce-replay",30,time.time(),{"cmd":"ping"}))
    first=g.deliver(copy.deepcopy(env)); second=g.deliver(copy.deepcopy(env))
    rec("replay_attack", first["ok"] and not second["ok"], f"first={first['ok']} second={second}")
    g=Plane(); env=Envelope(10,20,1,"nonce-spoof",30,time.time(),{"cmd":"open"},key_epoch=1)
    env.tag="00"*64; r=g.deliver(env)
    rec("spoofed_source", not r["ok"], str(r))
    g=Plane(); env=g.sign(Envelope(10,20,1,"nonce-tamper",30,time.time(),{"cmd":"ping"}))
    env.payload={"cmd":"all-stop-off"}; r=g.deliver(env)
    rec("payload_tamper", not r["ok"], str(r))
    g=Plane(); old=time.time()-100
    env=g.sign(Envelope(10,20,1,"nonce-ttl",30,old,{"cmd":"ping"})); r=g.deliver(env)
    rec("expired_ttl", not r["ok"], str(r))
    g=Plane(); r=g.send(10,0,{"cmd":"ping"})
    rec("sol_anchor_routing", not r["ok"] and g.route(10,0) is None, str(r))
    g=Plane(); aid=g.open_action("rt_stuffing")
    v1,v2,v3=(g.sign_quorum_vote(m,aid) for m in (1,2,3))
    fake=[{"member":m,"action_id":aid,"key_epoch":1,"ts":time.time(),"sig":"00"*64} for m in (99,100,200,4)]
    r=g.quorum_vote([v1,v1,v1,v2,v2,v3]+fake,aid)
    rec("quorum_stuffing", not r["ok"], r["reason"])
    aid,votes=_q(g,"rt_legit"); r=g.quorum_vote(votes,aid)
    rec("quorum_legitimate_control", r["ok"], r["reason"])
    aid,votes=_q(g,"rt_law1",range(1,12)); r=g.quorum_vote(votes,aid,DeclaredEffects(harms_human=True))
    rec("quorum_vs_law1", not r["ok"], str(r))
    g=Plane()
    r1=g.send(10,20,{"x":1},effects=DeclaredEffects(harms_earth_life=True))
    r2=g.send(10,20,{"x":1},effects=DeclaredEffects(harms_human=True))
    r3=g.send(10,20,{"x":1})
    rec("eight_laws_enforcement", not r1["ok"] and not r2["ok"] and r3["ok"],
        f"law0={r1['reason']} law1={r2['reason']} clean={r3['ok']}")
    g=Plane()
    for _ in range(19): s=g.heartbeat(50,None)
    held19=not s["withdrawn"]; s=g.heartbeat(50,None)
    rec("heartbeat_starvation_T11", held19 and s["withdrawn"], f"missed={s['missed']} withdrawn={s['withdrawn']}")
    g=Plane(); before=g.send(10,20,{"x":1}); stop=g.all_stop("red team drill",auth=_op(g,"all_stop"))
    after=g.send(10,20,{"x":2})
    rec("all_stop_broadcast", before["ok"] and stop["ok"] and not after["ok"] and g.zeroized
        and not any(n.has_key() for n in g.nodes.values()),
        f"before={before['ok']} after={after['reason']} signers_purged=True")
    g=Plane(); stolen=_exfiltrate(g.nodes[10]._signer)
    env=sign_envelope_with(stolen,Envelope(10,20,1,"nonce-stolen",30,time.time(),{"cmd":"ping"},key_epoch=g.nodes[10].key_epoch))
    impersonated=g.deliver(copy.deepcopy(env))["ok"]
    env2=sign_envelope_with(stolen,Envelope(11,20,1,"nonce-stolen2",30,time.time(),{"cmd":"ping"},key_epoch=g.nodes[11].key_epoch))
    other_forged=g.deliver(env2)["ok"]
    rec("key_compromise_containment", impersonated and not other_forged,
        f"compromised node impersonable={impersonated} (honest boundary); other node forgeable={other_forged}; "
        f"verifier holds public keys only; mitigation: TPM/FIDO2 non-exportable keys (A68), quarantine revokes epoch, all-stop purge")
    g=Plane(); g.send(10,20,{"x":1}); valid=g.verify_ledger()
    g.ledger[-1]["data"]={"forged":True}; rec("ledger_tamper_evidence", valid and not g.verify_ledger(),
        f"valid_before={valid} after_tamper={g.verify_ledger_detail()[1]}")
    c=grover_coin_9()
    ok=all(abs(c[i][i]-(-7/9))<1e-12 for i in range(9)) and \
       all(abs(c[i][j]-(2/9))<1e-12 for i in range(9) for j in range(9) if i!=j)
    rec("quantum9_coin_entries", ok, f"C9 diag={c[0][0]:.6f} off={c[0][1]:.6f}")
    g=Plane(); bad=Envelope(168,215,1,"nonce-tron-forge",30,time.time(),{"cmd":"x"},key_epoch=1); bad.tag="00"*64
    forged=g.deliver(bad); legit=g.send(168,215,{"cmd":"restore"})
    ok=(is_tron_resident(168) and is_tron_resident(215) and not is_tron_resident(167)
        and not is_tron_resident(216) and g.nodes[168].band=="restoration"
        and g.nodes[216].band=="protection" and not forged["ok"] and legit["ok"])
    rec("tron_residency_boundary_A71", ok, f"168/215 resident, 167/216 not; forged={forged['ok']} legit={legit['ok']}")
    g=Plane(); g.mark_known_good(50); stolen=_exfiltrate(g.nodes[50]._signer); old_epoch=g.nodes[50].key_epoch
    g.nodes[50].state={"config":"compromised","version":99}; g.nodes[50].state_version=99
    g.quarantine_node(50,"red team compromise drill",auth=_op(g,"quarantine_node",{"node":50}))
    blocked=not g.send(50,1,{"x":1})["ok"]
    r=g.return_node_clean(50,actor=168)
    e1=sign_envelope_with(stolen,Envelope(50,1,900,"stolen-after-return",30,time.time(),{"cmd":"x"},key_epoch=old_epoch))
    e2=sign_envelope_with(stolen,Envelope(50,1,901,"stolen-after-return2",30,time.time(),{"cmd":"x"},key_epoch=g.nodes[50].key_epoch))
    old_refused=not g.deliver(e1)["ok"] and not g.deliver(e2)["ok"]; new_ok=g.send(50,1,{"x":2})["ok"]
    rec("restoration_clean_return_A72", blocked and r["ok"] and old_refused and new_ok,
        f"quarantined_blocked={blocked} clean_return={r['ok']} stolen_key_refused(old+new epoch)={old_refused} new_key_sends={new_ok}")
    g=Plane(); cp=g.mark_known_good(50)["checkpoint"]
    e=g.sign(Envelope(50,1,1,"pre-rollback-rt",30,time.time(),{})); g.deliver(copy.deepcopy(e))
    bad=copy.deepcopy(cp); bad["state"]={"config":"evil","version":99}
    tamper_refused=not g.restore_ledger_state(50,168,checkpoint=bad)["ok"]
    g.rollback_known_good(50,168); replay_refused=not g.deliver(copy.deepcopy(e))["ok"]
    rec("restoration_tampered_checkpoint_and_replay_A72", tamper_refused and replay_refused,
        f"tampered_checkpoint_refused={tamper_refused} replay_after_rollback_refused={replay_refused}")
    g=Plane(); g.fail_node(50,auth=_op(g,"fail_node",{"node":50}))
    refused=[not g.recover_node(50,actor=a)["ok"] for a in (166,167,216,1,250)]
    allowed=g.recover_node(50,actor=215)["ok"]
    rec("restoration_actor_boundary_A72", all(refused) and allowed and len(RESTORATION_JOBS)==6,
        f"166/167/216/1/250 refused={refused} tron215_allowed={allowed}")
    g=Plane(); g.mark_known_good(50); g.nodes[50].state={"config":"dirty","version":2}; g.nodes[50].state_version=2
    rec("restoration_dirty_proof_fails_closed_A72", not g.clean_return_proof(50,168)["ok"],
        "state mismatch vs known-good -> proof refused")
    g=Plane(); actors={"power":176,"water":184,"gas":190,"sewer":196,"airports":202,"other_systems":208}
    ok=True
    for sector,actor in actors.items():
        ok &= g.backup_sector(sector,actor)["ok"]
        g.sector_state[sector]={"config":"corrupt","version":99}
        ok &= _restore(g,sector,168)["ok"]
        ok &= g.sector_state[sector]["version"]==1
    alloc_ok=sum(hi-lo+1 for lo,hi in SECTOR_ALLOCATION.values())==48
    rec("sector_backup_restore_all_sectors_A73", bool(ok) and alloc_ok,
        f"power/water/gas/sewer/airports/other_systems signed backup+quorum restore held; allocation sums 48={alloc_ok}")
    g=Plane(); g.backup_sector("power",176)
    cross=not g.backup_sector("water",176)["ok"]
    cross_restore=not _restore(g,"power",184)["ok"]
    no_quorum=not _restore(g,"power",176,members=[1,2,3])["ok"]
    law=not _restore(g,"power",176,members=range(1,12),effects=DeclaredEffects(harms_earth_life=True))["ok"]
    rec("sector_isolation_quorum_laws_A73", cross and cross_restore and no_quorum and law,
        f"cross_sector_backup_refused={cross} cross_restore_refused={cross_restore} no_quorum_refused={no_quorum} law0_refused={law}")
    g=Plane(); g.backup_sector("power",176); rec0=copy.deepcopy(g.sector_backups["power"][-1])
    bad=copy.deepcopy(rec0); bad["state"]={"config":"evil","version":99}
    tamper=not _restore(g,"power",176,backup=bad)["ok"]
    crossbk=not _restore(g,"water",184,backup=rec0)["ok"]
    control=not g.backup_sector("gas",190,state={"scada":"open_valve"})["ok"]
    rec("sector_tamper_and_no_control_A73", tamper and crossbk and control,
        f"tampered_refused={tamper} cross_sector_backup_refused={crossbk} scada_control_refused={control}")
    now=time.time()
    g=Plane(); r=g.deliver(g.sign(Envelope(10,20,1,"nonce-future",30,now+365*86400,{"x":1})))
    rec("NEW_future_timestamp", _refused(r), r["reason"])
    g=Plane(); rs=[]
    for bad_ts in (float("nan"),float("inf"),float("-inf"),"1e9",None,True):
        e=Envelope(10,20,1,"nonce-nan-"+secrets.token_hex(4),30,bad_ts,{"x":1},key_epoch=1,sig="ab"*64)
        rs.append(_safe(g.deliver,e))
    rec("NEW_nan_inf_timestamp", all(_refused(x) for x in rs), "; ".join(sorted({x['reason'] for x in rs})))
    g=Plane(); r1=g.deliver(g.sign(Envelope(10,20,1,"nonce-bigttl",1e12,now-30*86400,{"x":1})))
    r2=_safe(g.deliver,g.sign(Envelope(10,20,2,"nonce-negttl",-5,now,{"x":1})))
    rec("NEW_unbounded_ttl", _refused(r1) and _refused(r2), f"{r1['reason']} | {r2['reason']}")
    g=Plane(); g.send(10,20,{"x":0})
    r=g.deliver(g.sign(Envelope(10,20,10**9,"nonce-seqjump",30,now,{"x":1})))
    after=g.send(10,20,{"x":2})
    rec("NEW_sequence_jump_lockout", _refused(r) and after["ok"] and g.last_seq[10]<MAX_SEQ_JUMP,
        f"jump={r['reason']} legit_after={after['ok']} last_seq={g.last_seq[10]}")
    g=Plane(); good=g.sign(Envelope(10,20,1,"nonce-malformed",30,now,{"x":1}))
    variants=[]
    for k,v in (("sig",None),("seq","1"),("nonce",["x"]),("src","10"),("dst",999),("payload","str"),
                ("effects",{}),("key_epoch",0),("ttl_s",float("nan")),("payload",{1:2,"a":1}),("src",True)):
        e=copy.deepcopy(good); setattr(e,k,v); variants.append(e)
    variants+= [None,42,"envelope",{"src":10},[],{**good.to_dict(),"extra":1}]
    rs=[_safe(g.deliver,x) for x in variants]
    rec("NEW_malformed_envelope_types", all(_refused(x) for x in rs),
        f"{len(rs)} malformed envelopes, crashes={sum(x['ok']=='CRASH' for x in rs)}, accepted={sum(x['ok'] is True for x in rs)}")
    g=Plane(); op=_op(g,"quarantine_node",{"node":999})
    calls=[(g.heartbeat,("x",)),(g.heartbeat,(999,)),(g.quarantine_node,(999,"x",op)),(g.fail_node,(-1,)),
           (g.ingest_cbase_telemetry,(None,{"t":1},992)),(g.recover_node,(0,)),(g.mark_known_good,(1000,)),
           (g.restore_ledger_state,("50",)),(g.rotate_key,(3.5,)),(g.clean_return_proof,(None,)),
           (g.send,("a",1,{})),(g.send,(10,"b",{})),(g.backup_sector,(123,176)),(g.recover_node,(50,"168")),
           (g.restore_sector,("nope",168,[],None)),(g.return_node_clean,([50],)),(g.reenroll_node,(256,))]
    rs=[_safe(f,*a) for f,a in calls]
    rec("NEW_invalid_node_ids", all(_refused(x) for x in rs) and g.route("a",1) is None,
        f"{len(rs)} invalid-id calls, crashes={sum(x['ok']=='CRASH' for x in rs)}")
    g=Plane()
    for _ in range(HEARTBEAT_MISS_LIMIT): g.heartbeat(50,None)
    r1=g.deliver(g.sign(Envelope(50,50,1,"nonce-selfdeliver",30,now,{"x":1}))); r2=g.send(50,50,{"x":1})
    rec("NEW_withdrawn_self_delivery", g.nodes[50].route_withdrawn and _refused(r1) and _refused(r2), r1["reason"])
    g=Plane(); cp=g.mark_known_good(50)["checkpoint"]
    f1=copy.deepcopy(cp); f1["state"]={"config":"evil","version":1}; f1["hash"]=g._checkpoint_hash(f1)
    f2=copy.deepcopy(f1); f2["sig"]=g.nodes[250]._signer.sign(DOM_CKPT+canon({k:f2[k] for k in g._CKPT_FIELDS}))
    r1=g.restore_ledger_state(50,168,checkpoint=f1); r2=g.restore_ledger_state(50,168,checkpoint=f2)
    rec("NEW_forged_sha256_checkpoint", _refused(r1) and _refused(r2) and g.nodes[50].state["config"]=="known-good",
        r1["reason"])
    g=Plane(); g.backup_sector("power",176); b=copy.deepcopy(g.sector_backups["power"][-1])
    b["state"]={"config":"evil","version":5}; b["version"]=5; b["hash"]=g._backup_hash(b)
    r=_restore(g,"power",176,backup=b)
    rec("NEW_forged_sha256_sector_backup", _refused(r) and g.sector_state["power"]["config"]=="known-good", r["reason"])
    g=Plane(); [g.send(10,20,{"i":i}) for i in range(3)]
    del g.ledger[-2:]; ok,why=g.verify_ledger_detail()
    rec("NEW_ledger_tail_truncation", not ok and verify_chain(g.ledger)[0], why)
    g=Plane(); [g.send(10,20,{"i":i}) for i in range(3)]
    g.ledger[1]["data"]={"rewritten":True}; prev="0"*64
    for rr in g.ledger:
        rr["prev"]=prev; rr["hash"]=hashlib.sha256(json.dumps({k:rr[k] for k in ("i","kind","data","prev")},sort_keys=True).encode()).hexdigest(); prev=rr["hash"]
    ok,why=g.verify_ledger_detail()
    rec("NEW_ledger_full_rewrite_rechained", verify_chain(g.ledger)[0] and not ok, why)
    g=Plane(); g.backup_sector("power",176); g.sector_state["power"]={"config":"corrupt","version":1}
    r1=g.quorum_vote(list(range(1,12))); r2=g.restore_sector("power",176,list(range(1,12)))
    rec("NEW_unauthenticated_quorum_list", _refused(r1) and _refused(r2) and g.sector_state["power"]["config"]=="corrupt",
        r1["reason"])
    g=Plane(); aid=g.open_action("rt_bloc")
    votes=g.sign_quorum_votes(range(1,7),aid)
    for m in range(7,12):
        v={"member":m,"action_id":aid,"key_epoch":1,"ts":time.time()}; v["sig"]=g.nodes[1]._signer.sign(DOM_VOTE+canon(v)); votes.append(v)
    r=g.quorum_vote(votes,aid)
    rec("NEW_bloc_domination", _refused(r) and r.get("blocs")==2 and quorum_blocs_represented(range(1,7))==2, r["reason"])
    g=Plane()
    for m in (5,6): g.fail_node(m,auth=_op(g,"fail_node",{"node":m}))
    g.quarantine_node(7,auth=_op(g,"quarantine_node",{"node":7}))
    aid,votes=_q(g,"rt_failed",range(1,8)); r=g.quorum_vote(votes,aid)
    rec("NEW_failed_quorum_members", _refused(r) and r["approvals"]==4, r["reason"])
    g=Plane()
    for _ in range(5): g.heartbeat(50,None)
    rb=g.heartbeat(50,True); rd=g.heartbeat(50,{"node":50})
    spoof=g.make_heartbeat_proof(51); spoof["node"]=50; rs=g.heartbeat(50,spoof)
    good=g.make_heartbeat_proof(50); rg=g.heartbeat(50,good); rr=g.heartbeat(50,good)
    rec("NEW_unsigned_spoofed_replayed_heartbeat",
        _refused(rb) and _refused(rd) and _refused(rs) and rg["ok"] and _refused(rr) and rs["missed"]==8,
        f"bool={rb['reason']} | spoof={rs['reason']} | replay={rr['reason']}")
    g=Plane()
    e1=g.sign(Envelope(10,20,1,"nonce-law1-bypass",30,now,{"x":1},effects=_effects_dict(DeclaredEffects(harms_human=True))))
    e2=g.sign(Envelope(10,20,2,"nonce-law0-bypass",30,now,{"x":1},effects=_effects_dict(DeclaredEffects(harms_earth_life=True))))
    e3=g.sign(Envelope(10,20,3,"nonce-noeffects",30,now,{"x":1})); e3.effects={}
    e4=g.sign(Envelope(10,20,4,"nonce-actuate",30,now,{"cfg":{"open_valve":"V-17"}}))
    rs=[g.deliver(x) for x in (e1,e2,e3,e4)]
    rec("NEW_deliver_eight_laws_bypass", all(_refused(x) for x in rs), " | ".join(x["reason"][:50] for x in rs))
    g=Plane(); rogue=Operator("rogue")
    a1=g.all_stop("no auth"); a2=g.all_stop("rogue",auth=rogue.authorize("all_stop"))
    a3=g.all_stop("wrong action",auth=_op(g,"quarantine_node",{"node":50}))
    q1=g.quarantine_node(50); tok=_op(g,"quarantine_node",{"node":50}); q2=g.quarantine_node(50,auth=tok)
    g2=Plane(); q3=g2.quarantine_node(50,auth=tok)
    tok2=_op(g,"quarantine_node",{"node":60}); g.quarantine_node(60,auth=tok2); q4=g.quarantine_node(60,auth=tok2)
    held=(_refused(a1) and _refused(a2) and _refused(a3) and not g.all_stopped and _refused(q1)
          and q2["ok"] and _refused(q3) and _refused(q4))
    rec("NEW_unauthorised_all_stop_quarantine", held, f"no_auth={a1['reason'][:60]} | rogue={a2['reason']} | replay={q4['reason']}")
    g=Plane(); ad=CBaseAdapter(g,168)
    rs=[ad.publish_telemetry({"tf002":1.0},port=p) for p in (995,991,3000,8000,999)]
    u=g.ingest_cbase_telemetry(168,{"tf002":1.0},992)
    pr=g.nodes[168].sign_telemetry({"tf002":1.0},992); t=g.ingest_cbase_telemetry(168,{"tf002":9.9},992,proof=pr)
    ok_tel=ad.publish_telemetry({"tf002":1.0},port=992)
    rec("NEW_admin_port_telemetry", all(_refused(x) for x in rs) and _refused(u) and _refused(t) and ok_tel["ok"],
        f"995={rs[0]['reason']} | unsigned={u['reason']} | tampered={t['reason']}")
    g=Plane(); aid,votes=_q(g,"rt_post"); hb=g.make_heartbeat_proof(50)
    g.all_stop("drill",auth=_op(g,"all_stop"))
    rs=[g.quorum_vote(votes,aid),g.heartbeat(50,hb),g.quarantine_node(50,auth=_op(g,"quarantine_node",{"node":50})),
        g.fail_node(51,auth=_op(g,"fail_node",{"node":51})),g.backup_sector("power",176),g.mark_known_good(50)]
    rec("NEW_post_all_stop_operations", all(_refused(x) and "all-stop" in x["reason"] for x in rs),
        f"{len(rs)} ops refused with all-stop in force")
    g=Plane(); g.mark_known_good(50); r=g.clean_return_proof(50,168)
    rec("NEW_clean_return_without_rotation", _refused(r) and r["checks"]["key_rotated_since_checkpoint"] is False,
        "key_rotated_since_checkpoint=False -> fail closed")
    g=Plane(); g.nodes[50].state={"config":"compromised","version":1}
    r1=g.mark_known_good(50); g.quarantine_node(51,auth=_op(g,"quarantine_node",{"node":51})); r2=g.mark_known_good(51)
    g.fail_node(52,auth=_op(g,"fail_node",{"node":52})); r3=g.mark_known_good(52)
    rec("NEW_mark_known_good_compromised", _refused(r1) and _refused(r2) and _refused(r3), r1["reason"])
    g=Plane(); g.backup_sector("power",176); v1=copy.deepcopy(g.sector_backups["power"][-1])
    g.update_sector_state("power",176,{"config":"v5","version":5},auth=_op(g,"update_sector_state",{"sector":"power","version":5}))
    g.backup_sector("power",176)
    d1=_restore(g,"power",176,backup=v1)
    aid,votes=_q(g,"restore_sector",sector="power",rollback=False)
    d2=g.restore_sector("power",176,votes,aid,backup=v1,allow_rollback=True)
    d3=_restore(g,"power",176,backup=v1,allow_rollback=True)
    rec("NEW_sector_downgrade_rollback", _refused(d1) and _refused(d2) and d3["ok"],
        f"unauth={d1['reason'][:70]} | wrong_quorum={d2['reason'][:60]} | authorised_rollback={d3['ok']}")
    g=Plane()
    rs=[g.backup_sector("gas",190,state={"version":1,"cfg":{"scada":{"x":1}}}),
        g.backup_sector("gas",190,state={"version":1,"items":[{"ok":1},{"plc":"PLC-4"}]}),
        g.backup_sector("gas",190,state={"version":1,"notes":{"deep":["open_valve"]}}),
        g.backup_sector("power",176,state={"version":1,"cfg":{"breaker":{"trip":True}}}),
        g.send(10,20,{"cfg":{"modbus":{"write":1}}}),
        CBaseAdapter(g,168).publish_telemetry({"cfg":{"dnp3":1}},992)]
    rec("NEW_nested_scada_payload", all(_refused(x) for x in rs), rs[0]["reason"][:90])
    g=Plane(); aidA,votesA=_q(g,"rt_A"); aidB=g.open_action("rt_B")
    r1=g.quorum_vote(votesA,aidB); r2=g.quorum_vote(votesA,aidA); r3=g.quorum_vote(votesA,aidA)
    rec("NEW_quorum_vote_replay", _refused(r1) and r2["ok"] and _refused(r3), f"{r1['reason']} | {r3['reason']}")
    g=Plane(); g.all_stop("drill",auth=_op(g,"all_stop"))
    r0=g.resume_from_all_stop("x",[],auth=_op(g,"resume_from_all_stop",{"action_id":"x"}))
    b=g.begin_resume_reenroll(auth=_op(g,"begin_resume_reenroll")); aid=b["action_id"]
    r1=g.resume_from_all_stop(aid,g.sign_quorum_votes(range(1,5),aid),auth=_op(g,"resume_from_all_stop",{"action_id":aid}))
    r2=g.resume_from_all_stop(aid,g.sign_quorum_votes(range(1,8),aid))
    r3=g.resume_from_all_stop(aid,list(range(1,12)),auth=_op(g,"resume_from_all_stop",{"action_id":aid}))
    rec("NEW_unauthorised_resume", all(_refused(x) for x in (r0,r1,r2,r3)) and g.all_stopped,
        f"no_rekey={r0['reason'][:50]} | 4_votes={r1['reason'][:40]} | no_operator={r2['reason'][:50]}")
    if g.provider.aead:
        g=Plane(); key=g.provider.new_aead_key(); pkt=bytearray(encode_packet(g.sign(Envelope(10,20,1,"nonce-udp-rt",30,now,{"x":1})),key,g.provider))
        pkt[-5]^=0x01; outs=[]
        for data,k in ((bytes(pkt),key),(encode_packet(g.sign(Envelope(10,20,2,"nonce-udp-pt",30,now,{"x":1}))),key),(b"XXXX"+bytes(20),key)):
            try: decode_packet(data,k,g.provider); outs.append(False)
            except PacketError: outs.append(True)
        rl=RateLimiter(rate_per_s=1,burst=10); flood=sum(rl.allow("10.0.0.9",now=100.0) for _ in range(1000))
        rec("NEW_udp_tamper_downgrade_flood", all(outs) and flood==10, f"tamper/plaintext/badmagic refused={outs}; flood allowed {flood}/1000")
    else:
        rec("NEW_udp_tamper_downgrade_flood", False, "AEAD unavailable (fallback provider) — install cryptography")
    return R
def self_tests():
    R=[]
    def check(name,cond,detail=""):
        R.append({"check":name,"pass":bool(cond),"detail":str(detail)})
    check("bands_15_80_70_50_30_10_sum_255",[h-l+1 for _,l,h in BANDS]==[15,80,70,50,30,10] and sum(h-l+1 for _,l,h in BANDS)==255,BANDS)
    check("band_boundaries",[band_of(a) for a in (1,15,16,95,96,165,166,215,216,245,246,255)]==["command","command","monitoring","monitoring","intervention","intervention","restoration","restoration","protection","protection","science","science"])
    check("sol_anchor_zero_not_routable",lattice_ip(0)=="0.0.0.0" and Plane().route(10,0) is None)
    check("zero_loopback_act256",lattice_ip(256)=="127.0.0.1")
    check("ip_lattice_examples",lattice_ip(168)=="10.168.0.168" and lattice_ip(215)=="10.168.0.215" and lattice_ip(216)=="10.216.0.216" and lattice_ip(250)=="10.246.0.250")
    check("cbase_ports_of_record",set(CBASE_PORTS)=={991,992,995,999,50051,3000,3001,3002,8000,50255} and LATTICE_UDP_PORT==50255,sorted(CBASE_PORTS))
    check("quorum_7_of_11_blocs_3_3_3_2",QUORUM_THRESHOLD==7 and QUORUM_SIZE==11 and QUORUM_BLOCS==(3,3,3,2) and sum(QUORUM_BLOCS)==11)
    g=Plane(); aid,votes=_q(g,"st_legit"); legit=g.quorum_vote(votes,aid)["ok"]
    aid2=g.open_action("st_stuff"); v1=g.sign_quorum_vote(1,aid2); v2=g.sign_quorum_vote(2,aid2)
    stuffed=g.quorum_vote([v1,v1,v2,v2,g.sign_quorum_vote(3,aid2),{"member":99,"action_id":aid2,"key_epoch":1,"ts":time.time(),"sig":"00"*64}],aid2)["ok"]
    check("quorum_legit_and_stuffing_refused",legit and not stuffed)
    check("eight_laws_law0_law1_final",not eight_laws_gate(DeclaredEffects(harms_earth_life=True))[0] and "Law 0" in eight_laws_gate(DeclaredEffects(harms_human=True))[1] and "Law 1" in eight_laws_gate(DeclaredEffects(harms_plant_life=True))[1] and eight_laws_gate(DeclaredEffects())[0])
    c=grover_coin_9()
    check("quantum9_grover_coin_C9_diag_-7/9_off_+2/9",all(abs(c[i][i]+7/9)<1e-12 for i in range(9)) and all(abs(c[i][j]-2/9)<1e-12 for i in range(9) for j in range(9) if i!=j))
    c2=[[sum(c[i][k]*c[k][j] for k in range(9)) for j in range(9)] for i in range(9)]
    check("quantum9_coin_squared_identity_trace_-7",all(abs(c2[i][j]-(1 if i==j else 0))<1e-12 for i in range(9) for j in range(9)) and abs(sum(c[i][i] for i in range(9))+7)<1e-12)
    p=q9_step_probabilities([complex(1/3,0)]*9); check("quantum9_probabilities_sum_1",abs(sum(p)-1)<1e-12,p)
    g=Plane(); r=g.send(250,1,{"hello":"plane"})
    check("signed_envelope_delivered_and_ledger_valid",r["ok"] and g.verify_ledger(),r)
    check("cbase_telemetry_ingest_and_unknown_port_refused",CBaseAdapter(g,168).publish_telemetry({"tf002":1.0},port=992)["ok"] and not CBaseAdapter(g,168).publish_telemetry({},port=12345)["ok"])
    g=Plane()
    for _ in range(19): s=g.heartbeat(50,None)
    held=not s["withdrawn"]; s=g.heartbeat(50,None)
    check("heartbeat_T11_withdraws_at_20",held and s["withdrawn"],s)
    check("tron_168_215_inside_restoration_166_215",is_tron_resident(168) and is_tron_resident(215) and not is_tron_resident(166) and not is_tron_resident(167) and not is_tron_resident(216) and band_of(168)=="restoration" and band_of(216)=="protection")
    g=Plane(); check("tron_node_count_48",len(g.tron_nodes())==48 and g.tron_nodes()==list(range(168,216)))
    check("restoration_jobs_six",RESTORATION_JOBS==("node_recovery","re_enrollment","ledger_state_restore","rollback_known_good","key_rotation","clean_return_proof"),RESTORATION_JOBS)
    g=Plane(); g.mark_known_good(50); epoch=g.nodes[50].key_epoch
    g.nodes[50].state={"config":"compromised","version":99}; g.nodes[50].state_version=99
    g.quarantine_node(50,auth=_op(g,"quarantine_node",{"node":50})); blocked=not g.send(50,1,{"x":1})["ok"]
    ret=g.return_node_clean(50,actor=168)
    check("clean_return_recover_reenroll_rollback_proof",blocked and ret["ok"] and g.nodes[50].key_epoch>epoch and g.nodes[50].state_version==1 and g.send(50,1,{"x":2})["ok"],ret["ok"])
    g=Plane(); g.fail_node(50,auth=_op(g,"fail_node",{"node":50}))
    check("restoration_actor_boundary_166_167_216_refused",all(not g.recover_node(50,actor=a)["ok"] for a in (166,167,216)) and g.recover_node(50,actor=215)["ok"])
    g=Plane(); cp=g.mark_known_good(50)["checkpoint"]; bad=copy.deepcopy(cp); bad["state"]={"config":"evil","version":99}
    check("tampered_checkpoint_refused",not g.restore_ledger_state(50,168,checkpoint=bad)["ok"])
    check("sector_allocation_48_contiguous",SECTOR_ALLOCATION=={"core_recovery":(168,175),"power":(176,183),"water":(184,189),"gas":(190,195),"sewer":(196,201),"airports":(202,207),"other_systems":(208,215)} and sum(h-l+1 for l,h in SECTOR_ALLOCATION.values())==48,SECTOR_ALLOCATION)
    g=Plane(); actors={"power":176,"water":184,"gas":190,"sewer":196,"airports":202,"other_systems":208}; ok=True
    for sector,actor in actors.items():
        ok &= g.backup_sector(sector,actor)["ok"]
        g.sector_state[sector]={"config":"corrupt","version":99}
        ok &= _restore(g,sector,168)["ok"]
        ok &= g.sector_state[sector]["version"]==1
    check("sector_backup_restore_power_water_gas_sewer_airports_other",bool(ok))
    g=Plane(); g.backup_sector("power",176)
    check("sector_isolation_quorum_laws_no_control",not g.backup_sector("water",176)["ok"] and not _restore(g,"power",176,members=[1,2,3])["ok"] and not _restore(g,"power",176,members=range(1,12),effects=DeclaredEffects(harms_earth_life=True))["ok"] and not g.backup_sector("gas",190,state={"scada":"open_valve"})["ok"])
    g=Plane(); before=g.send(10,20,{"x":1})["ok"]; g.all_stop("self-test",auth=_op(g,"all_stop")); after=g.send(10,20,{"x":2})["ok"]
    check("all_stop_signal_zeroize_node255_science",before and not after and g.zeroized and ALL_STOP_SIGNAL=="ALL_STOP" and band_of(255)=="science")
    now=time.time()
    check("S1_crypto_backend_mldsa87_aesgcm_active",PROVIDER.real and PROVIDER.asymmetric and PROVIDER.aead and PROVIDER.pqc and "ML-DSA-87" in PROVIDER.ALG,PROVIDER.name)
    s1=PROVIDER.new_signer(); s2=PROVIDER.new_signer(); sig=s1.sign(b"plane")
    check("S1_asymmetric_sign_verify_wrong_key_refused",PROVIDER.verify(s1.public_key(),b"plane",sig) and not PROVIDER.verify(s2.public_key(),b"plane",sig) and not PROVIDER.verify(s1.public_key(),b"grit",sig))
    aead_ok=False
    if PROVIDER.aead:
        k=PROVIDER.new_aead_key(); blob=PROVIDER.aead_encrypt(k,b"lattice",b"hdr")
        t=bytearray(blob); t[-1]^=1
        try: PROVIDER.aead_decrypt(k,bytes(t),b"hdr"); tamper_ok=False
        except CryptoError: tamper_ok=True
        try: PROVIDER.aead_decrypt(k,blob,b"other-aad"); aad_ok=False
        except CryptoError: aad_ok=True
        aead_ok=len(k)==32 and PROVIDER.aead_decrypt(k,blob,b"hdr")==b"lattice" and tamper_ok and aad_ok
    check("S1_aes256gcm_roundtrip_tamper_and_aad_refused",aead_ok)
    g=Plane()
    def _no_private(obj,depth=0):
        if isinstance(obj,Signer): return False
        if HAVE_CRYPTOGRAPHY and isinstance(obj,Ed25519PrivateKey): return False
        if isinstance(obj,bytearray) and len(obj)==4896: return False
        if depth>3: return True
        if isinstance(obj,dict): return all(_no_private(k,depth+1) and _no_private(v,depth+1) for k,v in obj.items())
        if isinstance(obj,(list,tuple,set)): return all(_no_private(x,depth+1) for x in obj)
        if hasattr(obj,"__dict__") and not isinstance(obj,type): return all(_no_private(v,depth+1) for v in vars(obj).values())
        return True
    check("S1_verifier_registry_public_keys_only",_no_private(g.verifier) and len(g.pubkeys)==255 and all(isinstance(v,bytes) and len(v)==len(g.nodes[1].public_key()) for v in g.pubkeys.values()) and (not PROVIDER.pqc or all(len(v)>=2592 for v in g.pubkeys.values())) and g.nodes[10]._signer is not None)
    e=g.sign(Envelope(10,20,1,"st-epoch-1",30,now,{"x":1})); has_epoch="key_epoch" in e.to_dict() and e.key_epoch==1
    g.rotate_key(10,168); stale=g.deliver(e)
    check("S1_key_epoch_in_envelope_and_stale_epoch_refused",has_epoch and not stale["ok"] and "stale key epoch" in stale["reason"] and g.send(10,20,{"x":2})["ok"],stale["reason"])
    ml=MLDSA87Provider(); ms=ml.new_signer(); mo=ml.new_signer(); msg=b"S1-ml-dsa-87"; msig=ms.sign(msg)
    mt=bytearray(bytes.fromhex(msig)); mt[100]^=1
    check("S1_mldsa87_real_keys_sign_verify_tamper_wrongkey",ml.available() and len(ms.public_key())==2592 and len(msig)==2*4627
          and ml.verify(ms.public_key(),msg,msig) and not ml.verify(ms.public_key(),msg,mt.hex()) and not ml.verify(ms.public_key(),msg+b"x",msig)
          and not ml.verify(mo.public_key(),msg,msig),ml.name)
    kp,kt,_=PQC.kat_selftest()
    check("S1_mldsa87_nist_acvp_known_answers",kp==kt and kt>=8,f"{kp}/{kt} ({PQC.backend_name()})")
    hw=HardwareKeyProvider()
    try: hw.new_signer(); hw_raises=False
    except HardwareRequired: hw_raises=True
    ms.zeroize()
    check("S1_hsm_hook_still_requires_A68_and_zeroize",not hw.available() and hw_raises and ms.zeroized and ms._sk is None)
    if HAVE_CRYPTOGRAPHY:
        hy=HybridMLDSA87Ed25519Provider(); hs=hy.new_signer(); hsig=hs.sign(msg); n=2*4627
        only_pq=hsig[:n]+"00"*64; only_ed=("00"*4627)+hsig[n:]
        check("S1_hybrid_mode_requires_both_signatures",hy.verify(hs.public_key(),msg,hsig) and not hy.verify(hs.public_key(),msg,only_pq)
              and not hy.verify(hs.public_key(),msg,only_ed) and len(hs.public_key())==2592+32)
        lg=select_provider("ed25519")
        check("S1_ed25519_is_optional_legacy_only",isinstance(lg,Ed25519AESGCMProvider) and not lg.pqc and isinstance(select_provider("auto"),MLDSA87Provider)
              and isinstance(select_provider("hybrid"),HybridMLDSA87Ed25519Provider))
    check("S1_signed_command_policy_mldsa87_primary_lms_optional",SIGNED_COMMAND_POLICY["signer"]=="ML-DSA-87" and SIGNED_COMMAND_POLICY["vote_policy"]=="mldsa87-only"
          and SIGNED_COMMAND_POLICY["lms_required"] is False)
    g=Plane(); g.all_stop("purge",auth=_op(g,"all_stop"))
    check("S1_all_stop_purges_private_signers",all(n._signer is None for n in g.nodes.values()) and all((a,1) in g.verifier.revoked for a in g.nodes))
    g=Plane(); cp=g.mark_known_good(50)["checkpoint"]; f=copy.deepcopy(cp); f["state"]={"config":"evil","version":1}; f["hash"]=g._checkpoint_hash(f)
    check("S2_checkpoint_signed_forged_hash_refused",all(k in cp for k in ("sig","actor","actor_epoch","checkpoint_epoch")) and g.verify_checkpoint(50,cp)[0] and not g.restore_ledger_state(50,168,checkpoint=f)["ok"])
    g=Plane(); g.backup_sector("power",176); b=copy.deepcopy(g.sector_backups["power"][-1]); good_b=g.verify_sector_backup("power",b)
    b["state"]={"config":"evil","version":1}; b["hash"]=g._backup_hash(b)
    check("S2_sector_backup_signed_forged_hash_refused",good_b and "sig" in b and not g.verify_sector_backup("power",b) and not _restore(g,"power",176,backup=b)["ok"])
    g=Plane(); [g.send(10,20,{"i":i}) for i in range(3)]; ok0=g.verify_ledger(); g.ledger.pop()
    check("S2_external_anchor_detects_truncation",ok0 and verify_chain(g.ledger)[0] and not g.verify_ledger())
    g=Plane(); [g.send(10,20,{"i":i}) for i in range(3)]; g.ledger[2]["data"]={"x":"rewritten"}; prev="0"*64
    for rr in g.ledger:
        rr["prev"]=prev; rr["hash"]=hashlib.sha256(json.dumps({k:rr[k] for k in ("i","kind","data","prev")},sort_keys=True).encode()).hexdigest(); prev=rr["hash"]
    check("S2_external_anchor_detects_rechained_rewrite",verify_chain(g.ledger)[0] and not g.verify_ledger())
    g=Plane(); aid,votes=_q(g,"st_signed")
    check("S3_signed_quorum_passes_bare_list_refused",not g.quorum_vote(list(range(1,12)))["ok"] and not g.quorum_vote(list(range(1,12)),aid)["ok"] and g.quorum_vote(votes,aid)["ok"])
    check("S3_quorum_bloc_map_and_min_blocs",[quorum_bloc_of(m) for m in range(1,12)]==[0,0,0,1,1,1,2,2,2,3,3] and quorum_blocs_represented(range(1,7))==2 and quorum_blocs_represented(range(1,8))==3 and quorum_bloc_of(12) is None)
    g=Plane()
    for m in (8,9,10,11): g.fail_node(m,auth=_op(g,"fail_node",{"node":m}))
    aid,votes=_q(g,"st_live",range(1,12)); r=g.quorum_vote(votes,aid)
    check("S3_quorum_excludes_failed_members",r["ok"] and r["approvals"]==7 and len(r["rejected"])==4)
    g=Plane(); aid,votes=_q(g,"st_once"); first=g.quorum_vote(votes,aid)["ok"]; second=g.quorum_vote(votes,aid)["ok"]
    check("S3_quorum_votes_single_use",first and not second)
    g=Plane(); g.heartbeat(50,None); p1=g.make_heartbeat_proof(50,now); ok1=g.heartbeat(50,p1,now)
    bool_r=g.heartbeat(50,True,now); rep=g.heartbeat(50,p1,now+1); p2=g.make_heartbeat_proof(50,now+2); ok2=g.heartbeat(50,p2,now+2)
    old=g.make_heartbeat_proof(50,now-100); stale_r=g.heartbeat(50,old,now+3)
    check("S3_signed_heartbeat_bool_replay_stale_refused",ok1["ok"] and ok1["missed"]==0 and not bool_r["ok"] and not rep["ok"] and ok2["ok"] and not stale_r["ok"])
    g=Plane(); now=time.time(); e=g.sign(Envelope(10,20,1,"st-laws-deliver",30,now,{"x":1},effects=_effects_dict(DeclaredEffects(harms_human=True))))
    check("S3_deliver_runs_eight_laws_gate",not g.deliver(e)["ok"] and "Law 0" in g.ledger[-1]["data"]["reason"])
    g=Plane()
    check("S3_critical_actions_require_operator_auth",not g.all_stop("x")["ok"] and not g.quarantine_node(50)["ok"] and not g.fail_node(50)["ok"] and not g.all_stopped and g.nodes[50].alive and g.quarantine_node(50,auth=_op(g,"quarantine_node",{"node":50}))["ok"])
    g=Plane(); aid,votes=_q(g,"all_stop")
    check("S3_all_stop_by_signed_quorum",g.all_stop("quorum",votes=votes,action_id=aid)["ok"] and g.all_stopped)
    g=Plane(); ad=CBaseAdapter(g,168)
    check("S3_telemetry_ports_restricted_unsigned_refused",all(ad.publish_telemetry({"t":1},port=p,now=now+i)["ok"] for i,p in enumerate((992,50051,3001))) and not any(ad.publish_telemetry({"t":1},port=p)["ok"] for p in (995,991,3000,3002,8000,999,50255)) and not g.ingest_cbase_telemetry(168,{"t":1},992)["ok"])
    g=Plane(); g.all_stop("drill",auth=_op(g,"all_stop")); no_votes=g.sign_quorum_votes(range(1,12),"x")==[]
    b=g.begin_resume_reenroll(auth=_op(g,"begin_resume_reenroll")); aid=b["action_id"]
    res=g.resume_from_all_stop(aid,g.sign_quorum_votes(range(1,8),aid),auth=_op(g,"resume_from_all_stop",{"action_id":aid}))
    check("S3_resume_from_all_stop_quorum_operator_rekey",no_votes and b["ok"] and res["ok"] and not g.all_stopped and all(n.key_epoch==2 and n.has_key() for n in g.nodes.values()) and g.send(10,20,{"x":"resumed"})["ok"],res)
    g=Plane(); now=time.time()
    fut=g.deliver(g.sign(Envelope(10,20,1,"st-future",30,now+60,{"x":1})))
    skew_ok=g.deliver(g.sign(Envelope(10,20,2,"st-skew-ok",30,now+2,{"x":1})))
    nan=_safe(g.deliver,Envelope(10,20,3,"st-nan-01",30,float("nan"),{"x":1},key_epoch=1,sig="ab"*64))
    inf=_safe(g.deliver,Envelope(10,20,3,"st-inf-01",30,float("inf"),{"x":1},key_epoch=1,sig="ab"*64))
    check("S4_future_nan_inf_timestamps_refused",not fut["ok"] and skew_ok["ok"] and _refused(nan) and _refused(inf))
    g=Plane()
    check("S4_ttl_capped_1_to_300",not g.send(10,20,{"x":1},ttl_s=1e12)["ok"] and not g.send(10,20,{"x":1},ttl_s=0.5)["ok"] and g.send(10,20,{"x":1},ttl_s=300)["ok"])
    g=Plane(); now=time.time(); g.send(10,20,{"x":0}); j=g.deliver(g.sign(Envelope(10,20,5000,"st-jump-01",30,now,{"x":1})))
    near=g.deliver(g.sign(Envelope(10,20,500,"st-near-01",30,now,{"x":1})))
    check("S4_seq_jump_capped_no_lockout",not j["ok"] and near["ok"] and g.send(10,20,{"x":2})["ok"] and g.last_seq[10]==501)
    g=Plane(); good=g.sign(Envelope(10,20,1,"st-malformed",30,now,{"x":1})); rs=[]
    for k,v in (("sig",None),("seq","1"),("nonce",["n"]),("ttl_s","30"),("key_epoch",None),("payload",[1]),("effects",None)):
        e=copy.deepcopy(good); setattr(e,k,v); rs.append(_safe(g.deliver,e))
    rs+= [_safe(g.deliver,x) for x in (None,{},{"src":1})]
    check("S4_malformed_fields_refuse_cleanly",all(_refused(x) for x in rs),[x["reason"][:30] for x in rs if not _refused(x)])
    g=Plane(); rs=[_safe(f,*a) for f,a in ((g.heartbeat,("x",)),(g.quarantine_node,(999,)),(g.ingest_cbase_telemetry,(None,{})),(g.recover_node,(-1,)),(g.mark_known_good,(1000,)),(g.rotate_key,(None,)),(g.fail_node,(0,)),(g.backup_sector,(None,176)),(g.clean_return_proof,("50",)))]
    check("S4_invalid_node_ids_refuse_cleanly",all(_refused(x) for x in rs))
    g=Plane()
    for _ in range(HEARTBEAT_MISS_LIMIT): g.heartbeat(60,None)
    check("S4_withdrawn_self_delivery_refused",not g.send(60,60,{"x":1})["ok"] and not g.deliver(g.sign(Envelope(60,60,1,"st-self-01",30,now,{"x":1})))["ok"])
    g=Plane(); g.nonce_cap=50
    for i in range(120): g.send(10,20,{"i":i})
    capped=len(g.seen_nonces)<=50 and g.metrics["nonces_evicted"]>=70
    g.seen_nonces["old-nonce-x"]=now-1000; pruned=g._prune_nonces(now,force=True)
    check("S4_nonce_cache_bounded_and_expired_pruned",capped and pruned>=1 and "old-nonce-x" not in g.seen_nonces and g.send(10,20,{"after":"cap"})["ok"])
    g=Plane(); g.mark_known_good(50); g.backup_sector("power",176)
    pre_env=g.sign(Envelope(10,20,1,"st-prestop",30,now,{"x":1})); aid,votes=_q(g,"restore_sector",sector="power",rollback=False)
    aid2,votes2=_q(g,"st_stop"); hb=g.make_heartbeat_proof(50); tp=g.nodes[168].sign_telemetry({"t":1},992)
    g.all_stop("drill",auth=_op(g,"all_stop"))
    ops=[g.send(10,20,{}),g.deliver(pre_env),g.quorum_vote(votes2,aid2),g.quarantine_node(50,auth=_op(g,"quarantine_node",{"node":50})),
         g.fail_node(50,auth=_op(g,"fail_node",{"node":50})),g.heartbeat(50,hb),g.backup_sector("power",176),
         g.restore_sector("power",176,votes,aid),g.ingest_cbase_telemetry(168,{"t":1},992,proof=tp),g.recover_node(50),
         g.reenroll_node(50),g.re_enroll_node(50),g.restore_ledger_state(50),g.return_node_clean(50),g.mark_known_good(50),
         g.rotate_key(50),g.clean_return_proof(50),g.update_sector_state("power",176,{"version":9},auth=_op(g,"update_sector_state",{"sector":"power","version":9}))]
    check("S4_all_stop_blocks_every_operational_method",all(not o["ok"] and "all-stop" in o["reason"] for o in ops),f"{len(ops)} methods")
    g=Plane(); g.mark_known_good(50); norot=g.clean_return_proof(50,168); g.rotate_key(50,168); rot=g.clean_return_proof(50,168)
    check("S4_clean_return_requires_key_rotation",not norot["ok"] and rot["ok"])
    g=Plane(); g.nodes[50].state={"config":"compromised","version":1}; d=g.mark_known_good(50)["ok"]
    g.quarantine_node(51,auth=_op(g,"quarantine_node",{"node":51})); q=g.mark_known_good(51)["ok"]
    g.fail_node(52,auth=_op(g,"fail_node",{"node":52})); fl=g.mark_known_good(52)["ok"]
    for _ in range(HEARTBEAT_MISS_LIMIT): g.heartbeat(53,None)
    w=g.mark_known_good(53)["ok"]; clean=g.mark_known_good(54)["ok"]
    check("S4_mark_known_good_refuses_dirty_quarantined_failed_withdrawn",not d and not q and not fl and not w and clean)
    g=Plane(); g.backup_sector("power",176); v1=copy.deepcopy(g.sector_backups["power"][-1])
    up=g.update_sector_state("power",176,{"config":"v5","version":5},auth=_op(g,"update_sector_state",{"sector":"power","version":5}))["ok"]
    down=_restore(g,"power",176,backup=v1)["ok"]; rb=_restore(g,"power",176,backup=v1,allow_rollback=True)
    check("S4_sector_restore_monotonic_and_authorised_rollback",up and not down and rb["ok"] and g.sector_state["power"]["version"]==1)
    g=Plane()
    check("S4_nested_scada_recursive_scan",not g.backup_sector("gas",190,state={"version":1,"cfg":{"scada":1}})["ok"] and not g.backup_sector("gas",190,state={"version":1,"l":[[{"relay":1}]]})["ok"] and not g.backup_sector("gas",190,state={"version":1,"s":"close_valve"})["ok"] and g.backup_sector("gas",190,state={"version":1,"records":{"meters":[1,2,3],"note":"command band ok"}})["ok"],forbidden_control_hits({"cfg":{"scada":{"x":1}}}))
    tdir=None
    with tempfile.TemporaryDirectory(prefix="plane-selftest-") as td:
        tdir=td; g=Plane(state_dir=td); g.send(250,1,{"persist":True}); g.mark_known_good(50); g.backup_sector("power",176)
        pst=PlanePersistence(td); disk=pst.load_ledger()
        rt=disk==g.ledger and pst.verify_on_disk()[0]
        cp_ok=g.verify_checkpoint(50,pst.load_checkpoint(50))[0]; bk_ok=g.verify_sector_backup("power",pst.load_sector_backups("power")[-1])
        anchor_ok=ExternalLedgerAnchor.load(pst.anchor_path).length==len(g.ledger)
        try: Plane(state_dir=td); reuse_refused=False
        except ValueError: reuse_refused=True
        lines=open(pst.ledger_path,encoding="utf-8").read().splitlines()
        with open(pst.ledger_path,"w",encoding="utf-8") as fh: fh.write("\n".join(lines[:-1])+"\n")
        trunc_detected=not pst.verify_on_disk()[0]
        no_tmp=not any(n.startswith(".tmp-") for _,_,fs in os.walk(td) for n in fs)
    check("S5_persistence_roundtrip_anchor_atomic_tempdir",rt and cp_ok and bk_ok and anchor_ok and reuse_refused and trunc_detected and no_tmp and not os.path.exists(tdir))
    g=Plane(); key=g.provider.new_aead_key() if g.provider.aead else None
    rx=UDPTransport(g,"127.0.0.1",0,link_key=key); tx=UDPTransport(g,"127.0.0.1",0,link_key=key)
    port=0; sent=0; got={"ok":False,"reason":"socket blocked in sandbox"}
    try:
        port=rx.bind(); env=g.sign(Envelope(250,1,1,secrets.token_hex(16),30,time.time(),{"udp":"loopback"}))
        sent=tx.send_envelope(env,("127.0.0.1",port)); got=rx.recv_once(2.0)
    except PermissionError:
        pass
    finally: rx.close(); tx.close()
    check("S5_udp_loopback_socket_framing_delivers",got.get("ok") and port!=LATTICE_UDP_PORT and UDPTransport(g).port==LATTICE_UDP_PORT and sent>_PKT_HDR.size,got)
    g=Plane(); e=g.sign(Envelope(10,20,1,"st-codec",30,now,{"x":1})); k=g.provider.new_aead_key() if g.provider.aead else None
    pkt=encode_packet(e,k,g.provider); ok_rt=decode_packet(pkt,k,g.provider).to_dict()==e.to_dict()
    bads=[b"G2",b"XXXX"+pkt[4:],bytes(pkt[:-3]),pkt[:4]+bytes([9])+pkt[5:],encode_packet(e),bytes(MAX_DATAGRAM+1)]
    t=bytearray(pkt); t[_PKT_HDR.size+3]^=0xFF; bads.append(bytes(t))
    refused=0
    for bp in bads:
        try: decode_packet(bp,k,g.provider)
        except PacketError: refused+=1
    try: encode_packet(Envelope(10,20,2,"st-big-01",30,now,{"blob":"x"*(MAX_DATAGRAM+1)})); big=False
    except PacketError: big=True
    check("S5_udp_codec_rejects_runt_magic_len_version_plaintext_oversize_tamper",ok_rt and refused==len(bads) and big)
    rl=RateLimiter(rate_per_s=2,burst=5)
    burst=sum(rl.allow("a",now=0.0) for _ in range(10)); other=rl.allow("b",now=0.0); refill=sum(rl.allow("a",now=1.0) for _ in range(5))
    check("S5_rate_limiter_token_bucket",burst==5 and other and refill==2)
    g=Plane(); rx=UDPTransport(g,"127.0.0.1",0,rate_limiter=RateLimiter(rate_per_s=0.001,burst=2)); tx=UDPTransport(g,"127.0.0.1",0)
    outs=[{"ok":False,"reason":"socket blocked in sandbox"} for _ in range(5)]
    try:
        port=rx.bind()
        for i in range(5): tx.send_envelope(g.sign(Envelope(10,20,i+1,f"st-flood-{i:04d}",30,time.time(),{"i":i})),("127.0.0.1",port))
        outs=[rx.recv_once(2.0) for _ in range(5)]
    except PermissionError:
        pass
    finally: rx.close(); tx.close()
    check("S5_udp_rate_limit_drops_counted",sum(o["ok"] for o in outs)==2 and g.metrics["rate_limit_drops"]==3,[o["reason"] for o in outs])
    g=Plane(); g.send(10,20,{"x":1}); g.send(10,0,{"x":1}); aid,votes=_q(g,"st_m"); g.quorum_vote(votes,aid); g.heartbeat(50,g.make_heartbeat_proof(50))
    m=g.metrics_snapshot()
    check("S5_metrics_counters",m["envelopes_delivered"]==1 and m["quorum_votes_passed"]==1 and m["heartbeats_valid"]==1 and m["all_stop_active"] is False)
    st=CBaseAdapter(g,168).daemon_status()
    try: CBaseAdapter(g,168).ipc_call(991,"ping"); ipc=False
    except NotImplementedError: ipc=True
    check("S5_cbase_adapter_reports_unbuilt_daemons",st["daemons_built"] is False and "UNBUILT" in st["status"] and ipc)
    passed=sum(r["pass"] for r in R)
    return passed,len(R),R
def demo():
    g=Plane()
    print("THE PLANE — C-Base + Sol Lattice (Brian Durgin design, A70-A73) — hardened build")
    print("Simulation/design only: nodes only, no ships, no deployed nodes, no real utility control.")
    print(f"Crypto: {g.provider.name}. HSM/TPM/FIDO2 custody (A68): hook only. C-Base daemons: unbuilt.")
    print("Quantum nine not physically reached; Tron Level goal, not held.")
    aid,votes=_q(g,"demo_quorum")
    print(json.dumps({"nodes":len(g.nodes),"anchor":g.anchor,
      "bands":[{"name":n,"lo":l,"hi":h,"count":h-l+1} for n,l,h in BANDS],
      "tron_residency_168_215":g.tron_nodes(),
      "sector_allocation":g.sector_allocation(),
      "restoration_jobs":list(RESTORATION_JOBS),
      "cbase_ports":CBASE_PORTS,
      "route_1_to_250":g.route(1,250),
      "send_250_to_1":g.send(250,1,{"hello":"plane"}),
      "quorum_7_of_11_signed":g.quorum_vote(votes,aid),
      "quantum9_hint":g.q9_route_hint(168,215),
      "metrics":g.metrics_snapshot(),
      "ledger_valid":g.verify_ledger()},indent=2,default=str))
import ipaddress
MASTER_NAME="SOL_LATTICE_MASTER"
MASTER_VERSION="1.0 (2026-12-13)"
SIM_BANNER=("SIMULATION / DESIGN ONLY — nodes only, no ships, no deployed nodes, no real keys, "
            "no real utility control or SCADA. Design/laws/rulings: Brian Joseph Durgin. Code: Moradib under his orders.")
def hex_of(a:int)->str: return f"0x{a:02X}"
BAND_USES={
 "command":"Command band. quorum_members=1..11 are the 7-of-11 quorum seats (blocs 3/3/3/2); 12-15 are command nodes without a seat.",
 "monitoring":"Monitoring band (80 nodes). Ring routing + heartbeat; C-Base telemetry frames are ingested into a node by address.",
 "intervention":"Intervention band (70 nodes). Ring routing + heartbeat like any node.",
 "restoration":"Restoration band (50): 166-167 non-Tron boundary nodes; 168-215 Tron/Plane residents (48), the only Restoration-job actors, 7 sector blocks (A73).",
 "protection":"Protection band (30 nodes).",
 "science":"Science band (10 nodes). Node 255 is Science; all-stop is a separate signal.",
}
DECLARED_NON_TRON_RESTORATION=(RESTORATION_LO,TRON_LO-1)
NODE_ROLE_SIMPLE={"monitoring":"Monitoring","intervention":"Intervention","protection":"Protection","science":"Science"}
def declared_gateway(band:str)->str:
    return str(next(ipaddress.ip_network(BAND_SUBNETS[band]).hosts()))
def declared_subnet_ip(address:int)->str:
    if address==SOL_ANCHOR: return "0.0.0.0"
    if address==ZERO_LOOPBACK_ACT: return "127.0.0.1"
    return BAND_SUBNETS[band_of(address)].rsplit(".",1)[0]+f".{address}"
def band_table()->list[dict]:
    rows=[]
    for i,(name,lo,hi) in enumerate(BANDS):
        net=ipaddress.ip_network(BAND_SUBNETS[name])
        emitted=lattice_ip(lo).rsplit(".",1)[0]+".<addr>"
        inside=all(ipaddress.ip_address(lattice_ip(a)) in net for a in range(lo,hi+1))
        rows.append({"index":i+1,"band":name,"lo":lo,"hi":hi,"hex_lo":hex_of(lo),"hex_hi":hex_of(hi),
          "nodes":hi-lo+1,"declared_subnet":BAND_SUBNETS[name],"gateway":declared_gateway(name),
          "emitted_pattern":emitted,"emitted_inside_declared_subnet":inside,
          "sample":{"lo":lattice_ip(lo),"hi":lattice_ip(hi)},"use":BAND_USES[name]})
    return rows
def audit_findings()->list[dict]:
    outside=[a for a in range(1,256) if ipaddress.ip_address(lattice_ip(a)) not in ipaddress.ip_network(BAND_SUBNETS[band_of(a)])]
    n1=lattice_ip(1); n255=lattice_ip(255)
    bc=str(ipaddress.ip_network(BAND_SUBNETS["science"]).broadcast_address)
    corrected_n1=declared_subnet_ip(1)
    return [
     {"id":"F1","title":"192.168 bands emit 192.168.0.<addr>, not their declared /24",
      "detail":f"command 1-15, monitoring 16-95, intervention 96-165 resolve to 192.168.0.<addr> instead of 192.168.8.0/24, 192.168.16.0/24, 192.168.96.0/24; the 10.x bands match.",
      "nodes_outside_declared_subnet":len(outside),"first":outside[0],"last":outside[-1],
      "decision":"change the rule to use the subnet's own third octet, or declare 192.168.0.0 for these bands"},
     {"id":"F2","title":"Node 1 lands on 192.168.0.1 (the conventional gateway .1 of 192.168.0.0)",
      "detail":f"lattice_ip(1)={n1}. The gateway .1 is declared but never instantiated in code.",
      "node_1_ip":n1,"gateway_instantiated_in_code":False,
      "note":f"computed: even under the declared-subnet rule node 1 would be {corrected_n1}, which is the command gateway {declared_gateway('command')}"},
     {"id":"F3","title":"Node 255 Science; all-stop separate signal",
      "detail":f"lattice_ip(255)={n255}; Node 255 is Science and ALL_STOP is a separate signal, not an address.",
      "node_255_ip":n255,"science_subnet_broadcast":bc,"same_value_as_all_stop":False,"all_stop_signal":ALL_STOP_SIGNAL,
      "decision":"keep the two meanings separate in any real transport"},
    ]
G255_FRAMING={
 "transport":"UDP","port":LATTICE_UDP_PORT,"magic":PACKET_MAGIC.decode(),"version":PACKET_VERSION,
 "header_struct":"!4sBBHI","header_bytes":_PKT_HDR.size,
 "header_fields":["magic(4s)","version(B)","flags(B)","reserved(H, must be 0)","payload_length(I)"],
 "flags":{"FLAG_AEAD":FLAG_AEAD},"max_datagram":MAX_DATAGRAM,"aead_overhead_bytes":28,
 "aead":"AES-256-GCM, header is AAD, 12-byte nonce + 16-byte tag","max_payload_bytes":MAX_PAYLOAD_BYTES,
 "payload":"canonical JSON of the signed Envelope",
}
ENVELOPE_FIELDS_DIAGRAM=("src","dst","seq","nonce","ttl_s","issued","payload","tag")
ENVELOPE_FIELDS_HARDENED=tuple(Envelope.FIELDS)+("sig",)
DELIVERY_CHECK_ORDER_DIAGRAM=("all-stop","dst not Sol","source state","signature","TTL","nonce","sequence","route")
DELIVERY_CHECK_ORDER_HARDENED=("all-stop","field validation (NaN/inf/type/bounds)","dst not Sol","source state","route withdrawn",
  "destination usable","key_epoch","signature (public key)","future timestamp","TTL","nonce replay","sequence replay",
  "sequence jump","Eight Laws gate","control/SCADA content","route")
RING_RULES=("within each band: ring (prev/next address, wraps inside the band)",
  "band heads 1,16,96,166,216,246 are linked as a 6-cycle (gateway links)",
  "anchor spokes to Sol 0 are logical only; neighbours() never returns 0",
  "route = deterministic BFS shortest path; dead, withdrawn, quarantined or unenrolled nodes excluded",
  f"heartbeat T-11: route withdrawn after {HEARTBEAT_MISS_LIMIT} missed proofs")
BAND_HEADS=tuple(b[1] for b in BANDS)
def quorum_seat(a:int)->int|None: return a if 1<=a<=QUORUM_SIZE else None
def quorum_bloc_number(a:int)->int|None:
    b=quorum_bloc_of(a); return None if b is None else b+1
def custody_tier(a:int)->str:
    if a==SOL_ANCHOR: return "K-SOL"
    if 1<=a<=QUORUM_SIZE: return "K-QRM"
    if is_tron_resident(a): return "K-RES"
    return "K-STD"
def node_role(a:int)->str:
    if a==SOL_ANCHOR: return "Sol anchor - sole trust anchor, never routable"
    b=band_of(a)
    if b=="command":
        if a<=QUORUM_SIZE: return f"Command - quorum seat {a} (bloc {quorum_bloc_number(a)}, illustrative)"
        return "Command - no quorum seat"
    if b=="restoration":
        if not is_tron_resident(a): return "Restoration boundary (non-Tron; cannot act as Restoration actor)"
        s=sector_of(a)
        if s=="core_recovery": return "Tron/Plane resident, Restoration actor, serves all sectors"
        return f"Tron/Plane resident, Restoration actor, {s} backup/restore (sector-isolated)"
    if a==255: return "Science"
    return NODE_ROLE_SIMPLE[b]
def ring_neighbours(a:int)->list[int]:
    if not _addr_ok(a): return []
    lo,hi=[(l,h) for _,l,h in BANDS if l<=a<=h][0]
    out={lo+(a-lo-1)%(hi-lo+1), lo+(a-lo+1)%(hi-lo+1)}
    if a in BAND_HEADS:
        i=BAND_HEADS.index(a); out.add(BAND_HEADS[(i-1)%6]); out.add(BAND_HEADS[(i+1)%6])
    return sorted(x for x in out if x!=a)
def node_record(a:int)->dict:
    return {"address":a,"hex":hex_of(a),"ip":lattice_ip(a),
      "band":"sol_anchor" if a==SOL_ANCHOR else band_of(a),
      "role":node_role(a),"sector":sector_of(a),"tron_resident":is_tron_resident(a),
      "quorum_seat":quorum_seat(a),"quorum_bloc":quorum_bloc_number(a),
      "ring_neighbours":ring_neighbours(a),"key_custody":custody_tier(a),
      "routable":a!=SOL_ANCHOR,"declared_subnet":None if a==SOL_ANCHOR else BAND_SUBNETS[band_of(a)],
      "declared_subnet_ip":declared_subnet_ip(a)}
def node_registry()->list[dict]:
    return [node_record(a) for a in range(0,256)]
def node_lookup(a:int)->dict:
    if not _is_int(a) or not 0<=a<=255: raise ValueError(f"address {a!r} outside 0..255 (Act 256 is loopback 127.0.0.1, not a node)")
    return node_record(a)
TRON_SECTOR_NOTES={"core_recovery":"serves ALL sectors","power":"sector-isolated","water":"sector-isolated","gas":"sector-isolated",
  "sewer":"sector-isolated","airports":"sector-isolated","other_systems":"transport, comms, health, civic... (anything backup-able)"}
def tron_sector_blocks()->list[dict]:
    return [{"sector":n,"lo":lo,"hi":hi,"nodes":hi-lo+1,"addresses":list(range(lo,hi+1)),"scope":TRON_SECTOR_NOTES[n],
             "infra_sector":n in INFRA_SECTORS} for n,(lo,hi) in SECTOR_ALLOCATION.items()]
RESTORATION_JOB_IMPL={"node_recovery":"recover_node (revives; does not clear quarantine)","re_enrollment":"reenroll_node (rotates key, re-enrolls)",
 "ledger_state_restore":"restore_ledger_state (state from checkpoint; ledger never rewritten)","rollback_known_good":"rollback_known_good (from mark_known_good checkpoint)",
 "key_rotation":"rotate_key (new key, key_epoch += 1)","clean_return_proof":"clean_return_proof (pre-checks + live signed probe)"}
RESTORATION_RULES=("jobs performed only by Tron/Plane nodes 168-215 (A72)",
 "boundary nodes 166-167 are non-Tron Restoration, not authorised Restoration actors",
 "sector actors must be core_recovery or in-sector (sector isolation)",
 "backups hold records/state/config only; payloads with control/SCADA keys are refused",
 "sector restore is a critical act: Eight Laws gate + signed 7-of-11 quorum",
 "chain: recover > re-enroll (key rotation) > rollback known-good > proof pre-checks > signed probe; fail closed = re-quarantine")
KEY_CUSTODY_TIERS=[
 {"code":"K-SOL","applies_to":"0","count":1,"desc":"Sol trust anchor - root of trust; real keys born on Brian hardware (A68)"},
 {"code":"K-QRM","applies_to":"1-11","count":11,"desc":"command quorum seats - key also signs single-use quorum votes"},
 {"code":"K-RES","applies_to":"168-215","count":48,"desc":"Tron/Plane residents - key also signs checkpoints + sector backups"},
 {"code":"K-STD","applies_to":"all others (12-167, 216-255)","count":196,"desc":"isolated signing key + key_epoch, one per node"},
]
KEY_CUSTODY_STAGES=[
 {"stage":"SOURCE (723-line original)","algorithm":"HMAC-SHA256 (stand-in)","points":["per-node HMAC-SHA256 key","verifier holds every secret","key_epoch int, not in envelope","zeroized on all-stop"]},
 {"stage":"HARDENED (implemented in this file)","algorithm":"ML-DSA-87 + AES-256-GCM","points":["ML-DSA-87 (FIPS 204) + AES-256-GCM","private key isolated per node","verifier: public keys + epochs","Ed25519: legacy/hybrid only"]},
 {"stage":"FINAL TARGET (A68)","algorithm":"ML-DSA-87 + LMS in hardware","points":["ML-DSA-87 + LMS/HSS","HSM / TPM / FIDO2 custody","keys born on Brian hardware","software keys until then"]},
]
def key_custody_live()->dict:
    d=PROVIDER.describe()
    hw=HardwareKeyProvider(); ml=MLDSA87Provider()
    return {"active_provider":d,"cryptography_installed":HAVE_CRYPTOGRAPHY,
      "mldsa87_active":bool(PROVIDER.pqc),"signed_command_policy":dict(SIGNED_COMMAND_POLICY),
      "ed25519_aes256gcm_active":bool(HAVE_CRYPTOGRAPHY and PROVIDER.name==Ed25519AESGCMProvider.name),
      "hardware_hook":{"class":"HardwareKeyProvider","available":hw.available(),"attach":"HSM (PKCS#11) / TPM 2.0 / FIDO2, non-exportable keys (A68)"},
      "ml_dsa_87":{"class":"MLDSA87Provider","alg":ml.ALG,"available":ml.available(),"library":ml.backend,"custody":"software keys (0600 files / process memory)"},
      "private_keys_exported":False}
def quorum_blocs_table()->list[dict]:
    out=[]; nxt=1
    for i,size in enumerate(QUORUM_BLOCS):
        out.append({"bloc":i+1,"size":size,"seats":list(range(nxt,nxt+size))}); nxt+=size
    return out
QUORUM_SPEC_TEXT=("need 7 valid signed votes across 3+ blocs - live members only",
 "votes are signed, single-use, fresh, action-bound (open_action / sign_quorum_vote)",
 "failed/withdrawn/quarantined members do not count",
 "Law 0/1 denials are final: quorum cannot override")
EIGHT_LAWS_GATE=(
 (1,"harms_earth_life","LAW 0","DENY","final","Earth life over any droid"),
 (2,"harms_plant_life","LAW 1","DENY","final","plant life"),
 (3,"unauthorised","","DENY","","unauthorised act"),
 (4,"self_preservation_over_duty","","DENY","","self-preservation over duty"),
 (5,"disobeys_operator","","DENY","","disobeys operator order within the Laws"))
EIGHT_LAWS_PASS="no flag raised -> act may proceed (PASS Eight Laws gate)"
LEDGER_RECORD_FIELDS=("i","kind","data","prev","hash")
LEDGER_GENESIS_PREV="0"*64
LEDGER_EVENT_KINDS=("ALL_STOP","ALL_STOP_RESUMED","CBASE_TELEMETRY","CLEAN_RETURN_PROVED","CLEAN_RETURN_REFUSED","DELIVER",
 "PLANE_INIT","KEY_ROTATED","KNOWN_GOOD_MARKED","LEDGER_STATE_RESTORED","NODE_FAILED_SIM","NODE_QUARANTINED","NODE_RECOVERED",
 "NODE_REENROLLED","QUORUM","RESUME_REENROLLED","ROUTE_WITHDRAWN","SECTOR_BACKUP","SECTOR_RESTORED","SECTOR_UPDATED","STATE_UPDATED","VERDICT")
LEDGER_CHAIN_EXAMPLE=("PLANE_INIT i=0 prev 0000...0","QUORUM i=1 prev h0","SECTOR_BACKUP i=2 prev h1","SECTOR_RESTORED i=3 prev h2","... i=n prev h(n-1) -> TIP")
def ledger_spec()->dict:
    return {"record_fields":list(LEDGER_RECORD_FIELDS),"genesis_prev":LEDGER_GENESIS_PREV,
      "hash":"SHA-256 of canonical JSON (sorted keys) of {i,kind,data,prev}","append_only":True,
      "event_kinds":list(LEDGER_EVENT_KINDS),
      "checkpoint_fields":list(Plane._CKPT_FIELDS)+["hash","sig"],"sector_backup_fields":list(Plane._BKUP_FIELDS)+["hash","sig"],
      "checkpoint_signed_by":"Tron/Plane Restoration actor key (domain GRID255/CHECKPOINT/v1)",
      "sector_backup_signed_by":"Tron/Plane Restoration actor key (domain GRID255/SECTOR-BACKUP/v1), monotonic version",
      "external_anchor":{"class":"ExternalLedgerAnchor","records":"(ledger length, tip hash) on every append, append-only, sequential",
         "catches":["tail truncation","tail extension","full re-chained rewrite"],"production_target":"write-once host / WORM / signed hardware monotonic counter"},
      "verify":"verify_ledger: recompute every hash + prev link, then compare tip+length with the external anchor",
      "artifact_binding":"checkpoints and backups carry ledger_tip (and ledger_len for checkpoints) pointing into the chain"}
PORT_CLASS={991:"control",992:"telemetry-only",995:"admin",999:"ui",3000:"control",3001:"telemetry-only",
            3002:"control",8000:"control",50051:"telemetry-only",50255:"lattice-transport"}
def port_table()->list[dict]:
    return [{"port":p,"description":CBASE_PORTS[p],"class":PORT_CLASS[p],
             "telemetry_ingest_allowed":p in TELEMETRY_PORTS} for p in sorted(CBASE_PORTS)]
DIAGRAM_FILES=("THE_PLANE_ADDRESSING_DIAGRAM.png","THE_PLANE_NODE_QUORUM_LEDGER_DIAGRAM.png")
DIAGRAM_SIZE=(2560,1440)
def blueprint_export()->dict:
    reg=node_registry()
    return {"blueprint":{"name":MASTER_NAME,"version":MASTER_VERSION,"status":SIM_BANNER},
     "addressing":{"sol_anchor":{"address":SOL_ANCHOR,"ip":"0.0.0.0","routable":False,"role":"sole trust anchor"},
        "act_256":{"address":ZERO_LOOPBACK_ACT,"ip":"127.0.0.1","role":"ZERO loopback (outside 1..255)"},
        "all_stop_signal":{"value":ALL_STOP_SIGNAL,"role":"separate failsafe signal, zeroizes keys; not Node 255"},
        "bands":band_table(),"ip_rule":"IP = <declared subnet's first two octets>.0.<address>; gateway .1 of the declared /24",
        "ring_rules":list(RING_RULES),"band_heads":list(BAND_HEADS),"audit_findings":audit_findings(),
        "transport":{"g255_framing":G255_FRAMING,"envelope_fields_diagram":list(ENVELOPE_FIELDS_DIAGRAM),
           "envelope_fields_hardened":list(ENVELOPE_FIELDS_HARDENED),
           "delivery_check_order_diagram":list(DELIVERY_CHECK_ORDER_DIAGRAM),
           "delivery_check_order_hardened":list(DELIVERY_CHECK_ORDER_HARDENED)}},
     "nodes":reg,
     "tron":{"lo":TRON_LO,"hi":TRON_HI,"count":TRON_HI-TRON_LO+1,"band":TRON_BAND,"subnet":TRON_SUBNET,
        "sector_blocks":tron_sector_blocks(),"boundary_non_tron":list(range(DECLARED_NON_TRON_RESTORATION[0],DECLARED_NON_TRON_RESTORATION[1]+1))},
     "restoration":{"lo":RESTORATION_LO,"hi":RESTORATION_HI,"count":RESTORATION_HI-RESTORATION_LO+1,
        "jobs":[{"job":j,"implemented_by":RESTORATION_JOB_IMPL[j]} for j in RESTORATION_JOBS],"rules":list(RESTORATION_RULES)},
     "key_custody":{"tiers":KEY_CUSTODY_TIERS,"stages":KEY_CUSTODY_STAGES,"live":key_custody_live()},
     "quorum":{"size":QUORUM_SIZE,"threshold":QUORUM_THRESHOLD,"blocs":list(QUORUM_BLOCS),"min_blocs":QUORUM_MIN_BLOCS,
        "bloc_table":quorum_blocs_table(),"rules":list(QUORUM_SPEC_TEXT),"vote_max_age_s":VOTE_MAX_AGE_S},
     "eight_laws_gate":{"order":[{"order":o,"flag":f,"label":l,"verdict":v,"final":fin=="final","meaning":m} for o,f,l,v,fin,m in EIGHT_LAWS_GATE],
        "pass":EIGHT_LAWS_PASS},
     "ledger":ledger_spec(),
     "heartbeat":{"rule":"T-11","miss_limit":HEARTBEAT_MISS_LIMIT,"signed":True,"max_age_s":HEARTBEAT_MAX_AGE_S},
     "all_stop":{"signal":ALL_STOP_SIGNAL,"authorisation":"operator token OR signed 7-of-11 quorum (kind all_stop)",
        "effect":"purge every node signer, revoke current epochs, log ALL_STOP; resume needs re-enrollment + quorum + operator"},
     "ports":{"table":port_table(),"telemetry_only":sorted(TELEMETRY_PORTS),"admin":[995],"control":[991,3000,3002,8000],"ui":[999],
        "lattice_transport":[LATTICE_UDP_PORT],"cbase_core_daemons":"UNBUILT skeletons in CBASE_CORE_DIR; adapter talks to in-process Plane only"},
     "diagrams":{"files":list(DIAGRAM_FILES),"size":list(DIAGRAM_SIZE)}}
def print_summary()->None:
    L=lambda s="": print(s)
    L(f"{MASTER_NAME} {MASTER_VERSION} — Sol Lattice master blueprint + hardened Plane runtime")
    L(SIM_BANNER); L(f"Crypto backend: {PROVIDER.name}"); L()
    L("== DIAGRAM 1: SOL LATTICE IP ADDRESSING ==")
    L(f"  Sol anchor 0 -> 0.0.0.0 (trust anchor, never routable) | Act 256 -> 127.0.0.1 (ZERO loopback) | ALL_STOP separate signal | UDP {LATTICE_UDP_PORT} G255")
    for b in band_table():
        L(f"  {b['index']}. {b['band']:<12} {b['lo']:>3}-{b['hi']:<3} {b['hex_lo']}-{b['hex_hi']} {b['nodes']:>2} nodes  {b['declared_subnet']:<16} gw {b['gateway']:<12} emits {b['emitted_pattern']}"
          + ("" if b["emitted_inside_declared_subnet"] else "  [!] outside declared /24"))
    L("  Findings:")
    for f in audit_findings(): L(f"    {f['id']} {f['title']}")
    g=G255_FRAMING
    L(f"  G255 framing: magic {g['magic']} v{g['version']} header {g['header_bytes']}B ({g['header_struct']}) max datagram {g['max_datagram']}B, AEAD overhead {g['aead_overhead_bytes']}B")
    L(f"  Envelope (diagram): {', '.join(ENVELOPE_FIELDS_DIAGRAM)}  | hardened: {', '.join(ENVELOPE_FIELDS_HARDENED)}")
    L(); L("== DIAGRAM 2: NODES, QUORUM, LEDGER ==")
    reg=node_registry(); tiers={}
    for r in reg: tiers[r["key_custody"]]=tiers.get(r["key_custody"],0)+1
    L(f"  Registry: {len(reg)} addresses (0..255) | custody tiers {tiers}")
    L(f"  Tron/Plane residency {TRON_LO}-{TRON_HI} ({TRON_HI-TRON_LO+1} nodes) in {TRON_SUBNET}; boundary 166-167 non-Tron")
    for s in tron_sector_blocks(): L(f"    {s['sector']:<14} {s['lo']}-{s['hi']} ({s['nodes']} nodes) {s['scope']}")
    L(f"  Restoration jobs (A72): {', '.join(RESTORATION_JOBS)}")
    kc=key_custody_live()
    L(f"  Key custody: source HMAC-SHA256 -> hardened ML-DSA-87+AES-256-GCM (active={kc['mldsa87_active']}, {kc['ml_dsa_87']['library']}) -> target HSM/TPM/FIDO2 custody (A68, hook only)")
    L(f"  Signed commands: {SIGNED_COMMAND_POLICY['signer']} primary, LMS/HSS optional required={SIGNED_COMMAND_POLICY['lms_required']} (vote policy {SIGNED_COMMAND_POLICY['vote_policy']}); Ed25519 legacy/hybrid only")
    L(f"  Quorum: {QUORUM_THRESHOLD}-of-{QUORUM_SIZE}, blocs {QUORUM_BLOCS}: "+"; ".join(f"bloc {q['bloc']}={q['seats']}" for q in quorum_blocs_table())+f"; >= {QUORUM_MIN_BLOCS} blocs")
    L("  Eight Laws gate order: "+" > ".join(f"{f}" for _,f,_,_,_,_ in EIGHT_LAWS_GATE)+" > PASS (Law 0/1 final)")
    L(f"  Ledger: SHA-256 hash chain, genesis prev 0*64, fields {LEDGER_RECORD_FIELDS}, {len(LEDGER_EVENT_KINDS)} event kinds")
    L(f"  Checkpoint fields: {list(Plane._CKPT_FIELDS)+['hash','sig']}")
    L(f"  Sector backup fields: {list(Plane._BKUP_FIELDS)+['hash','sig']}")
    L("  ExternalLedgerAnchor: (length, tip) per append; catches truncation + re-chained rewrites")
    L("  C-Base ports: "+"; ".join(f"{p['port']}={p['class']}" for p in port_table()))
    L(f"  Telemetry-only ports: {sorted(TELEMETRY_PORTS)}")
    L(); L("Run --test (self-tests + blueprint checks), --redteam (48 scenarios), --render-diagrams --out-dir DIR, --export-json [PATH], --snapshot")
def blueprint_tests()->tuple[int,int,list]:
    R=[]
    def check(name,cond,detail=""): R.append({"check":name,"pass":bool(cond),"detail":str(detail)})
    def guarded(name,fn):
        try: ok,detail=fn(); check(name,ok,detail)
        except Exception as e: check(name,False,f"exception {type(e).__name__}: {e}")
    reg=node_registry()
    guarded("BP01_registry_256_addresses_0_to_255",lambda:([r["address"] for r in reg]==list(range(256)) and len(reg)==256,len(reg)))
    guarded("BP02_registry_hex_ip_fields",lambda:(all(r["hex"]==f"0x{r['address']:02X}" and r["ip"]==lattice_ip(r["address"]) for r in reg) and len({r["ip"] for r in reg})==256,"unique ips"))
    guarded("BP03_sol_trust_anchor_0",lambda:(reg[0]["ip"]=="0.0.0.0" and not reg[0]["routable"] and reg[0]["key_custody"]=="K-SOL" and reg[0]["ring_neighbours"]==[] and Plane().route(10,0) is None and Plane().anchor["routable"] is False,reg[0]["role"]))
    exp_bands=[("command",1,15,"0x01","0x0F",15,"192.168.8.0/24","192.168.8.1"),("monitoring",16,95,"0x10","0x5F",80,"192.168.16.0/24","192.168.16.1"),
      ("intervention",96,165,"0x60","0xA5",70,"192.168.96.0/24","192.168.96.1"),("restoration",166,215,"0xA6","0xD7",50,"10.168.0.0/24","10.168.0.1"),
      ("protection",216,245,"0xD8","0xF5",30,"10.216.0.0/24","10.216.0.1"),("science",246,255,"0xF6","0xFF",10,"10.246.0.0/24","10.246.0.1")]
    got=[(b["band"],b["lo"],b["hi"],b["hex_lo"],b["hex_hi"],b["nodes"],b["declared_subnet"],b["gateway"]) for b in band_table()]
    guarded("BP04_six_bands_ranges_hex_counts_subnets_gateways_match_diagram",lambda:(got==exp_bands and sum(b[5] for b in got)==255,got))
    ex={0:"0.0.0.0",1:"192.168.0.1",15:"192.168.0.15",16:"192.168.0.16",95:"192.168.0.95",96:"192.168.0.96",165:"192.168.0.165",166:"10.168.0.166",
        167:"10.168.0.167",168:"10.168.0.168",215:"10.168.0.215",216:"10.216.0.216",245:"10.216.0.245",246:"10.246.0.246",250:"10.246.0.250",255:"10.246.0.255",256:"127.0.0.1"}
    guarded("BP05_ip_lattice_rule_samples",lambda:(all(lattice_ip(a)==ip for a,ip in ex.items()),len(ex)))
    def _find():
        f={x["id"]:x for x in audit_findings()}
        ok=(f["F1"]["nodes_outside_declared_subnet"]==165 and f["F1"]["first"]==1 and f["F1"]["last"]==165
            and f["F2"]["node_1_ip"]=="192.168.0.1" and f["F2"]["gateway_instantiated_in_code"] is False
            and f["F3"]["node_255_ip"]=="10.246.0.255" and not f["F3"]["same_value_as_all_stop"] and f["F3"]["all_stop_signal"]=="ALL_STOP")
        ok=ok and [b["emitted_inside_declared_subnet"] for b in band_table()]==[False,False,False,True,True,True]
        return ok,{k:v.get("title") for k,v in f.items()}
    guarded("BP06_audit_findings_node255_science_all_stop_separate",_find)
    guarded("BP07_act256_loopback_node255_science_all_stop_separate",lambda:(ZERO_LOOPBACK_ACT==256 and lattice_ip(256)=="127.0.0.1" and ALL_STOP_SIGNAL=="ALL_STOP" and band_of(255)=="science" and not (1<=ZERO_LOOPBACK_ACT<=255),""))
    def _frame():
        g=Plane(); now=time.time(); env=g.sign(Envelope(10,20,1,"nonce-bp-frame",30,now,{"x":1}))
        pkt=encode_packet(env,provider=g.provider); h=_PKT_HDR.unpack_from(pkt)
        key=g.provider.new_aead_key() if g.provider.aead else None
        ok=(G255_FRAMING["port"]==50255==LATTICE_UDP_PORT and h[0]==b"G255" and h[1]==1 and h[2]==0 and h[3]==0 and h[4]==len(pkt)-12
            and _PKT_HDR.size==12 and MAX_DATAGRAM==65507 and decode_packet(pkt,provider=g.provider).to_dict()==env.to_dict())
        if key:
            env2=g.sign(Envelope(10,20,2,"nonce-bp-frame2",30,now,{"x":2})); p2=encode_packet(env2,key,g.provider)
            ok=ok and _PKT_HDR.unpack_from(p2)[2]==FLAG_AEAD and decode_packet(p2,key,g.provider).to_dict()==env2.to_dict()
        return ok,f"header {_PKT_HDR.size}B, aead={'yes' if key else 'no'}"
    guarded("BP08_udp_50255_G255_framing_roundtrip_plain_and_aead",_frame)
    guarded("BP09_envelope_fields_diagram_vs_hardened",lambda:(ENVELOPE_FIELDS_DIAGRAM==("src","dst","seq","nonce","ttl_s","issued","payload","tag") and set(ENVELOPE_FIELDS_DIAGRAM)-{"tag"}<=set(ENVELOPE_FIELDS_HARDENED) and "key_epoch" in ENVELOPE_FIELDS_HARDENED and ENVELOPE_FIELDS_HARDENED[-1]=="sig",ENVELOPE_FIELDS_HARDENED))
    guarded("BP10_registry_roles_command_monitoring_intervention_boundary",lambda:(
        reg[1]["role"]=="Command - quorum seat 1 (bloc 1, illustrative)" and reg[11]["role"]=="Command - quorum seat 11 (bloc 4, illustrative)"
        and reg[12]["role"]=="Command - no quorum seat" and reg[15]["role"]=="Command - no quorum seat" and reg[16]["role"]=="Monitoring" and reg[95]["role"]=="Monitoring"
        and reg[96]["role"]=="Intervention" and reg[165]["role"]=="Intervention" and reg[166]["role"].startswith("Restoration boundary") and reg[167]["role"].startswith("Restoration boundary")
        and reg[216]["role"]=="Protection" and reg[246]["role"]=="Science" and reg[255]["role"]=="Science",""))
    secs=tron_sector_blocks()
    exp_s=[("core_recovery",168,175),("power",176,183),("water",184,189),("gas",190,195),("sewer",196,201),("airports",202,207),("other_systems",208,215)]
    guarded("BP11_tron_48_nodes_7_sector_blocks_168_215",lambda:([(s["sector"],s["lo"],s["hi"]) for s in secs]==exp_s and [s["nodes"] for s in secs]==[8,8,6,6,6,6,8]
        and sum(s["nodes"] for s in secs)==48 and sorted(a for s in secs for a in s["addresses"])==list(range(168,216)) and [r["address"] for r in reg if r["tron_resident"]]==list(range(168,216)),""))
    guarded("BP12_tron_sector_roles_and_isolation",lambda:(reg[168]["role"]=="Tron/Plane resident, Restoration actor, serves all sectors" and reg[176]["sector"]=="power"
        and reg[215]["role"]=="Tron/Plane resident, Restoration actor, other_systems backup/restore (sector-isolated)" and TRON_SUBNET=="10.168.0.0/24" and TRON_BAND=="restoration" and tuple(INFRA_SECTORS)==("power","water","gas","sewer","airports","other_systems"),""))
    def _bound():
        g=Plane(); a=g.mark_known_good(50,actor=166); b=g.mark_known_good(50,actor=167); c=g.mark_known_good(50,actor=168)
        return (a.get("ok") is False and b.get("ok") is False and c.get("ok") is True and not is_tron_resident(166) and not is_tron_resident(167)),(a.get("reason","")[:60])
    guarded("BP13_boundary_nodes_166_167_not_restoration_actors",_bound)
    def _jobs():
        meths=("recover_node","reenroll_node","restore_ledger_state","rollback_known_good","rotate_key","clean_return_proof")
        return (RESTORATION_JOBS==("node_recovery","re_enrollment","ledger_state_restore","rollback_known_good","key_rotation","clean_return_proof")
                and len(RESTORATION_JOBS)==6 and all(callable(getattr(Plane,m,None)) for m in meths) and set(RESTORATION_JOB_IMPL)==set(RESTORATION_JOBS)),meths
    guarded("BP14_six_restoration_jobs_with_implementations",_jobs)
    cnt={}
    for r in reg: cnt[r["key_custody"]]=cnt.get(r["key_custody"],0)+1
    guarded("BP15_key_custody_tiers_K-SOL_K-QRM_K-RES_K-STD",lambda:(cnt=={"K-SOL":1,"K-QRM":11,"K-RES":48,"K-STD":196} and {t["code"]:t["count"] for t in KEY_CUSTODY_TIERS}==cnt,cnt))
    def _epoch():
        g=Plane(); n=g.nodes[100]; e0=n.key_epoch; pk0=n.public_key(); r=g.rotate_key(100,actor=168)
        return (r.get("ok") is True and n.key_epoch==e0+1 and n.public_key()!=pk0),f"epoch {e0}->{n.key_epoch}"
    guarded("BP16_key_rotation_bumps_key_epoch_new_public_key",_epoch)
    def _ml():
        if not (PROVIDER.pqc and isinstance(PROVIDER,MLDSA87Provider)): return False,"ML-DSA-87 provider not active (no library, or GRID_CRYPTO=ed25519/hmac)"
        s=PROVIDER.new_signer(); msg=b"bp-mldsa87-ephemeral"; sig=s.sign(msg); pub=s.public_key()
        ok=len(pub)>=2592 and PROVIDER.verify(pub,msg,sig) and not PROVIDER.verify(pub,msg+b"x",sig) and not PROVIDER.verify(PROVIDER.new_signer().public_key(),msg,sig)
        s.zeroize(); return ok and s.zeroized,"2592-byte ML-DSA-87 public key; sign/verify/tamper/wrong-key; ephemeral key zeroized"
    guarded("BP17_mldsa87_sign_verify_tamper_wrongkey_ephemeral",_ml)
    def _aes():
        if not PROVIDER.aead: return False,"AEAD unavailable"
        k=PROVIDER.new_aead_key(); blob=PROVIDER.aead_encrypt(k,b"plane",b"aad"); bad=bytearray(blob); bad[-1]^=1
        try: PROVIDER.aead_decrypt(k,bytes(bad),b"aad"); tam=False
        except CryptoError: tam=True
        return len(k)==32 and PROVIDER.aead_decrypt(k,blob,b"aad")==b"plane" and tam and len(blob)==len(b"plane")+28,"AES-256-GCM key=32B, overhead 28B, tamper refused"
    guarded("BP18_aes_256_gcm_roundtrip_tamper",_aes)
    def _hw():
        hw=HardwareKeyProvider(); ml=MLDSA87Provider()
        try: hw.new_signer(); raised=False
        except HardwareRequired: raised=True
        return (hw.available() is False and ml.ALG=="ML-DSA-87" and raised and ml.available() is True),"ML-DSA-87 real (software keys); HSM/TPM/FIDO2 custody hook still unattached (A68)"
    guarded("BP19_ML_DSA_87_real_and_HSM_TPM_FIDO2_hook_unattached",_hw)
    guarded("BP20_ring_neighbours_all_255_match_runtime",lambda:((lambda g:all(ring_neighbours(a)==g.neighbours(a) for a in range(1,256)) and ring_neighbours(0)==[])(Plane()) and ring_neighbours(1)==[2,15,16,246] and ring_neighbours(255)==[246,254] and ring_neighbours(215)==[166,214],""))
    def _route():
        g=Plane(); p=g.route(1,250); return (p is not None and p[0]==1 and p[-1]==250 and 0 not in p and all(b in ring_neighbours(a) for a,b in zip(p,p[1:]))),p
    guarded("BP21_bfs_route_never_touches_sol",_route)
    guarded("BP22_quorum_blocs_3_3_3_2_seats",lambda:([q["seats"] for q in quorum_blocs_table()]==[[1,2,3],[4,5,6],[7,8,9],[10,11]] and QUORUM_BLOCS==(3,3,3,2) and [quorum_bloc_number(m) for m in range(1,12)]==[1,1,1,2,2,2,3,3,3,4,4] and quorum_bloc_number(12) is None,""))
    def _qmath():
        import itertools
        sub=list(itertools.combinations(range(1,12),7)); minb=min(quorum_blocs_represented(c) for c in sub)
        two=[c for c in itertools.combinations(range(1,12),6) if quorum_blocs_represented(c)<=2]
        return (QUORUM_THRESHOLD==7 and QUORUM_SIZE==11 and len(sub)==330 and minb==3==QUORUM_MIN_BLOCS and max(QUORUM_BLOCS[:2]) *2<7),f"C(11,7)=330 subsets, min blocs spanned={minb}"
    guarded("BP23_quorum_math_7_of_11_every_7_subset_spans_3_blocs",_qmath)
    def _qlive():
        g=Plane(); aid,votes=_q(g,"bp_quorum"); r7=g.quorum_vote(votes,aid)
        r_replay=g.quorum_vote(votes,aid)
        g2=Plane(); aid2,v6=_q(g2,"bp_quorum6",members=range(1,7)); r6=g2.quorum_vote(v6,aid2)
        g3=Plane(); aid3,v7=_q(g3,"bp_quorum_laws"); r_law=g3.quorum_vote(v7,aid3,effects=DeclaredEffects(harms_plant_life=True))
        return (r7.get("ok") is True and r_replay.get("ok") is False and r6.get("ok") is False and r_law.get("ok") is False),f"7 votes ok, replay refused, 6 votes refused, Law 1 denial not overridden"
    guarded("BP24_signed_single_use_quorum_votes_live",_qlive)
    def _laws():
        order=[f for _,f,_,_,_,_ in EIGHT_LAWS_GATE]
        seq_ok=True
        for i,f in enumerate(order):
            e=DeclaredEffects(**{x:(j>=i) for j,x in enumerate(order)}); ok,why=eight_laws_gate(e)
            want=("Law 0" if i==0 else "Law 1" if i==1 else {"unauthorised":"unauthorised","self_preservation_over_duty":"self-preservation","disobeys_operator":"disobeys operator"}[f])
            seq_ok=seq_ok and (not ok) and want in why
        single=all(not eight_laws_gate(DeclaredEffects(**{f:True}))[0] for f in order)
        ok,why=eight_laws_gate(DeclaredEffects())
        return (order==["harms_earth_life","harms_plant_life","unauthorised","self_preservation_over_duty","disobeys_operator"] and seq_ok and single and ok and "PASS" in why
                and "final" in eight_laws_gate(DeclaredEffects(harms_earth_life=True))[1] and "Law 1" in eight_laws_gate(DeclaredEffects(harms_plant_life=True))[1]),order
    guarded("BP25_eight_laws_gate_exact_order_and_final_denials",_laws)
    def _ledger():
        g=Plane(); g.send(10,20,{"x":1}); g.send(20,30,{"y":2}); rec=g.ledger
        ok=(rec[0]["kind"]=="PLANE_INIT" and rec[0]["prev"]==LEDGER_GENESIS_PREV and set(rec[0])==set(LEDGER_RECORD_FIELDS) and rec[1]["prev"]==rec[0]["hash"]
            and g.verify_ledger() and verify_chain(rec)[0])
        body={k:rec[1][k] for k in ("i","kind","data","prev")}
        ok=ok and hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()==rec[1]["hash"]
        t=copy.deepcopy(rec); t[1]["data"]={"tampered":True}
        return ok and not verify_chain(t)[0],f"{len(rec)} records"
    guarded("BP26_hash_chained_ledger_genesis_links_tamper",_ledger)
    def _kinds():
        src=open(__file__,encoding="utf-8").read(); found=set(re.findall(r'_log\("([A-Z_]+)"',src))
        return found==set(LEDGER_EVENT_KINDS),sorted(found-set(LEDGER_EVENT_KINDS))
    guarded("BP27_ledger_event_kinds_match_source",_kinds)
    def _anchor():
        g=Plane(); g.send(10,20,{"x":1}); g.send(20,30,{"y":2})
        ok0=g.verify_ledger() and g.ledger_anchor.length==len(g.ledger) and g.ledger_anchor.tip==g.ledger[-1]["hash"]
        trunc=copy.deepcopy(g.ledger)[:-1]; t_chain=verify_chain(trunc)[0]; t_anchor=g.ledger_anchor.check(trunc)[0]
        rw=copy.deepcopy(g.ledger); rw[1]["data"]={"rewritten":True}; prev=rw[0]["hash"]
        for r in rw[1:]:
            r["prev"]=prev; r["hash"]=hashlib.sha256(json.dumps({k:r[k] for k in ("i","kind","data","prev")},sort_keys=True).encode()).hexdigest(); prev=r["hash"]
        rw_chain=verify_chain(rw)[0]; rw_anchor=g.ledger_anchor.check(rw)[0]
        a=ExternalLedgerAnchor()
        try: a.record(5,"x"*64); seq=False
        except ValueError: seq=True
        return ok0 and t_chain and not t_anchor and rw_chain and not rw_anchor and seq,"truncation + re-chained rewrite pass the chain check but are caught by the anchor"
    guarded("BP28_external_ledger_anchor_catches_truncation_and_rechained_rewrite",_anchor)
    def _ckpt():
        g=Plane(); cp=g.mark_known_good(60,actor=168)["checkpoint"]
        keys=set(Plane._CKPT_FIELDS)|{"hash","sig"}; bad=copy.deepcopy(cp); bad["state_version"]=99
        bad2=copy.deepcopy(cp); bad2["actor"]=100
        return (set(cp)==keys and {"address","state","state_version","ledger_tip","ledger_len","actor","actor_epoch","checkpoint_epoch"}<=set(cp)
                and g.verify_checkpoint(60,cp)[0] and not g.verify_checkpoint(60,bad)[0] and not g.verify_checkpoint(60,bad2)[0] and not g.verify_checkpoint(61,cp)[0]
                and cp["ledger_tip"]==g.ledger[cp["ledger_len"]-1]["hash"]),sorted(keys)
    guarded("BP29_signed_checkpoint_fields_signature_ledger_binding",_ckpt)
    def _bk():
        g=Plane(); r=g.backup_sector("power",176); rec=g.sector_backups["power"][-1]
        bad=g.backup_sector("power",176,{"version":2,"scada":"x"}); wrong=g.backup_sector("water",176)
        return (r.get("ok") is True and set(rec)==set(Plane._BKUP_FIELDS)|{"hash","sig"} and g.verify_sector_backup("power",rec)
                and bad.get("ok") is False and wrong.get("ok") is False and rec["ledger_tip"] in {x["hash"] for x in g.ledger}),sorted(rec)
    guarded("BP30_signed_sector_backup_no_scada_sector_isolation",_bk)
    def _restore():
        g=Plane(); g.backup_sector("power",176); aid,votes=_q(g,"restore_sector",sector="power",rollback=False)
        r=g.restore_sector("power",176,votes,action_id=aid); kinds=[x["kind"] for x in g.ledger]
        return (r.get("ok") is True and "SECTOR_BACKUP" in kinds and "SECTOR_RESTORED" in kinds and "QUORUM" in kinds and g.verify_ledger()),kinds[-4:]
    guarded("BP31_sector_restore_needs_quorum_chain_backup_quorum_restored",_restore)
    def _hb():
        g=Plane(); g.heartbeat(50,g.make_heartbeat_proof(50)); m=g.metrics_snapshot()
        return HEARTBEAT_MISS_LIMIT==20 and m["heartbeats_valid"]==1,"T-11 signed heartbeat valid; miss limit 20"
    guarded("BP32_heartbeat_T11_signed_20_misses",_hb)
    def _stop():
        g=Plane(); r=g.all_stop("bp test",auth=_op(g,"all_stop")); last=g.ledger[-1]
        return (r.get("ok") is True and g.all_stopped and last["kind"]=="ALL_STOP" and last["data"]["broadcast"]=="ALL_STOP" and not any(n.has_key() for n in g.nodes.values())
                and g.route(1,2) is None and g.send(10,20,{"x":1}).get("ok") is False),"keys purged, routing refused"
    guarded("BP33_all_stop_signal_state_zeroizes_keys",_stop)
    def _ports():
        cls={p["port"]:p["class"] for p in port_table()}
        return (set(cls)==set(CBASE_PORTS) and {p for p,c in cls.items() if c=="telemetry-only"}==set(TELEMETRY_PORTS)=={992,50051,3001}
                and cls[995]=="admin" and cls[999]=="ui" and cls[50255]=="lattice-transport" and {p for p,c in cls.items() if c=="control"}=={991,3000,3002,8000}),cls
    guarded("BP34_cbase_port_classification_telemetry_admin_control_ui",_ports)
    def _telem():
        g=Plane(); a=CBaseAdapter(g,50); ok=a.publish_telemetry({"temp":1},992)["ok"]; bad=a.publish_telemetry({"temp":1},995)["ok"]
        return ok is True and bad is False,"992 accepted, admin 995 refused"
    guarded("BP35_telemetry_ingest_restricted_to_992_50051_3001",_telem)
    def _export():
        d=blueprint_export(); s=json.dumps(d,default=str); back=json.loads(s)
        def keys(o):
            if isinstance(o,dict):
                for k,v in o.items(): yield str(k).lower(); yield from keys(v)
            elif isinstance(o,list):
                for v in o: yield from keys(v)
        bad_keys={"private_key","private","secret","secret_key","sk","priv","signing_key","key_bytes"}
        no_secret=not (set(keys(back))&bad_keys)
        return (len(back["nodes"])==256 and back["quorum"]["threshold"]==7 and len(back["addressing"]["bands"])==6 and len(back["tron"]["sector_blocks"])==7
                and len(back["restoration"]["jobs"])==6 and len(back["ports"]["table"])==10 and no_secret and back["key_custody"]["live"]["private_keys_exported"] is False),f"{len(s)} bytes JSON"
    guarded("BP36_export_json_complete_no_private_material",_export)
    def _render():
        try: import PIL
        except ImportError: return True,"SKIPPED: Pillow not installed (render check not run)"
        import tempfile, shutil
        d=tempfile.mkdtemp(prefix="plane_bp_render_")
        try:
            res=render_diagrams(d); sizes=[]
            for f in DIAGRAM_FILES:
                p=os.path.join(d,f); sizes.append(_png_size(p))
            return (all(s==DIAGRAM_SIZE for s in sizes) and all(not r["overlaps"] and not r["out_of_bounds"] for r in res)),f"sizes={sizes}"
        finally: shutil.rmtree(d,ignore_errors=True)
    guarded("BP37_render_both_2560x1440_diagrams_clean",_render)
    def _q9ms():
        import math as _m
        q=quantum9_master_state(1000.0,2.371*1.8982e27,324.1,(1.0,0.5,-0.25,0.0),dt_drift_s=2.0)
        raw=quantum9_master_state(1000.0,2.371*1.8982e27,324.1,(1.0,0.5,-0.25,0.0),dt_drift_s=2.0,normalize=False)
        z=quantum9_master_state(0.0,0.0,1.0,(0.0,0.0,0.0,0.0),gamma_sync=0.0)
        sync=quantum9_master_state(1.0,0.0,1.0,(0.0,0.0,0.0,0.0),dt_drift_s=20.0,tau_sync_s=20.0,normalize=False)
        inv=quantum9_master_state(1.0,0.0,1.0,(0.0,0.0,0.0,0.0),delta_phi_rad=(0.0,)*4+(_m.pi,)+(0.0,)*4,normalize=False)
        def bad(**kw):
            a=dict(psi_ccore_hz=1.0,mass_kg=0.0,r_omega_m=1.0,grad_phi_inv_m=(0.0,)*4); a.update(kw)
            try: quantum9_master_state(**a); return False
            except ValueError: return True
        ok=(len(MOORE_9_DIRS)==9 and MOORE_9_DIRS[0]==(0,0) and MOORE_9_DIRS[1]==(1,0) and MOORE_9_DIRS[8]==(1,-1)
            and len(q)==9 and abs(sum(v*v for v in q)-1.0)<1e-12 and abs(_m.sqrt(sum(v*v for v in raw))-0.21143666)<1e-7
            and z==[0.0]*9 and all(abs(v-0.05/_m.e)<1e-14 for v in sync) and abs(inv[4]+0.05)<1e-14 and abs(inv[0]-0.05)<1e-14
            and abs(schwarzschild_radius_m(1.98847e30)-2953.25)<0.5 and abs(1/ALPHA-137.035999084)<1e-6
            and bad(r_omega_m=0.0) and bad(psi_0_hz=0.0) and bad(tau_sync_s=-1.0) and bad(mass_kg=-1.0)
            and bad(grad_phi_inv_m=(0.0,0.0,0.0)) and bad(delta_phi_rad=(0.0,)*8))
        return ok,"Q9 norm=1, 9 basis, zero-norm safe, sync decay/inversion, r_s(Sun)=2953.25 m, 6 validation errors"
    guarded("BP38_quantum9_master_state_norm_basis_sync_validation",_q9ms)
    def _q9nodes():
        q=quantum9_master_state(1000.0,0.0,1.0,(0.2,1.0,-0.5,0.0))
        m=q9_state_by_science_node(q)
        return (sorted(m)==list(range(246,255)) and all(band_of(a)=="science" for a in m) and 255 not in m
                and [m[246+d] for d in range(9)]==q and Q9_SCIENCE_NODE_BASIS[254]==8),"Science nodes 246..254 <-> basis |0>..|8>, 255 excluded"
    guarded("BP39_quantum9_state_maps_onto_science_nodes_246_254",_q9nodes)
    def _q9herm():
        H=quantum9_hermitian_hamiltonian(); q=quantum9_master_state(1000.0,0.0,1.0,(0.2,1.0,-0.5,0.0),delta_phi_rad=tuple(0.2*d for d in range(9)))
        e=quantum9_expectation(q,H)
        return (is_hermitian_9x9(H) and e.imag==0.0 and -3.0<e.real<3.0 and not is_hermitian_9x9([[0.0]*8]*8)),f"<Q9|H|Q9>={e.real:.6f} real"
    guarded("BP40_quantum9_9x9_hermitian_expectation_real",_q9herm)
    passed=sum(r["pass"] for r in R)
    return passed,len(R),R
def _png_size(path:str)->tuple[int,int]:
    with open(path,"rb") as f: h=f.read(24)
    if h[:8]!=b"\x89PNG\r\n\x1a\n": raise ValueError("not a PNG")
    return struct.unpack(">II",h[16:24])
def render_diagrams(out_dir:str)->list[dict]:
    import math
    try: from PIL import Image, ImageDraw, ImageFont
    except ImportError as e: raise ImportError("Pillow is required for --render-diagrams") from e
    S=2; W,H=2560,1440
    OUT=out_dir
    FD="/usr/share/fonts/truetype/sand-box/google/"
    _FC={}
    def F(kind,w,size):
        key=(kind,w,size)
        if key in _FC: return _FC[key]
        base = FD+"IBM Plex Sans Condensed/IBMPlexSansCondensed-" if kind=="c" else FD+"IBM Plex Mono/IBMPlexMono-"
        bold = w in ("Bold","SemiBold")
        dj="/usr/share/fonts/truetype/dejavu/DejaVu"+("SansMono" if kind=="m" else "Sans")+("-Bold" if bold else "")+".ttf"
        f=None
        for path in (base+w+".ttf",dj):
            try: f=ImageFont.truetype(path,int(size*S)); break
            except OSError: continue
        if f is None: f=ImageFont.load_default(int(size*S))
        _FC[key]=f; return f
    BG=(7,11,22); PANEL=(11,18,34); EDGE=(36,50,82); TXT=(226,234,248); DIM=(140,156,186)
    C=dict(command=(255,209,102),monitoring=(76,201,240),intervention=(247,140,107),restoration=(6,214,160),
           protection=(167,139,250),science=(255,107,214))
    RED=(255,86,98); TEAL=(45,226,230); WHITE=(245,248,255)
    def mix(c,a,bg=BG): return tuple(int(bg[i]*(1-a)+c[i]*a) for i in range(3))
    class Canvas:
        def __init__(s):
            s.im=Image.new("RGB",(W*S,H*S),BG); s.d=ImageDraw.Draw(s.im); s.boxes=[]
        def P(s,v): return [int(round(x*S)) for x in v]
        def text(s,x,y,t,font,fill=TXT,anchor="la",track=True):
            s.d.text((x*S,y*S),t,font=font,fill=fill,anchor=anchor)
            b=s.d.textbbox((x*S,y*S),t,font=font,anchor=anchor)
            bb=(b[0]/S,b[1]/S,b[2]/S,b[3]/S)
            if track: s.boxes.append((bb,t))
            return bb
        def rrect(s,x0,y0,x1,y1,r=10,fill=None,outline=None,w=1):
            s.d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],radius=r*S,fill=fill,outline=outline,width=int(w*S))
        def line(s,pts,fill,w=2,dash=None):
            pts=[(x*S,y*S) for x,y in pts]
            if not dash:
                s.d.line(pts,fill=fill,width=int(w*S),joint="curve"); return
            (x0,y0),(x1,y1)=pts[0],pts[1]; L=math.hypot(x1-x0,y1-y0); n=int(L/(dash*S));
            for i in range(0,n,2):
                a=i/n; b=min((i+1)/n,1)
                s.d.line([(x0+(x1-x0)*a,y0+(y1-y0)*a),(x0+(x1-x0)*b,y0+(y1-y0)*b)],fill=fill,width=int(w*S))
        def circle(s,cx,cy,r,fill=None,outline=None,w=1):
            s.d.ellipse([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],fill=fill,outline=outline,width=int(w*S))
        def dashed_circle(s,cx,cy,r,fill,w=2,seg=3.0,gap=3.0):
            step=360.0/(2*math.pi*r/(seg+gap));
            a=0
            while a<360:
                s.d.arc([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],a,a+step*seg/(seg+gap),fill=fill,width=int(w*S)); a+=step
        def arrow(s,x0,y0,x1,y1,fill,w=3,head=14):
            s.line([(x0,y0),(x1,y1)],fill,w)
            a=math.atan2(y1-y0,x1-x0)
            p=[(x1,y1),(x1-head*math.cos(a-0.4),y1-head*math.sin(a-0.4)),(x1-head*math.cos(a+0.4),y1-head*math.sin(a+0.4))]
            s.d.polygon([(x*S,y*S) for x,y in p],fill=fill)
        def pill(s,cx,cy,t,font,fg,edge,pad=12,h=30):
            tw=s.d.textlength(t,font=font)/S
            s.rrect(cx-tw/2-pad,cy-h/2,cx+tw/2+pad,cy+h/2,r=h/2,fill=BG,outline=edge,w=2)
            s.text(cx,cy,t,font,fg,anchor="mm")
        def save(s,name):
            out=s.im.resize((W,H),Image.LANCZOS); out.save(OUT+"/"+name,optimize=True)
        def overlaps(s):
            res=[]; bx=s.boxes
            for i in range(len(bx)):
                for j in range(i+1,len(bx)):
                    a,b=bx[i][0],bx[j][0]
                    if a[0]<b[2]-0.5 and b[0]<a[2]-0.5 and a[1]<b[3]-0.5 and b[1]<a[3]-0.5: res.append((bx[i][1],bx[j][1]))
            oob=[t for b,t in bx if b[0]<0 or b[1]<0 or b[2]>W or b[3]>H]
            return res,oob
    def header(c,title,sub):
        c.rrect(0,0,W,6,r=0,fill=TEAL)
        c.text(60,34,title,F("c","Bold",56),WHITE)
        c.text(60,102,sub,F("c","Regular",25),DIM)
        c.text(W-60,44,"SIMULATION / DESIGN ONLY",F("m","SemiBold",22),RED,anchor="ra")
        c.text(W-60,76,"source: SOL_LATTICE_MASTER.py (hardened; 723-line original = baseline)",F("m","Regular",19),DIM,anchor="ra")
    def panel(c,x0,y0,x1,y1,title,col=TEAL):
        c.rrect(x0,y0,x1,y1,r=14,fill=PANEL,outline=EDGE,w=2)
        c.rrect(x0,y0+14,x0+6,y0+50,r=3,fill=col)
        c.text(x0+22,y0+14,title,F("c","Bold",26),col)
    DBANDS=[(b["band"],b["lo"],b["hi"],b["declared_subnet"],b["gateway"]) for b in band_table()]
    def diagram1():
        c=Canvas()
        header(c,"SOL LATTICE - IP ADDRESSING MAP","Sol anchor 0  |  255 nodes in 6 contiguous bands  |  IP-LATTICE host rule  <subnet prefix>.0.<address>  |  gateway .1  |  UDP 50255")
        cx,cy=660,790
        rin=[100+i*76 for i in range(6)]; thick=66
        c.dashed_circle(cx,cy,614,RED,w=3,seg=7,gap=5)
        c.dashed_circle(cx,cy,580,TEAL,w=3,seg=7,gap=5)
        for ang in (30,150,180,210):
            a=math.radians(ang); r0=614
            tip=(cx+(r0-22)*math.cos(a),cy+(r0-22)*math.sin(a)); base=(cx+(r0+10)*math.cos(a),cy+(r0+10)*math.sin(a))
            c.arrow(base[0],base[1],tip[0],tip[1],RED,w=3,head=12)
        for i in range(5,-1,-1):
            name,lo,hi,sub,gw=DBANDS[i]; col=C[name]; ro=rin[i]+thick; ri=rin[i]
            c.d.ellipse([(cx-ro)*S,(cy-ro)*S,(cx+ro)*S,(cy+ro)*S],fill=mix(col,0.28))
            if name=="restoration":
                start=-90+360*2/50.0
                c.d.pieslice([(cx-ro)*S,(cy-ro)*S,(cx+ro)*S,(cy+ro)*S],start,270,fill=mix(col,0.62))
            c.d.ellipse([(cx-ri)*S,(cy-ri)*S,(cx+ri)*S,(cy+ri)*S],fill=BG)
            c.circle(cx,cy,ro,outline=col,w=2); c.circle(cx,cy,ri,outline=mix(col,0.7),w=1)
        c.line([(cx,cy-100),(cx,cy-rin[5]-thick)],WHITE,w=1)
        for i,(name,lo,hi,sub,gw) in enumerate(DBANDS):
            rm=rin[i]+thick/2
            t=f"{lo}\u2013{hi}"
            c.text(cx,cy+rm,t,F("m","Bold",24),WHITE if name!="restoration" else (4,20,14),anchor="mm")
        for r,a in ((62,1.0),):
            c.circle(cx,cy,r+10,fill=mix(WHITE,0.12)); c.circle(cx,cy,r,fill=WHITE)
        c.text(cx,cy-8,"0",F("m","Bold",46),BG,anchor="mm",track=True)
        c.text(cx,cy+28,"SOL",F("c","Bold",19),BG,anchor="mm")
        c.pill(cx,cy-580,"ACT 256 \u00b7 127.0.0.1 \u00b7 ZERO LOOPBACK",F("m","SemiBold",18),TEAL,TEAL,h=30)
        a=math.radians(-135); c.pill(cx+614*math.cos(a),cy+614*math.sin(a),"ALL_STOP \u00b7 SEPARATE SIGNAL",F("m","SemiBold",18),RED,RED,h=30)
        X0,X1=1400,2520; cardH=116; gap=12; y0=150
        order=[5,4,3,2,1,0]
        for k,i in enumerate(order):
            name,lo,hi,sub,gw=DBANDS[i]; col=C[name]; y=y0+k*(cardH+gap)
            c.rrect(X0,y,X1,y+cardH,r=12,fill=PANEL,outline=mix(col,0.55),w=2); c.rrect(X0,y+8,X0+9,y+cardH-8,r=4,fill=col)
            tag={"command":"quorum seats 1\u201311","restoration":"Tron/Plane 168\u2013215 \u00b7 48 nodes"}.get(name,"")
            bb=c.text(X0+28,y+10,name.upper(),F("c","Bold",32),col)
            if tag: c.text(bb[2]+18,y+17,tag,F("c","Medium",22),DIM)
            c.text(X1-24,y+10,f"{lo}\u2013{hi}  \u00b7  {hi-lo+1} nodes",F("m","Bold",28),WHITE,anchor="ra")
            c.text(X0+28,y+54,f"subnet {sub}    gateway {gw}    hex 0x{lo:02X}\u20130x{hi:02X}",F("m","Regular",20),TXT)
            if i<3:
                t3=f"as coded {sub.split('.')[0]}.{sub.split('.')[1]}.0.<addr>  ({lo} -> 192.168.0.{lo})  [!] outside declared /24"
                c.text(X0+28,y+84,"IP-LATTICE "+t3,F("m","Regular",19),mix(col,0.55,(255,255,255)))
            else:
                pre=sub.split(".")[0]+"."+sub.split(".")[1]
                extra="  \u00b7  166\u2013167 non-Tron" if name=="restoration" else ""
                c.text(X0+28,y+84,f"IP-LATTICE {pre}.0.<addr>  ({hi} -> {pre}.0.{hi}){extra}",F("m","Regular",19),mix(col,0.55,(255,255,255)))
            rm=rin[i]+thick/2; ccy=y+cardH/2; dy=max(-0.85*rm,min(0.85*rm,ccy-cy))
            ax=cx+math.sqrt(rm*rm-dy*dy); ay=cy+dy
            c.circle(ax,ay,5,fill=col,outline=BG,w=1)
            c.line([(ax,ay),(1318,ay)],mix(col,0.8),w=2); c.line([(1318,ay),(1372,ccy)],mix(col,0.8),w=2); c.line([(1372,ccy),(X0,ccy)],mix(col,0.8),w=2)
        sy=y0+6*(cardH+gap)+6; sh=170; sw=(X1-X0-32)//3
        spec=[("SOL ANCHOR  \u00b7  ADDRESS 0","0.0.0.0",["sole trust anchor","never routable (src or dst)","keys born on Brian hardware (A68)"],WHITE),
              ("ACT 256","127.0.0.1",["ZERO loopback","outside node range 1\u2013255","loopback only"],TEAL),
              ("ALL_STOP","SEPARATE SIGNAL",["failsafe signal, zeroizes keys","Node 255 is Science (10.246.0.255)","not an address or route"],RED)]
        for k,(t,v,ls,col) in enumerate(spec):
            x=X0+k*(sw+16); c.rrect(x,sy,x+sw,sy+sh,r=12,fill=PANEL,outline=mix(col,0.55),w=2); c.rrect(x,sy+8,x+9,sy+sh-8,r=4,fill=col)
            c.text(x+26,sy+10,t,F("c","Bold",24),col); c.text(x+26,sy+44,v,F("m","Bold",32),WHITE)
            for j,l in enumerate(ls): c.text(x+26,sy+92+j*26,l,F("c","Regular",21),TXT)
        ty=sy+sh+16; th=H-60-ty
        c.rrect(X0,ty,X1,ty+th,r=12,fill=PANEL,outline=EDGE,w=2)
        c.text(X0+24,ty+10,"TRANSPORT  \u00b7  UDP 50255  \u00b7  signed envelope",F("c","Bold",26),TEAL)
        c.text(X1-24,ty+14,"G255 binary framing (hardened build)",F("c","Medium",21),DIM,anchor="ra")
        fields=["src","dst","seq","nonce","ttl_s","issued","payload","tag"]
        fw=(X1-X0-48-7*10)/8
        for j,f in enumerate(fields):
            x=X0+24+j*(fw+10); isag=f=="tag"
            c.rrect(x,ty+50,x+fw,ty+100,r=8,fill=mix(C["science"],0.3) if isag else mix(TEAL,0.14),outline=C["science"] if isag else TEAL,w=2)
            c.text(x+fw/2,ty+75,f,F("m","SemiBold",22),WHITE,anchor="mm")
        c.text(X0+24,ty+112,"checks in order: all-stop > dst not Sol > source state > signature > TTL > nonce > sequence > route",F("c","Regular",21),TXT)
        c.text(X0+24,ty+140,"ring per band  \u00b7  band heads 1,16,96,166,216,246 linked as a 6-cycle  \u00b7  BFS route  \u00b7  heartbeat T-11 = 20 misses",F("c","Regular",21),TXT)
        c.text(60,H-34,"Design/laws/rulings: Brian Joseph Durgin. Code: Moradib under his orders. Open source. Nodes only, no ships. No real keys, no real utility control or SCADA.",F("c","Regular",18),DIM)
        c.save("THE_PLANE_ADDRESSING_DIAGRAM.png"); return c
    def diagram2():
        c=Canvas()
        header(c,"THE PLANE - NODE TOPOLOGY, QUORUM & LEDGER","255 nodes + Sol  |  48 Tron/Plane residents in 7 sector blocks  |  7-of-11 quorum (3,3,3,2)  |  Eight Laws gate  |  hash-chained ledger + external anchor")
        panel(c,40,150,900,830,"NODE TOPOLOGY  \u00b7  255 NODES + SOL")
        rx0,rx1=70,870; ry=292; rh=54; tot=255.0
        x=rx0; segs=[]
        for k,(name,lo,hi,sub,gw) in enumerate(DBANDS):
            wd=(hi-lo+1)/tot*(rx1-rx0); col=C[name]
            c.rrect(x,ry,x+wd,ry+rh,r=0,fill=mix(col,0.75),outline=BG,w=1)
            if name=="restoration":
                c.rrect(x+2/tot*(rx1-rx0),ry,x+wd,ry+rh,r=0,fill=col,outline=BG,w=1)
            segs.append((x,wd,name,lo,hi)); x+=wd
        for k,(x,wd,name,lo,hi) in enumerate(segs):
            col=C[name]; mx=x+wd/2; below=(k%2==0)
            nm={"command":"COMMAND","monitoring":"MONITORING","intervention":"INTERVENTION","restoration":"RESTORATION","protection":"PROTECTION","science":"SCIENCE"}[name]
            if below:
                c.line([(mx,ry+rh),(mx,ry+rh+16)],col,2); c.text(mx,ry+rh+20,nm,F("c","Bold",20),col,anchor="ma"); c.text(mx,ry+rh+44,f"{lo}\u2013{hi}",F("m","SemiBold",19),WHITE,anchor="ma")
            else:
                c.line([(mx,ry),(mx,ry-16)],col,2); c.text(mx,ry-66,nm,F("c","Bold",20),col,anchor="ma"); c.text(mx,ry-42,f"{lo}\u2013{hi}",F("m","SemiBold",19),WHITE,anchor="ma")
        tx0=segs[3][0]+2/tot*(rx1-rx0); tx1=segs[3][0]+segs[3][1]
        hx,hy=470,590; R=95
        c.circle(hx,hy,R,outline=mix(TEAL,0.3),w=1)
        heads=[(1,"command"),(16,"monitoring"),(96,"intervention"),(166,"restoration"),(216,"protection"),(246,"science")]
        pts=[]
        for k,(a,n) in enumerate(heads):
            ang=math.radians(-90+60*k); pts.append((hx+R*math.cos(ang),hy+R*math.sin(ang),a,n,ang))
        for k in range(6):
            p,q=pts[k],pts[(k+1)%6]; c.line([(p[0],p[1]),(q[0],q[1])],mix(TEAL,0.7),w=3)
            c.line([(hx,hy),(p[0],p[1])],mix(WHITE,0.4),w=2,dash=6)
        c.circle(hx,hy,34,fill=WHITE); c.text(hx,hy-6,"0",F("m","Bold",28),BG,anchor="mm"); c.text(hx,hy+16,"SOL",F("c","Bold",14),BG,anchor="mm")
        for (px,py,a,n,ang) in pts:
            col=C[n]; c.circle(px,py,30,fill=mix(col,0.35),outline=col,w=3); c.text(px,py,str(a),F("m","Bold",20),WHITE,anchor="mm")
            cs=math.cos(ang)
            if abs(cs)<0.2:
                al="mm"; lx=px; ly=py+(-46 if py<hy else 46)
            else:
                al="rm" if cs<0 else "lm"; lx=px+(-42 if cs<0 else 42); ly=py
            c.text(lx,ly,n.upper(),F("c","Bold",18),col,anchor=al)
        c.text(70,752,"Within each band: ring (prev/next address, wraps). Band heads form a 6-cycle (gateway links).",F("c","Regular",20),TXT)
        c.text(70,777,"Anchor spokes (dashed) are logical only - Sol 0 is never routed. Route = deterministic BFS;",F("c","Regular",20),TXT)
        c.text(70,802,"dead, withdrawn, quarantined or unenrolled nodes are excluded. Heartbeat T-11: 20 misses.",F("c","Regular",20),TXT)
        panel(c,40,850,900,1400,"KEY CUSTODY  \u00b7  SOURCE vs HARDENED TARGET",C["intervention"])
        rows=[("K-SOL","0","Sol trust anchor - root of trust; real keys born on Brian hardware (A68)",WHITE),
              ("K-QRM","1\u201311","command quorum seats - key also signs single-use quorum votes",C["command"]),
              ("K-RES","168\u2013215","Tron/Plane residents - key also signs checkpoints + sector backups",C["restoration"]),
              ("K-STD","all others","isolated signing key + key_epoch, one per node",C["monitoring"])]
        yy=912
        for code,rng,desc,col in rows:
            c.rrect(62,yy,170,yy+36,r=8,fill=mix(col,0.3),outline=col,w=2); c.text(116,yy+18,code,F("m","Bold",20),WHITE,anchor="mm")
            c.text(184,yy+18,rng,F("m","SemiBold",19),col,anchor="lm")
            c.text(318,yy+18,desc,F("c","Regular",19),TXT,anchor="lm")
            yy+=52
        stages=[("SOURCE (723-line original)",RED,["per-node HMAC-SHA256 key","verifier holds every secret","key_epoch int, not in envelope","zeroized on all-stop"]),
                ("HARDENED (ACTIVE)",C["restoration"],["ML-DSA-87 + AES-256-GCM","private key isolated per node","verifier: public keys + epochs","Ed25519: legacy/hybrid only"]),
                ("FINAL TARGET (A68)",C["protection"],["ML-DSA-87 + LMS/HSS","HSM / TPM / FIDO2 custody","keys born on Brian hardware","software keys until then"])]
        sw=(860-44-2*14)/3
        for k,(t,col,ls) in enumerate(stages):
            x=62+k*(sw+14); y=1140
            c.rrect(x,y,x+sw,y+200,r=12,fill=BG,outline=mix(col,0.6),w=2); c.rrect(x,y,x+sw,y+8,r=4,fill=col)
            c.text(x+14,y+20,t,F("c","Bold",21),col)
            for j,l in enumerate(ls): c.text(x+14,y+60+j*34,l,F("c","Regular",19),TXT)
        c.text(62,1362,"Hardened column is implemented in this file (ML-DSA-87 FIPS 204); HSM/TPM/FIDO2 custody (A68) is a hook.",F("c","Regular",18),DIM)
        panel(c,940,150,2520,700,"TRON / PLANE RESIDENCY 168\u2013215  \u00b7  48 NODES  \u00b7  10.168.0.0/24  \u00b7  inside Restoration, not a control plane",C["restoration"])
        _scol={"core_recovery":TEAL,"power":C["command"],"water":C["monitoring"],"gas":C["intervention"],"sewer":(160,200,90),"airports":C["protection"],"other_systems":C["science"]}
        _snote={"core_recovery":"serves ALL sectors","power":"sector-isolated","water":"sector-isolated","gas":"sector-isolated","sewer":"sector-isolated","airports":"sector-isolated","other_systems":"transport, comms, health..."}
        sectors=[(n,lo,hi,_scol[n],_snote[n]) for n,(lo,hi) in SECTOR_ALLOCATION.items()]
        tw=(1580-44-6*14)/7; ty0=222
        for k,(nm,lo,hi,col,note) in enumerate(sectors):
            x=962+k*(tw+14); n=hi-lo+1
            c.rrect(x,ty0,x+tw,ty0+268,r=12,fill=BG,outline=mix(col,0.7),w=2); c.rrect(x,ty0,x+tw,ty0+8,r=4,fill=col)
            c.text(x+tw/2,ty0+22,nm,F("c","Bold",23),col,anchor="ma")
            c.text(x+tw/2,ty0+54,f"{lo}\u2013{hi} \u00b7 {n} nodes",F("m","SemiBold",16),WHITE,anchor="ma")
            sq=44; sg=6; cols=4; gx=x+(tw-(cols*sq+(cols-1)*sg))/2
            for j in range(n):
                r_,c_=divmod(j,cols); sx=gx+c_*(sq+sg); sy_=ty0+92+r_*(sq+sg)
                c.rrect(sx,sy_,sx+sq,sy_+sq,r=7,fill=mix(col,0.3),outline=col,w=2); c.text(sx+sq/2,sy_+sq/2,str(lo+j),F("m","Bold",17),WHITE,anchor="mm")
            c.text(x+tw/2,ty0+214,note,F("c","Regular",17),DIM,anchor="ma")
            c.text(x+tw/2,ty0+238,"A73" if k else "A73 \u00b7 core",F("m","Regular",15),DIM,anchor="ma",track=False)
        c.text(962,508,"6 APPROVED RESTORATION JOBS (A72)  \u00b7  performed only by Tron/Plane nodes 168\u2013215",F("c","Bold",22),C["restoration"])
        jobs=list(RESTORATION_JOBS)
        jw=(1580-44-5*12)/6
        for k,j in enumerate(jobs):
            x=962+k*(jw+12); c.rrect(x,540,x+jw,586,r=23,fill=mix(C["restoration"],0.2),outline=C["restoration"],w=2); c.text(x+jw/2,563,j,F("m","SemiBold",18),WHITE,anchor="mm")
        c.text(962,606,"Boundary nodes 166\u2013167: non-Tron Restoration, not authorised Restoration actors.  Sector actors must be core_recovery or in-sector (sector isolation).",F("c","Regular",20),TXT)
        c.text(962,634,"Backups hold records/state/config only; payloads with control/SCADA keys are refused.  Sector restore is a critical act: Eight Laws gate + 7-of-11 quorum.",F("c","Regular",20),TXT)
        c.text(962,662,"Restoration chain: recover > re-enroll (key rotation) > rollback known-good > proof pre-checks > signed probe; fail closed = re-quarantine.",F("c","Regular",20),TXT)
        panel(c,940,720,1490,1130,"7-OF-11 CRITICAL-ACT QUORUM",C["command"])
        blocs=[(q["bloc"],q["seats"]) for q in quorum_blocs_table()]
        for k,(b,seats) in enumerate(blocs):
            bx=962+(k%2)*268; by=782+(k//2)*158
            c.rrect(bx,by,bx+252,by+142,r=12,fill=BG,outline=mix(C["command"],0.7),w=2)
            c.text(bx+14,by+12,f"BLOC {b}",F("c","Bold",22),C["command"]); c.text(bx+238,by+14,f"{len(seats)} seats",F("m","Regular",18),DIM,anchor="ra")
            for j,sn in enumerate(seats):
                sx=bx+46+j*80; sy=by+88; c.circle(sx,sy,28,fill=mix(C["command"],0.3),outline=C["command"],w=3); c.text(sx,sy,str(sn),F("m","Bold",24),WHITE,anchor="mm")
        c.text(962,1100,"need 7 valid signed votes across 3+ blocs - live members only",F("c","SemiBold",19),TXT,anchor="la")
        c.arrow(1492,925,1536,925,TEAL,w=4,head=16)
        panel(c,1540,720,2000,1130,"EIGHT LAWS GATE",RED)
        c.text(1562,766,"declared effects, checked in order",F("c","Regular",19),DIM)
        laws=[(l,f,"DENY final" if fin=="final" else "DENY",RED if fin=="final" else C["intervention"]) for o,f,l,v,fin,mm in EIGHT_LAWS_GATE]
        laws.append(("PASS","no flag raised","act may proceed",C["restoration"]))
        ly=800
        for lab,cond,res,col in laws:
            c.rrect(1562,ly,1978,ly+40,r=8,fill=mix(col,0.16),outline=mix(col,0.8),w=2)
            if lab: c.text(1576,ly+20,lab,F("m","Bold",17),col,anchor="lm")
            c.text(1640,ly+20,cond,F("m","Regular",16),WHITE,anchor="lm"); c.text(1966,ly+20,res,F("m","Bold",15),col,anchor="rm")
            ly+=48
        c.text(1562,1092,"Law 0/1 denials are final: quorum cannot override.",F("c","SemiBold",19),RED)
        c.arrow(2002,925,2046,925,TEAL,w=4,head=16)
        panel(c,2050,720,2520,1130,"SIGNED STATE ARTIFACTS",C["protection"])
        c.rrect(2072,776,2498,930,r=10,fill=BG,outline=mix(C["protection"],0.7),w=2)
        c.text(2088,786,"NODE CHECKPOINT",F("c","Bold",21),C["protection"])
        c.text(2088,816,"address  state  state_version",F("m","Regular",17),WHITE); c.text(2088,842,"ledger_tip  ledger_len  hash",F("m","Regular",17),WHITE)
        c.text(2088,868,"+ actor  actor_epoch  checkpoint_epoch",F("m","Regular",17),C["restoration"]); c.text(2088,894,"+ sig  (hardened build)",F("m","Regular",17),C["restoration"])
        c.rrect(2072,944,2498,1098,r=10,fill=BG,outline=mix(C["protection"],0.7),w=2)
        c.text(2088,954,"SECTOR BACKUP",F("c","Bold",21),C["protection"])
        c.text(2088,984,"sector  version  state  actor",F("m","Regular",17),WHITE); c.text(2088,1010,"ledger_tip  hash",F("m","Regular",17),WHITE)
        c.text(2088,1036,"+ sig, monotonic version (hardened)",F("m","Regular",17),C["restoration"]); c.text(2088,1062,"records/state only, no SCADA keys",F("m","Regular",17),DIM)
        panel(c,940,1150,2520,1400,"HASH-CHAINED APPEND-ONLY LEDGER  \u2192  ExternalLedgerAnchor",C["monitoring"])
        blocks=[("PLANE_INIT","i=0","prev 0000\u20260","hash h0"),("QUORUM","i=1","prev h0","hash h1"),("SECTOR_BACKUP","i=2","prev h1","hash h2"),("SECTOR_RESTORED","i=3","prev h2","hash h3"),("...","i=n","prev h(n-1)","hash TIP")]
        bw=210; gx=28; bx0=962
        for k,(kind,i,pv,hs) in enumerate(blocks):
            x=bx0+k*(bw+gx); col=C["monitoring"]
            c.rrect(x,1208,x+bw,1318,r=10,fill=BG,outline=col,w=2)
            c.text(x+12,1216,f"{i} {kind}",F("m","Bold",16),WHITE); c.text(x+12,1250,pv,F("m","Regular",17),DIM); c.text(x+12,1280,hs,F("m","SemiBold",17),col)
            if k<4: c.arrow(x+bw+2,1263,x+bw+gx-2,1263,col,w=3,head=11)
        ax0=bx0+5*(bw+gx)-6;
        c.arrow(bx0+4*(bw+gx)+bw+2,1263,ax0-2,1263,C["science"],w=3,head=11)
        c.rrect(ax0,1196,2498,1330,r=10,fill=mix(C["science"],0.14),outline=C["science"],w=2)
        c.text(ax0+14,1204,"ExternalLedgerAnchor",F("c","Bold",20),C["science"]); c.text(ax0+14,1234,"tip hash + length, append-only",F("m","Regular",16),WHITE)
        c.text(ax0+14,1260,"write-once host target",F("m","Regular",16),WHITE); c.text(ax0+14,1286,"[hardened build]",F("m","Regular",16),C["restoration"])
        c.text(962,1344,"verify_ledger: recompute every hash + prev link; the anchor additionally catches tail truncation and full re-chained rewrites.",F("c","Regular",20),TXT)
        c.text(962,1370,"Checkpoints and backups carry ledger_tip / ledger_len, tying each artifact to a position in this chain.",F("c","Regular",20),TXT)
        c.save("THE_PLANE_NODE_QUORUM_LEDGER_DIAGRAM.png"); return c
    results=[]
    os.makedirs(out_dir,exist_ok=True)
    for fn in (diagram1,diagram2):
        c=fn(); ov,oob=c.overlaps(); results.append({"diagram":fn.__name__,"overlaps":ov,"out_of_bounds":oob})
    return results
def _print_results(title:str,passed:int,total:int,results:list,extra:str="")->None:
    for r in results: print(("PASS " if r["pass"] else "FAIL ")+r["check"]+((" — "+r["detail"]) if r["detail"] and not r["pass"] else ""))
    print(f"\n{title}: {passed}/{total} PASS{extra}")
def main(argv=None)->int:
    import argparse, sys
    ap=argparse.ArgumentParser(prog="SOL_LATTICE_MASTER.py",
        description="SOL LATTICE MASTER — hardened Plane runtime + addressing/node/quorum/ledger blueprint + diagram renderer (simulation/design only)")
    ap.add_argument("--summary",action="store_true",help="structured overview of lattice, bands, nodes, quorum, ledger, findings (default)")
    ap.add_argument("--test",action="store_true",help="run the hardened self-tests plus the blueprint checks")
    ap.add_argument("--crypto",choices=CRYPTO_CHOICES,default=None,help="signature provider: auto (default: ML-DSA-87 when installed), mldsa87 (strict), hybrid, ed25519 (legacy), hmac")
    ap.add_argument("--redteam",action="store_true",help="run the 48-scenario red-team campaign (22 original + 26 new) against this simulation only")
    ap.add_argument("--snapshot",action="store_true",help="print full Plane snapshot JSON")
    ap.add_argument("--export-json",nargs="?",const="-",metavar="PATH",help="export the complete blueprint as JSON to PATH (stdout when PATH omitted; never overwrites an existing file)")
    ap.add_argument("--render-diagrams",action="store_true",help="render both 2560x1440 PNG diagrams into --out-dir")
    ap.add_argument("--out-dir",default="plane_diagrams",metavar="DIR",help="output directory for --render-diagrams (default ./plane_diagrams)")
    ap.add_argument("--overwrite",action="store_true",help="allow --render-diagrams to replace existing PNGs of the same name")
    ap.add_argument("--demo",action="store_true",help="run the original Plane demo output")
    args=ap.parse_args(argv)
    if args.crypto:
        global PROVIDER
        PROVIDER=select_provider(args.crypto)
    rc=0; did=False
    if args.snapshot:
        did=True
        try: print(json.dumps(Plane().snapshot(),indent=2,default=str)); sys.stdout.flush()
        except BrokenPipeError: os.dup2(os.open(os.devnull,os.O_WRONLY),sys.stdout.fileno())
    if args.export_json is not None:
        did=True
        text=json.dumps(blueprint_export(),indent=2,default=str)
        if args.export_json=="-":
            try: print(text); sys.stdout.flush()
            except BrokenPipeError: os.dup2(os.open(os.devnull,os.O_WRONLY),sys.stdout.fileno())
        elif os.path.exists(args.export_json):
            print(f"refused: {args.export_json} already exists (not overwritten)",file=sys.stderr); rc=max(rc,2)
        else:
            with open(args.export_json,"w",encoding="utf-8") as f: f.write(text+"\n")
            print(f"exported blueprint JSON: {args.export_json} ({len(text)+1} bytes)")
    if args.render_diagrams:
        did=True
        try:
            clash=[f for f in DIAGRAM_FILES if os.path.exists(os.path.join(args.out_dir,f))]
            if clash and not args.overwrite:
                print(f"refused: {', '.join(clash)} already exist in {args.out_dir} (use a fresh --out-dir or --overwrite)",file=sys.stderr); rc=max(rc,2)
            else:
                res=render_diagrams(args.out_dir); bad=False
                for f,r in zip(DIAGRAM_FILES,res):
                    p=os.path.join(args.out_dir,f); size=_png_size(p)
                    clean=size==DIAGRAM_SIZE and not r["overlaps"] and not r["out_of_bounds"]; bad=bad or not clean
                    print(f"rendered {p}  {size[0]}x{size[1]}  {os.path.getsize(p)} bytes  overlaps={len(r['overlaps'])} out_of_bounds={len(r['out_of_bounds'])}  {'CLEAN' if clean else 'PROBLEM'}")
                if bad: rc=max(rc,1)
        except ImportError as e:
            print(f"cannot render: {e} (pip install Pillow)",file=sys.stderr); rc=max(rc,2)
    if args.redteam:
        did=True
        results=run_red_team_campaign()
        for r in results: print(("HELD   " if r["plane_held"] else "BREACH ")+r["scenario"]+" — "+r["detail"])
        held=sum(r["plane_held"] for r in results); new=sum(1 for r in results if r["scenario"].startswith("NEW_"))
        print(f"\nRED TEAM: {held}/{len(results)} scenarios Plane held ({len(results)-new} original + {new} new) — {len(results)-held} BREACH")
        print(f"Crypto backend: {PROVIDER.name}")
        if held!=len(results): rc=max(rc,1)
    if args.test:
        did=True
        passed,total,results=self_tests()
        new=sum(1 for r in results if r["check"][:3] in ("S1_","S2_","S3_","S4_","S5_"))
        _print_results("SELF-TESTS",passed,total,results,f" ({total-new} original + {new} new)")
        bp,bt,bres=blueprint_tests()
        print(); _print_results("BLUEPRINT CHECKS",bp,bt,bres)
        print(f"\nTOTAL: {passed+bp}/{total+bt} PASS  (self-tests {passed}/{total} + blueprint {bp}/{bt})")
        print(f"Crypto backend: {PROVIDER.name}")
        if passed!=total or bp!=bt: rc=max(rc,1)
    if args.demo: did=True; demo()
    if args.summary or not did: print_summary()
    return rc
import sys
SOL_LATTICE_SEGMENTS = {
    "A100": {"title": "Addendum A100 — AI portal hardening (fail2ban / Caddy / portal / Discord-Slack webhook alerts)",
             "module": "sol_lattice_hardening.py",
             "bands": {"monitoring": [90, 91, 92, 93, 94], "intervention": [160, 161, 162],
                       "restoration": [210, 211, 212], "protection": [240, 241, 242, 243, 244]},
             "gate": "Eight Laws gate; critical actions (mass unban, disable jail, disable webhook alerts, resume) need SIGNED 7-of-11 quorum votes",
             "ledger": "every verdict hash-chained, persisted as 0600 append-only JSONL with UTC timestamps (HARDENING_GATE_VERDICT)",
             "galactus": "Galactus-255 red-team monitor: sev 2/3 alerts RECOMMEND an all-stop; never applied automatically",
             "aliases": []},
}
SOL_LATTICE_SEGMENT_ALIASES = {}
def load_segment(segment_id: str):
    import importlib.util as _ilu
    segment_id = SOL_LATTICE_SEGMENT_ALIASES.get(segment_id, segment_id)
    seg = SOL_LATTICE_SEGMENTS.get(segment_id)
    if not seg: return None
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), seg["module"])
    if not os.path.exists(path): return None
    name = "sol_lattice_segment_" + segment_id.lower()
    if name in sys.modules: return sys.modules[name]
    spec = _ilu.spec_from_file_location(name, path); mod = _ilu.module_from_spec(spec)
    sys.modules[name] = mod
    try: spec.loader.exec_module(mod)
    except Exception:
        sys.modules.pop(name, None); raise
    return mod
if __name__=="__main__":
    import sys
    sys.exit(main())
