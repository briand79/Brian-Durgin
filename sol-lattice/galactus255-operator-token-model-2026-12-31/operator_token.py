import hashlib
import hmac
import struct

OP_AUTH_DOMAIN = b"G255/OPERATOR-AUTH/v1\x00"
CHALLENGE_DOMAIN = b"G255/CHALLENGE/v1\x00"
PIN_HASH_DOMAIN = b"G255/PIN/v1\x00"
D_PBLC = b"\x80\x80"
D_MESG = b"\x81\x81"
D_LEAF = b"\x82\x82"
D_INTR = b"\x83\x83"
LMS_TYPE_H10 = 6
LMOTS_TYPE_W4 = 3
TREE_HEIGHT = 10
LEAF_COUNT = 1 << TREE_HEIGHT
OTS_P = 67
OTS_W = 4
OTS_LS = 4
OTS_MAX_STEP = (1 << OTS_W) - 1
HSS_LEVELS = 1
HSS_LMS_SIG_LEN = 2512
LMS_SIG_LEN = 2508
HSS_PUBLIC_KEY_LEN = 60
PIN_LEN = 8
PIN_TRIES_MAX = 3
TEST_PIN = b"20261213"
TEST_I = hashlib.sha256(b"G255 operator token TEST identifier, not a real key").digest()[:16]
TEST_SEED = hashlib.sha256(b"G255 operator token TEST seed, not a real key").digest()
AID = bytes.fromhex("F0473235354F5001")
ATR = bytes.fromhex("3B00")
CLA_ISO = 0x00
CLA_TOKEN = 0x80
INS_SELECT = 0xA4
INS_VERIFY = 0x20
INS_GET_RESPONSE = 0xC0
INS_GET_TOKEN = 0xC0
INS_GET_STATUS = 0xF2
SW_OK = b"\x90\x00"
SW_WRONG_LENGTH = b"\x67\x00"
SW_BLOCKED = b"\x69\x83"
SW_CONDITIONS = b"\x69\x85"
SW_NOT_FOUND = b"\x6A\x82"
SW_INS_NOT_SUPPORTED = b"\x6D\x00"
SW_CLA_NOT_SUPPORTED = b"\x6E\x00"
SLCR_START_READER = 0x5A
ST_OK = 0x00
ST_NO_CARD = 0x02
SLCR_MAX_PAYLOAD = 0x0200
CHUNK_MAX = SLCR_MAX_PAYLOAD - 2


class TokenError(Exception):
    pass


def sha256(data):
    return hashlib.sha256(bytes(data)).digest()


def pin_binding(salt, pin):
    if len(salt) != 16 or len(pin) != PIN_LEN:
        raise TokenError("PIN binding needs a 16-byte salt and an 8-byte PIN")
    return sha256(PIN_HASH_DOMAIN + bytes(salt) + bytes(pin))


def build_challenge(boot_nonce, counter):
    if len(boot_nonce) != 16:
        raise TokenError("boot nonce must be 16 bytes")
    if not 0 <= counter <= 0xFFFFFFFFFFFFFFFF:
        raise TokenError("counter must fit in 8 bytes")
    return sha256(CHALLENGE_DOMAIN + bytes(boot_nonce) + counter.to_bytes(8, "big"))


def op_auth_message(challenge, op_cmd):
    if len(challenge) != 32 or len(op_cmd) != 4:
        raise TokenError("challenge must be 32 bytes and op_cmd 4 bytes")
    return OP_AUTH_DOMAIN + bytes(challenge) + bytes(op_cmd)


def chain_hash(identifier, q_bytes, index, step, value):
    return sha256(identifier + q_bytes + index.to_bytes(2, "big") + bytes([step]) + value)


def ots_private_element(seed, q_bytes, index):
    return sha256(seed + q_bytes + index.to_bytes(2, "big") + b"\xff")


def ots_chain(identifier, q_bytes, index, start, value):
    out = bytes(value)
    for step in range(start, OTS_MAX_STEP):
        out = chain_hash(identifier, q_bytes, index, step, out)
    return out


def message_digits(message_hash, identifier, q_bytes, randomizer):
    q_digest = sha256(identifier + q_bytes + D_MESG + randomizer + message_hash)
    total = 0
    for i in range(OTS_P - 3):
        nibble = (q_digest[i // 2] >> 4) if i % 2 == 0 else (q_digest[i // 2] & 0x0F)
        total += OTS_MAX_STEP - nibble
    checksum = total << OTS_LS
    wide = q_digest + checksum.to_bytes(2, "big")
    digits = []
    for i in range(OTS_P):
        byte = wide[i // 2]
        digits.append((byte >> 4) if i % 2 == 0 else (byte & 0x0F))
    return q_digest, digits


class LmsTestKey:
    def __init__(self, identifier=TEST_I, seed=TEST_SEED):
        if len(identifier) != 16 or len(seed) != 32:
            raise TokenError("test key needs a 16-byte identifier and a 32-byte seed")
        self.identifier = bytes(identifier)
        self.seed = bytes(seed)
        self.next_q = 0
        self.tree = [b""] * (2 * LEAF_COUNT)
        for q in range(LEAF_COUNT):
            self.tree[LEAF_COUNT + q] = self._leaf_hash(q)
        for node in range(LEAF_COUNT - 1, 0, -1):
            joined = self.tree[2 * node] + self.tree[2 * node + 1]
            self.tree[node] = sha256(self.identifier + node.to_bytes(4, "big") + D_INTR + joined)
        self.root = self.tree[1]
        self.public_key = struct.pack(">III", HSS_LEVELS, LMS_TYPE_H10, LMOTS_TYPE_W4) + self.identifier + self.root

    def _ots_public(self, q):
        q_bytes = q.to_bytes(4, "big")
        parts = []
        for i in range(OTS_P):
            start_value = ots_private_element(self.seed, q_bytes, i)
            parts.append(ots_chain(self.identifier, q_bytes, i, 0, start_value))
        return sha256(self.identifier + q_bytes + D_PBLC + b"".join(parts))

    def _leaf_hash(self, q):
        node = (LEAF_COUNT + q).to_bytes(4, "big")
        return sha256(self.identifier + node + D_LEAF + self._ots_public(q))

    def sign(self, message):
        if self.next_q >= LEAF_COUNT:
            raise TokenError("test key leaf supply exhausted")
        q = self.next_q
        self.next_q += 1
        q_bytes = q.to_bytes(4, "big")
        randomizer = sha256(self.seed + b"R" + q_bytes + bytes(message))
        q_digest, digits = message_digits(bytes(message), self.identifier, q_bytes, randomizer)
        signed_parts = []
        for i in range(OTS_P):
            value = ots_private_element(self.seed, q_bytes, i)
            for step in range(digits[i]):
                value = chain_hash(self.identifier, q_bytes, i, step, value)
            signed_parts.append(value)
        path = []
        node = LEAF_COUNT + q
        while node > 1:
            path.append(self.tree[node ^ 1])
            node //= 2
        lms_sig = q_bytes + struct.pack(">I", LMOTS_TYPE_W4) + randomizer + b"".join(signed_parts)
        lms_sig += struct.pack(">I", LMS_TYPE_H10) + b"".join(path)
        if len(lms_sig) != LMS_SIG_LEN:
            raise TokenError("internal LMS signature length error")
        signature = struct.pack(">I", HSS_LEVELS - 1) + lms_sig
        if len(signature) != HSS_LMS_SIG_LEN:
            raise TokenError("internal HSS signature length error")
        return signature


_SHARED_TEST_KEY = None


def shared_test_key():
    global _SHARED_TEST_KEY
    if _SHARED_TEST_KEY is None:
        _SHARED_TEST_KEY = LmsTestKey()
    return _SHARED_TEST_KEY


def verify_hss_lms(public_key, message, signature):
    public_key = bytes(public_key)
    signature = bytes(signature)
    message = bytes(message)
    if len(public_key) != HSS_PUBLIC_KEY_LEN or len(signature) != HSS_LMS_SIG_LEN:
        return False
    levels, lms_type, ots_type = struct.unpack(">III", public_key[:12])
    if levels != HSS_LEVELS or lms_type != LMS_TYPE_H10 or ots_type != LMOTS_TYPE_W4:
        return False
    identifier = public_key[12:28]
    root = public_key[28:60]
    nspk = struct.unpack(">I", signature[:4])[0]
    if nspk != HSS_LEVELS - 1:
        return False
    body = signature[4:]
    q = struct.unpack(">I", body[:4])[0]
    if q >= LEAF_COUNT:
        return False
    if struct.unpack(">I", body[4:8])[0] != LMOTS_TYPE_W4:
        return False
    randomizer = body[8:40]
    y_values = [body[40 + 32 * i:72 + 32 * i] for i in range(OTS_P)]
    tail = 40 + 32 * OTS_P
    if struct.unpack(">I", body[tail:tail + 4])[0] != LMS_TYPE_H10:
        return False
    path = [body[tail + 4 + 32 * i:tail + 36 + 32 * i] for i in range(TREE_HEIGHT)]
    if tail + 4 + 32 * TREE_HEIGHT != len(body):
        return False
    q_bytes = q.to_bytes(4, "big")
    q_digest, digits = message_digits(message, identifier, q_bytes, randomizer)
    parts = []
    for i in range(OTS_P):
        value = y_values[i]
        for step in range(digits[i], OTS_MAX_STEP):
            value = chain_hash(identifier, q_bytes, i, step, value)
        parts.append(value)
    ots_public = sha256(identifier + q_bytes + D_PBLC + b"".join(parts))
    node = LEAF_COUNT + q
    current = sha256(identifier + node.to_bytes(4, "big") + D_LEAF + ots_public)
    level = 0
    while node > 1:
        sibling = path[level]
        if node % 2 == 0:
            joined = current + sibling
        else:
            joined = sibling + current
        node //= 2
        current = sha256(identifier + node.to_bytes(4, "big") + D_INTR + joined)
        level += 1
    return hmac.compare_digest(current, root)


def verify_operator_auth(public_key, challenge, op_cmd, signature):
    try:
        message = op_auth_message(challenge, op_cmd)
    except TokenError:
        return False
    return verify_hss_lms(public_key, message, signature)


def crc16(data, init=0xFFFF):
    crc = init
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def reader_frame(status, payload):
    payload = bytes(payload)
    body = bytes([status]) + struct.pack(">H", len(payload)) + payload
    return bytes([SLCR_START_READER]) + body + struct.pack(">H", crc16(body))


class OperatorTokenCard:
    def __init__(self, pin=TEST_PIN, key=None, chunk=CHUNK_MAX):
        pin = bytes(pin)
        if len(pin) != PIN_LEN:
            raise TokenError("PIN must be 8 bytes")
        if not 1 <= chunk <= CHUNK_MAX:
            raise TokenError("chunk must fit one SLCR-1 frame")
        self.pin = pin
        self.key = shared_test_key() if key is None else key
        self.chunk = chunk
        self.present = 1
        self.powered = False
        self.selected = False
        self.verified = False
        self.tries = PIN_TRIES_MAX
        self.blocked = False
        self.pending = b""
        self.offset = 0
        self.apdus_seen = []

    def insert(self):
        self.present = 1

    def pull(self):
        self.present = 0
        self.powered = False
        self.selected = False
        self.verified = False
        self.pending = b""
        self.offset = 0

    def power_on(self):
        if not self.present:
            return None
        self.powered = True
        self.selected = True
        self.verified = False
        self.pending = b""
        self.offset = 0
        return ATR

    def power_off(self):
        self.powered = False
        self.selected = False
        self.verified = False
        self.pending = b""
        self.offset = 0

    def public_key(self):
        return self.key.public_key

    def transceive_apdu(self, apdu):
        apdu = bytes(apdu)
        self.apdus_seen.append(apdu)
        if len(apdu) < 4:
            return SW_WRONG_LENGTH
        cla, ins, p1, p2 = apdu[0], apdu[1], apdu[2], apdu[3]
        if cla == CLA_ISO and ins == INS_GET_RESPONSE:
            return self._emit_chunk()
        data, error = self._apdu_data(apdu)
        if error is not None:
            return error
        if ins == INS_SELECT and cla == CLA_ISO:
            return self._select(data)
        if not self.selected:
            return SW_CONDITIONS
        if cla == CLA_ISO and ins == INS_VERIFY:
            return self._verify(data)
        if cla == CLA_TOKEN and ins == INS_GET_STATUS:
            return self._status()
        if cla == CLA_TOKEN and ins == INS_GET_TOKEN:
            return self._get_token(data)
        if cla not in (CLA_ISO, CLA_TOKEN):
            return SW_CLA_NOT_SUPPORTED
        return SW_INS_NOT_SUPPORTED

    def _apdu_data(self, apdu):
        rest = apdu[4:]
        if not rest:
            return b"", None
        if len(rest) == 1:
            return b"", None
        lc = rest[0]
        if lc == 0:
            return b"", SW_WRONG_LENGTH
        if len(rest) == 1 + lc:
            return bytes(rest[1:]), None
        if len(rest) == 2 + lc:
            return bytes(rest[1:1 + lc]), None
        return b"", SW_WRONG_LENGTH

    def _select(self, data):
        if bytes(data) != AID:
            self.selected = False
            return SW_NOT_FOUND
        self.selected = True
        info = AID + bytes([1, self.tries]) + struct.pack(">H", HSS_LMS_SIG_LEN)
        return info + SW_OK

    def _verify(self, data):
        if self.blocked:
            return SW_BLOCKED
        if len(data) != PIN_LEN:
            return SW_WRONG_LENGTH
        if hmac.compare_digest(bytes(data), self.pin):
            self.verified = True
            self.tries = PIN_TRIES_MAX
            return SW_OK
        self.verified = False
        self.tries -= 1
        if self.tries <= 0:
            self.tries = 0
            self.blocked = True
            return bytes([0x63, 0xC0])
        return bytes([0x63, 0xC0 + self.tries])

    def _status(self):
        flags = bytes([1 if self.selected else 0, 1 if self.verified else 0, self.tries, 1 if self.blocked else 0])
        body = b"G255" + flags + struct.pack(">IHH", self.key.next_q, HSS_LMS_SIG_LEN, LEAF_COUNT - self.key.next_q)
        return body + SW_OK

    def _get_token(self, data):
        if len(data) != 36:
            return SW_WRONG_LENGTH
        op_cmd = bytes(data[:4])
        challenge = bytes(data[4:36])
        try:
            signature = self.key.sign(op_auth_message(challenge, op_cmd))
        except TokenError:
            return SW_CONDITIONS
        self.pending = self.pin + signature
        self.offset = 0
        return self._emit_chunk()

    def _emit_chunk(self):
        if self.offset >= len(self.pending):
            return SW_CONDITIONS
        take = min(self.chunk, len(self.pending) - self.offset)
        piece = self.pending[self.offset:self.offset + take]
        self.offset += take
        left = len(self.pending) - self.offset
        if left <= 0:
            return piece + SW_OK
        if left > 255:
            return piece + bytes([0x61, 0x00])
        return piece + bytes([0x61, left])


class TokenReaderAdapter:
    def __init__(self, card=None):
        self.card = OperatorTokenCard() if card is None else card

    def tok_present(self):
        return self.card.present

    def pull(self):
        self.card.pull()

    def insert(self):
        self.card.insert()

    def presence_frame(self):
        if not self.card.present:
            return reader_frame(ST_NO_CARD, b"")
        return reader_frame(ST_OK, b"\x01")

    def power_on(self):
        atr = self.card.power_on()
        if atr is None:
            return reader_frame(ST_NO_CARD, b"")
        return reader_frame(ST_OK, atr)

    def transceive(self, apdu):
        if not self.card.present or not self.card.powered:
            return reader_frame(ST_NO_CARD, b"")
        return reader_frame(ST_OK, self.card.transceive_apdu(apdu))
