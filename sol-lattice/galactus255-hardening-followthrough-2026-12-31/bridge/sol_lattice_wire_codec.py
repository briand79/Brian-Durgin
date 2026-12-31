import struct
from typing import Dict, Optional, Tuple

try:
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
except ImportError:
    ChaCha20Poly1305 = None

MAGIC = b"G255"
VERSION = 1
FLAG_AEAD = 0x01
FLAG_HEARTBEAT = 0x02
FLAG_ALL_STOP = 0x04
FLAG_ALLOWED = FLAG_AEAD | FLAG_HEARTBEAT | FLAG_ALL_STOP
HEADER_LEN = 12
BODY_LEN = 17
AEAD_NONCE_LEN = 12
AEAD_TAG_LEN = 16
AEAD_OVERHEAD = AEAD_NONCE_LEN + AEAD_TAG_LEN
MIN_DGRAM = 29
MAX_DGRAM = 1472
MIN_TTL = 1
MAX_TTL = 300
SOL_ANCHOR = 0
NODE_SCIENCE = 255
ACT_ZERO_LOOPBACK = 256
DECL_BIT = 0x80


class SolLatticeWireError(ValueError):
    pass


def _int(val, name: str, lo: int, hi: int) -> int:
    if isinstance(val, bool) or not isinstance(val, int):
        raise SolLatticeWireError(f"{name} must be an integer")
    if val < lo or val > hi:
        raise SolLatticeWireError(f"{name} must be in {lo}..{hi}")
    return val


def _addr(val, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int):
        raise SolLatticeWireError(f"{name} must be an integer")
    if val == ACT_ZERO_LOOPBACK:
        raise SolLatticeWireError(f"{name} Act 256 is refused")
    if val == SOL_ANCHOR:
        raise SolLatticeWireError(f"{name} Sol 0 is refused")
    if val < 1 or val > NODE_SCIENCE:
        raise SolLatticeWireError(f"{name} must be a node in 1..255")
    return val


def _bytes(val, name: str) -> bytes:
    if not isinstance(val, (bytes, bytearray)):
        raise SolLatticeWireError(f"{name} must be bytes")
    return bytes(val)


def build_body(src: int, dst: int, seq: int, nonce: int, ttl: int, issued: int, effects: int, payload: bytes = b"") -> bytes:
    src = _addr(src, "src")
    dst = _addr(dst, "dst")
    seq = _int(seq, "seq", 0, 0xFFFFFFFF)
    nonce = _int(nonce, "nonce", 0, 0xFFFFFFFF)
    ttl = _int(ttl, "ttl", 0, 0xFFFF)
    issued = _int(issued, "issued", 0, 0xFFFFFFFF)
    effects = _int(effects, "effects", 0, 0xFF)
    payload = _bytes(payload, "payload")
    body = struct.pack(">BBIIHI", src, dst, seq, nonce, ttl, issued) + bytes([effects]) + payload
    if len(body) != BODY_LEN + len(payload):
        raise SolLatticeWireError("body length mismatch")
    return body


def encode_plaintext(src: int, dst: int, seq: int, nonce: int, ttl: int, issued: int, effects: int, payload: bytes = b"", heartbeat: bool = False, all_stop: bool = False) -> bytes:
    flags = (FLAG_HEARTBEAT if heartbeat else 0) | (FLAG_ALL_STOP if all_stop else 0)
    body = build_body(src, dst, seq, nonce, ttl, issued, effects, payload)
    dgram = MAGIC + bytes([VERSION, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body)) + body
    if len(dgram) < MIN_DGRAM or len(dgram) > MAX_DGRAM:
        raise SolLatticeWireError(f"datagram length {len(dgram)} outside {MIN_DGRAM}..{MAX_DGRAM}")
    return dgram


def encode_aead(key: bytes, aead_nonce: bytes, src: int, dst: int, seq: int, nonce: int, ttl: int, issued: int, effects: int, payload: bytes = b"", heartbeat: bool = False, all_stop: bool = False) -> bytes:
    if ChaCha20Poly1305 is None:
        raise SolLatticeWireError("cryptography package is required for ChaCha20-Poly1305")
    key = _bytes(key, "key")
    aead_nonce = _bytes(aead_nonce, "aead_nonce")
    if len(key) != 32:
        raise SolLatticeWireError("key must be 32 bytes")
    if len(aead_nonce) != AEAD_NONCE_LEN:
        raise SolLatticeWireError("aead_nonce must be 12 bytes")
    flags = FLAG_AEAD | (FLAG_HEARTBEAT if heartbeat else 0) | (FLAG_ALL_STOP if all_stop else 0)
    body = build_body(src, dst, seq, nonce, ttl, issued, effects, payload)
    inner = HEADER_LEN + len(body)
    if inner < MIN_DGRAM or inner > MAX_DGRAM:
        raise SolLatticeWireError(f"envelope length {inner} outside {MIN_DGRAM}..{MAX_DGRAM}")
    header = MAGIC + bytes([VERSION, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body) + AEAD_TAG_LEN + HEADER_LEN)
    sealed = ChaCha20Poly1305(key).encrypt(aead_nonce, body, header)
    return header + aead_nonce + sealed


def parse_plaintext(dgram: bytes) -> Dict[str, object]:
    dgram = _bytes(dgram, "datagram")
    if len(dgram) < MIN_DGRAM or len(dgram) > MAX_DGRAM:
        raise SolLatticeWireError(f"datagram length {len(dgram)} outside {MIN_DGRAM}..{MAX_DGRAM}")
    if dgram[0:4] != MAGIC:
        raise SolLatticeWireError("bad magic")
    ver = dgram[4]
    flags = dgram[5]
    rsvd = struct.unpack(">H", dgram[6:8])[0]
    plen = struct.unpack(">I", dgram[8:12])[0]
    if ver != VERSION:
        raise SolLatticeWireError("unsupported version")
    if rsvd != 0 or (flags & ~FLAG_ALLOWED) != 0:
        raise SolLatticeWireError("reserved bits set")
    if plen != len(dgram) - HEADER_LEN:
        raise SolLatticeWireError("payload_len mismatch")
    src, dst, seq, nonce, ttl, issued = struct.unpack(">BBIIHI", dgram[12:28])
    effects = dgram[28]
    return {
        "version": ver,
        "flags": flags,
        "aead": bool(flags & FLAG_AEAD),
        "heartbeat": bool(flags & FLAG_HEARTBEAT),
        "all_stop": bool(flags & FLAG_ALL_STOP),
        "src": src,
        "dst": dst,
        "seq": seq,
        "nonce": nonce,
        "ttl": ttl,
        "issued": issued,
        "effects": effects,
        "payload": dgram[29:],
        "length": len(dgram),
    }


def decode_aead(key: bytes, outer: bytes) -> Tuple[bytes, Dict[str, object]]:
    if ChaCha20Poly1305 is None:
        raise SolLatticeWireError("cryptography package is required for ChaCha20-Poly1305")
    key = _bytes(key, "key")
    outer = _bytes(outer, "outer")
    if len(key) != 32:
        raise SolLatticeWireError("key must be 32 bytes")
    if len(outer) < HEADER_LEN + AEAD_OVERHEAD + BODY_LEN:
        raise SolLatticeWireError("AEAD datagram too short")
    if outer[0:4] != MAGIC:
        raise SolLatticeWireError("bad magic")
    if (outer[5] & FLAG_AEAD) == 0:
        raise SolLatticeWireError("AEAD flag not set")
    header = outer[0:HEADER_LEN]
    aead_nonce = outer[HEADER_LEN:HEADER_LEN + AEAD_NONCE_LEN]
    sealed = outer[HEADER_LEN + AEAD_NONCE_LEN:]
    try:
        body = ChaCha20Poly1305(key).decrypt(aead_nonce, sealed, header)
    except Exception as exc:
        raise SolLatticeWireError("ChaCha20-Poly1305 authentication failed") from exc
    ct_len = len(sealed) - AEAD_TAG_LEN
    plain = header[0:5] + header[5:8] + struct.pack(">I", ct_len) + body
    fields = parse_plaintext(plain)
    fields["aead_nonce"] = aead_nonce
    fields["outer_length"] = len(outer)
    return plain, fields


def _pick(d: dict, names, default=None):
    for n in names:
        if n in d and d[n] is not None:
            return d[n]
    return default


def from_master_dict(d: dict, key: Optional[bytes] = None, aead_nonce: Optional[bytes] = None, aead: bool = True) -> bytes:
    if not isinstance(d, dict):
        raise SolLatticeWireError("envelope must be a dict")
    src = _pick(d, ("src", "source", "from"))
    dst = _pick(d, ("dst", "destination", "to"))
    seq = _pick(d, ("seq", "sequence"), 1)
    nonce = _pick(d, ("nonce", "env_nonce"), 0)
    ttl = _pick(d, ("ttl", "ttl_s"), 30)
    issued = _pick(d, ("issued", "issued_s", "ts"), 0)
    effects = _pick(d, ("effects", "declared_effects", "eff"), DECL_BIT)
    payload = _pick(d, ("payload", "body", "data"), b"")
    if isinstance(payload, str):
        payload = payload.encode("utf-8")
    if isinstance(nonce, (bytes, bytearray)):
        if len(nonce) != 4:
            raise SolLatticeWireError("envelope nonce must be 4 bytes")
        nonce = int.from_bytes(nonce, "big")
    heartbeat = bool(_pick(d, ("heartbeat",), False))
    signal = _pick(d, ("signal", "kind"), None)
    all_stop = bool(_pick(d, ("all_stop", "allstop"), False)) or signal == "ALL_STOP"
    if isinstance(dst, str) and dst == "ALL_STOP":
        raise SolLatticeWireError("ALL_STOP is flag bit 2, not a destination address")
    if aead:
        if key is None or aead_nonce is None:
            raise SolLatticeWireError("AEAD encoding needs key and aead_nonce")
        return encode_aead(key, aead_nonce, src, dst, seq, nonce, ttl, issued, effects, payload, heartbeat, all_stop)
    return encode_plaintext(src, dst, seq, nonce, ttl, issued, effects, payload, heartbeat, all_stop)
