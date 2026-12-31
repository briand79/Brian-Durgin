import hashlib
import hmac
import html
import json
import struct
import time
from collections import OrderedDict

CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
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
MIN_DGRAM = 29
MAX_DGRAM = 1472
MIN_TTL = 1
MAX_TTL = 300
SOL_ANCHOR = 0
NODE_SCIENCE = 255
DECL_BIT = 0x80
LAW0_EARTH = 0x01
LAW0_HUMAN = 0x02
LAW1_PLANT = 0x40
UDP_PORT = 50255
HSS_LMS_SIG_LEN = 2512
PIN_LEN = 8
PIN_HASH_DOMAIN = b"G255/PIN/v1\x00"
MAX_CHAIN_FRAMES = 16
MAX_RESPONSE_BYTES = 4096
FRAME_DATA_MAX = 510
SW_MORE = 0x61
SW_OK = 0x9000
MAX_WS_FRAME = 8192
MAX_JSON_BYTES = 8192
MAX_JSON_DEPTH = 8
MAX_JSON_KEYS = 64
MAX_JSON_LIST = 64
MAX_HTML_LEN = 4096
NONCE_CACHE_CAP = 4096
RATE_CAPACITY = 20.0
RATE_REFILL_PER_SEC = 10.0
RATE_WINDOW_S = 1.0
RATE_WINDOW_MAX = 30
ALLOWED_ORIGINS = (
    "https://briand79.github.io",
    "http://127.0.0.1:8755",
    "http://localhost:8755",
    "http://127.0.0.1:8765",
    "http://localhost:8765",
)
BANDS = (
    ("command", 1, 15, (192, 168, 8)),
    ("monitoring", 16, 95, (192, 168, 16)),
    ("intervention", 96, 165, (192, 168, 96)),
    ("restoration", 166, 215, (10, 168, 0)),
    ("protection", 216, 245, (10, 216, 0)),
    ("science", 246, 255, (10, 246, 0)),
)
LMS_H = {5: 5, 6: 10, 7: 15, 8: 20, 9: 25}
LMS_P = {1: 265, 2: 133, 3: 67, 4: 34}


class GuardError(ValueError):
    pass


def origin_allowed(origin):
    if origin is None:
        return False
    if not isinstance(origin, str):
        return False
    if origin == "" or origin.lower() == "null":
        return False
    return origin in ALLOWED_ORIGINS


def cors_allow_origin(origin):
    if origin_allowed(origin):
        return origin
    return None


def constant_time_eq(left, right):
    if not isinstance(left, (bytes, bytearray)) or not isinstance(right, (bytes, bytearray)):
        raise GuardError("constant-time compare needs bytes")
    left = bytes(left)
    right = bytes(right)
    if len(left) != len(right):
        hmac.compare_digest(left, left)
        return False
    return hmac.compare_digest(left, right)


def pin_binding(salt, pin):
    salt = bytes(salt)
    pin = bytes(pin)
    if len(salt) != 16 or len(pin) != PIN_LEN:
        raise GuardError("PIN binding needs a 16-byte salt and an 8-byte PIN")
    return hashlib.sha256(PIN_HASH_DOMAIN + salt + pin).digest()


def pin_matches(salt, pin, expected_binding):
    return constant_time_eq(pin_binding(salt, pin), expected_binding)


class SlidingWindowRateLimiter:
    def __init__(self, capacity=RATE_CAPACITY, refill_per_sec=RATE_REFILL_PER_SEC, window_s=RATE_WINDOW_S, window_max=RATE_WINDOW_MAX, clock=None):
        self.capacity = float(capacity)
        self.refill_per_sec = float(refill_per_sec)
        self.window_s = float(window_s)
        self.window_max = int(window_max)
        self.clock = clock if clock is not None else time.monotonic
        self.peers = {}

    def _state(self, peer):
        now = self.clock()
        state = self.peers.get(peer)
        if state is None:
            state = {"tokens": self.capacity, "updated": now, "hits": []}
            self.peers[peer] = state
        elapsed = now - state["updated"]
        if elapsed > 0:
            state["tokens"] = min(self.capacity, state["tokens"] + elapsed * self.refill_per_sec)
            state["updated"] = now
        cutoff = now - self.window_s
        state["hits"] = [t for t in state["hits"] if t > cutoff]
        return state, now

    def allow(self, peer):
        if peer is None:
            peer = ""
        state, now = self._state(str(peer))
        if len(state["hits"]) >= self.window_max:
            return False
        if state["tokens"] < 1.0:
            return False
        state["tokens"] -= 1.0
        state["hits"].append(now)
        return True


class LruNonceCache:
    def __init__(self, capacity=NONCE_CACHE_CAP):
        if capacity < 1:
            raise GuardError("nonce cache capacity must be positive")
        self.capacity = int(capacity)
        self.items = OrderedDict()

    def seen(self, key):
        return key in self.items

    def remember(self, key):
        if key in self.items:
            self.items.move_to_end(key)
            return False
        self.items[key] = True
        if len(self.items) > self.capacity:
            self.items.popitem(last=False)
        return True

    def check_and_store(self, key):
        if self.seen(key):
            return False
        return self.remember(key)

    def __len__(self):
        return len(self.items)


def node_octets(node):
    if isinstance(node, bool) or not isinstance(node, int):
        raise GuardError("node must be an integer")
    if node == SOL_ANCHOR:
        raise GuardError("Sol 0 is the non-routable trust anchor")
    for name, lo, hi, prefix in BANDS:
        if lo <= node <= hi:
            return prefix + (node,)
    raise GuardError("node must be in 1..255")


def ip_tuple(ip):
    if isinstance(ip, (tuple, list)) and len(ip) == 4:
        octets = tuple(int(x) for x in ip)
    elif isinstance(ip, str):
        parts = ip.split(".")
        if len(parts) != 4:
            raise GuardError("malformed IPv4 address")
        try:
            octets = tuple(int(p) for p in parts)
        except ValueError:
            raise GuardError("malformed IPv4 address")
    else:
        raise GuardError("malformed IPv4 address")
    if any(o < 0 or o > 255 for o in octets):
        raise GuardError("malformed IPv4 address")
    return octets


def ip_to_node(ip):
    octets = ip_tuple(ip)
    if octets[3] == 0:
        raise GuardError("Sol 0 or .0 network address is not routable")
    for name, lo, hi, prefix in BANDS:
        if octets[0] == prefix[0] and octets[1] == prefix[1] and octets[2] == prefix[2] and lo <= octets[3] <= hi:
            return octets[3]
    raise GuardError("IPv4 address is outside the six Sol Lattice band subnets")


def effects_law_code(effects):
    if isinstance(effects, bool) or not isinstance(effects, int) or effects < 0 or effects > 255:
        raise GuardError("effects must be a byte")
    if effects & LAW0_EARTH:
        return 0x01
    if effects & (LAW0_HUMAN | LAW1_PLANT):
        return 0x02
    if (effects & DECL_BIT) == 0:
        return 0x20
    return 0x00


def validate_envelope_17(dgram, require_aead=False):
    if not isinstance(dgram, (bytes, bytearray)):
        raise GuardError("envelope must be bytes")
    dgram = bytes(dgram)
    n = len(dgram)
    if n < MIN_DGRAM or n > MAX_DGRAM:
        raise GuardError("envelope length outside 29..1472")
    if dgram[0:4] != MAGIC:
        raise GuardError("bad magic")
    if dgram[4] != VERSION:
        raise GuardError("unsupported version")
    flags = dgram[5]
    rsvd = struct.unpack(">H", dgram[6:8])[0]
    plen = struct.unpack(">I", dgram[8:12])[0]
    if rsvd != 0 or (flags & ~FLAG_ALLOWED) != 0:
        raise GuardError("reserved bits set")
    aead = bool(flags & FLAG_AEAD)
    if require_aead and not aead:
        raise GuardError("plaintext refused")
    if aead:
        if n < HEADER_LEN + AEAD_NONCE_LEN + AEAD_TAG_LEN + BODY_LEN:
            raise GuardError("AEAD datagram too short")
        if plen != n - HEADER_LEN:
            raise GuardError("payload_len mismatch")
        return {
            "aead": True,
            "flags": flags,
            "heartbeat": bool(flags & FLAG_HEARTBEAT),
            "all_stop": bool(flags & FLAG_ALL_STOP),
            "header": dgram[0:HEADER_LEN],
            "aead_nonce": dgram[HEADER_LEN:HEADER_LEN + AEAD_NONCE_LEN],
            "sealed": dgram[HEADER_LEN + AEAD_NONCE_LEN:],
            "length": n,
            "src": None,
            "dst": None,
        }
    if plen != n - HEADER_LEN:
        raise GuardError("payload_len mismatch")
    if n < HEADER_LEN + BODY_LEN:
        raise GuardError("17-byte body truncated")
    src, dst, seq, nonce, ttl, issued = struct.unpack(">BBIIHI", dgram[12:28])
    effects = dgram[28]
    if src == SOL_ANCHOR or dst == SOL_ANCHOR:
        raise GuardError("envelope names Sol 0")
    if src < 1 or src > NODE_SCIENCE or dst < 1 or dst > NODE_SCIENCE:
        raise GuardError("node id out of range")
    if ttl < MIN_TTL or ttl > MAX_TTL:
        raise GuardError("TTL out of range")
    law = effects_law_code(effects)
    if law == 0x01 or law == 0x02:
        raise GuardError("Eight Laws refusal")
    if law == 0x20:
        raise GuardError("effects not declared")
    return {
        "aead": False,
        "flags": flags,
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
        "length": n,
    }


def open_aead_envelope(key, dgram):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    except ImportError:
        raise GuardError("cryptography package is required for ChaCha20-Poly1305")
    key = bytes(key)
    if len(key) != 32:
        raise GuardError("key must be 32 bytes")
    env = validate_envelope_17(dgram, require_aead=True)
    try:
        body = ChaCha20Poly1305(key).decrypt(env["aead_nonce"], env["sealed"], env["header"])
    except Exception:
        raise GuardError("ChaCha20-Poly1305 authentication failed")
    if len(body) < BODY_LEN:
        raise GuardError("17-byte body truncated")
    flags = env["header"][5] & (FLAG_HEARTBEAT | FLAG_ALL_STOP)
    plain = env["header"][0:5] + bytes([flags]) + env["header"][6:8] + struct.pack(">I", len(body)) + body
    fields = validate_envelope_17(plain, require_aead=False)
    fields["aead"] = True
    fields["aead_nonce"] = env["aead_nonce"]
    fields["outer_length"] = env["length"]
    return fields


def validate_inbound_guarded(src_ip, dst_ip, dgram, nonce_cache=None, rate_limiter=None, key=None, allow_loopback=False):
    if rate_limiter is not None and not rate_limiter.allow(src_ip):
        raise GuardError("rate limit exceeded")
    env = validate_envelope_17(dgram, require_aead=key is not None)
    if env["aead"]:
        if key is None:
            raise GuardError("AEAD key required")
        env = open_aead_envelope(key, dgram)
    src_node = ip_to_node(src_ip) if not (allow_loopback and str(src_ip).startswith("127.")) else env["src"]
    if env["src"] != src_node:
        raise GuardError("source IP does not match envelope src node")
    if dst_ip is not None:
        dst_node = ip_to_node(dst_ip) if not (allow_loopback and str(dst_ip).startswith("127.")) else env["dst"]
        if env["dst"] != dst_node:
            raise GuardError("destination IP does not match envelope dst node")
    if nonce_cache is not None:
        token = (env["src"], env["nonce"], env["seq"])
        if not nonce_cache.check_and_store(token):
            raise GuardError("replayed nonce or sequence")
    return env


def parse_ws_frame(raw, max_frame=MAX_WS_FRAME, require_mask=True):
    raw = bytes(raw)
    if len(raw) < 2:
        raise GuardError("truncated WebSocket header")
    b0 = raw[0]
    b1 = raw[1]
    fin = (b0 & 0x80) != 0
    rsv = b0 & 0x70
    opcode = b0 & 0x0F
    masked = (b1 & 0x80) != 0
    n = b1 & 0x7F
    idx = 2
    if rsv != 0:
        raise GuardError("reserved WebSocket bits set")
    if opcode not in (0, 1, 2, 8, 9, 10):
        raise GuardError("unsupported WebSocket opcode")
    if opcode >= 8 and (not fin or n > 125):
        raise GuardError("invalid WebSocket control frame")
    if n == 126:
        if len(raw) < 4:
            raise GuardError("truncated WebSocket length")
        n = struct.unpack(">H", raw[2:4])[0]
        idx = 4
    elif n == 127:
        if len(raw) < 10:
            raise GuardError("truncated WebSocket length")
        n = struct.unpack(">Q", raw[2:10])[0]
        idx = 10
        if n > 0x7FFFFFFFFFFFFFFF:
            raise GuardError("invalid WebSocket length")
    if n > max_frame:
        raise GuardError("WebSocket frame exceeds max payload cap")
    if require_mask and not masked:
        raise GuardError("client WebSocket frames must be masked")
    mask = b""
    if masked:
        if len(raw) < idx + 4:
            raise GuardError("truncated WebSocket mask")
        mask = raw[idx:idx + 4]
        idx += 4
    if len(raw) < idx + n:
        raise GuardError("truncated WebSocket payload")
    if len(raw) != idx + n:
        raise GuardError("trailing WebSocket bytes")
    data = raw[idx:idx + n]
    if masked:
        data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
    return {"fin": fin, "opcode": opcode, "masked": masked, "payload": data, "length": n}


def json_depth(value, depth=1):
    if depth > MAX_JSON_DEPTH:
        raise GuardError("JSON nesting exceeds depth cap")
    if isinstance(value, dict):
        if len(value) > MAX_JSON_KEYS:
            raise GuardError("JSON object exceeds key cap")
        deepest = depth
        for item in value.values():
            deepest = max(deepest, json_depth(item, depth + 1))
        return deepest
    if isinstance(value, list):
        if len(value) > MAX_JSON_LIST:
            raise GuardError("JSON array exceeds length cap")
        deepest = depth
        for item in value:
            deepest = max(deepest, json_depth(item, depth + 1))
        return deepest
    return depth


def parse_json_bounded(raw, max_bytes=MAX_JSON_BYTES):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    raw = bytes(raw)
    if len(raw) > max_bytes:
        raise GuardError("JSON payload exceeds max size")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise GuardError("JSON payload is not UTF-8")
    try:
        obj = json.loads(text)
    except ValueError:
        raise GuardError("malformed JSON")
    json_depth(obj)
    return obj


def remaining_from_sw2(sw2):
    if not isinstance(sw2, int) or sw2 < 0 or sw2 > 255:
        raise GuardError("SW2 out of range")
    return 256 if sw2 == 0 else sw2


def next_iso7816_le(sw2, assembled):
    want = remaining_from_sw2(sw2)
    room = MAX_RESPONSE_BYTES - assembled
    if room <= 0:
        raise GuardError("oversized payload rejected")
    if want > room:
        want = room
    if want > FRAME_DATA_MAX:
        want = FRAME_DATA_MAX
    return want


def validate_iso7816_chain(frames):
    if not isinstance(frames, (list, tuple)) or not frames:
        raise GuardError("ISO 7816 chain is empty")
    if len(frames) > MAX_CHAIN_FRAMES:
        raise GuardError("max-chain-limit exceeded")
    assembled = bytearray()
    for index, frame in enumerate(frames):
        payload = bytes(frame)
        if len(payload) < 2:
            raise GuardError("APDU response shorter than SW1 SW2")
        data, sw1, sw2 = payload[:-2], payload[-2], payload[-1]
        last = index == len(frames) - 1
        if last:
            if (sw1 << 8 | sw2) != SW_OK:
                raise GuardError("final chain frame must end with SW 0x9000")
        else:
            if sw1 != SW_MORE:
                raise GuardError("intermediate chain frame must use SW1 0x61")
            if not data:
                raise GuardError("empty 0x61 chain frame rejected")
        if len(assembled) + len(data) > MAX_RESPONSE_BYTES:
            raise GuardError("oversized payload rejected")
        assembled.extend(data)
    return bytes(assembled)


def lms_ots_p(ots_type):
    if ots_type not in LMS_P:
        raise GuardError("unsupported LM-OTS type")
    return LMS_P[ots_type]


def lms_tree_h(lms_type):
    if lms_type not in LMS_H:
        raise GuardError("unsupported LMS type")
    return LMS_H[lms_type]


def lms_sig_len(lms_type, ots_type):
    return 44 + lms_ots_p(ots_type) * 32 + lms_tree_h(lms_type) * 32


def parse_hss_lms_signature(sig, expected_len=HSS_LMS_SIG_LEN):
    sig = bytes(sig)
    if len(sig) != expected_len:
        raise GuardError("HSS/LMS signature length mismatch")
    if len(sig) < 8:
        raise GuardError("truncated HSS/LMS blob")
    nspk = struct.unpack(">I", sig[0:4])[0]
    if nspk > 7:
        raise GuardError("HSS Nspk out of range")
    levels = nspk + 1
    off = 4
    parsed = []
    for level in range(levels):
        if off + 12 > len(sig):
            raise GuardError("truncated LMS signature header")
        q = struct.unpack(">I", sig[off:off + 4])[0]
        ots_type = struct.unpack(">I", sig[off + 4:off + 8])[0]
        if ots_type not in LMS_P:
            raise GuardError("unsupported LM-OTS type")
        p = LMS_P[ots_type]
        y_off = off + 40
        type_off = y_off + p * 32
        if type_off + 4 > len(sig):
            raise GuardError("truncated LM-OTS body")
        lms_type = struct.unpack(">I", sig[type_off:type_off + 4])[0]
        if lms_type not in LMS_H:
            raise GuardError("unsupported LMS type")
        h = LMS_H[lms_type]
        if q >= (1 << h):
            raise GuardError("LMS OTS index out of range")
        need = lms_sig_len(lms_type, ots_type)
        if off + need > len(sig):
            raise GuardError("truncated LMS Merkle path")
        path_off = type_off + 4
        nodes = []
        for i in range(h):
            nodes.append(sig[path_off + i * 32:path_off + (i + 1) * 32])
        parsed.append({"q": q, "ots_type": ots_type, "lms_type": lms_type, "h": h, "p": p, "path": nodes})
        off += need
        if level < levels - 1:
            if off + 56 > len(sig):
                raise GuardError("truncated HSS signed public key")
            off += 56
    if off != len(sig):
        raise GuardError("HSS/LMS signature has trailing bytes")
    return {"nspk": nspk, "levels": parsed, "length": len(sig)}


def sanitize_html(text, max_len=MAX_HTML_LEN):
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)
    if len(text) > max_len:
        text = text[:max_len]
    return html.escape(text, quote=True)


def sanitize_telemetry(obj):
    if isinstance(obj, dict):
        out = {}
        if len(obj) > MAX_JSON_KEYS:
            raise GuardError("telemetry object exceeds key cap")
        for key, value in obj.items():
            safe_key = sanitize_html(str(key), 64)
            out[safe_key] = sanitize_telemetry(value)
        return out
    if isinstance(obj, list):
        if len(obj) > MAX_JSON_LIST:
            raise GuardError("telemetry array exceeds length cap")
        return [sanitize_telemetry(item) for item in obj]
    if isinstance(obj, str):
        return sanitize_html(obj)
    if isinstance(obj, bool) or obj is None:
        return obj
    if isinstance(obj, int):
        return obj
    if isinstance(obj, float):
        if obj != obj or obj in (float("inf"), float("-inf")):
            raise GuardError("non-finite telemetry number")
        return obj
    return sanitize_html(str(obj))


def safe_error_message(exc):
    text = str(exc) if exc is not None else "refused"
    cleaned = []
    for ch in text:
        o = ord(ch)
        if ch in ("<", ">", "&", '"', "'"):
            cleaned.append("?")
        elif o < 32 or o == 127:
            cleaned.append("?")
        else:
            cleaned.append(ch)
    out = "".join(cleaned)
    if len(out) > 160:
        out = out[:160]
    return out
