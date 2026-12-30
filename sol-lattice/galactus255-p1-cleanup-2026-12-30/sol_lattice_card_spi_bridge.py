import hashlib
import struct

PIN_HASH_DOMAIN = b"G255/PIN/v1\x00"
SLCR_START_HOST = 0xA5
SLCR_START_READER = 0x5A
SLCR_MAX_PAYLOAD = 0x0200
CMD_PING = 0x01
CMD_POWER_ON = 0x02
CMD_POWER_OFF = 0x03
CMD_XFER = 0x04
CMD_PRESENCE = 0x06
ST_OK = 0x00
ST_BAD_CRC = 0x01
ST_NO_CARD = 0x02
SPI_REQUEST_LEN = 37
SPI_REQUEST_BYTE = 0xA5
SPI_STATUS_BYTE = 0x5A
INS_GET_TOKEN = 0xC0
CLA_TOKEN = 0x80


class BridgeError(Exception):
    pass


def crc16(data, init=0xFFFF):
    crc = init
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def encode_frame(start, code, payload=b""):
    payload = bytes(payload)
    if len(payload) > SLCR_MAX_PAYLOAD:
        raise BridgeError("payload above SLCR-1 frame limit")
    body = bytes([code]) + struct.pack(">H", len(payload)) + payload
    return bytes([start]) + body + struct.pack(">H", crc16(body))


def decode_frame(raw, start):
    raw = bytes(raw)
    if len(raw) < 6 or raw[0] != start:
        raise BridgeError("bad SLCR-1 frame start")
    ln = struct.unpack(">H", raw[2:4])[0]
    if ln > SLCR_MAX_PAYLOAD or len(raw) != 6 + ln:
        raise BridgeError("SLCR-1 frame length mismatch")
    body = raw[1:4 + ln]
    if struct.unpack(">H", raw[4 + ln:])[0] != crc16(body):
        raise BridgeError("bad SLCR-1 CRC")
    return raw[1], raw[4:4 + ln]


def pin_binding(salt, pin):
    if len(salt) != 16 or len(pin) != 8:
        raise BridgeError("PIN binding needs a 16-byte salt and an 8-byte PIN")
    return hashlib.sha256(PIN_HASH_DOMAIN + bytes(salt) + bytes(pin)).digest()


def parse_spi_request(req):
    req = bytes(req)
    if len(req) != SPI_REQUEST_LEN or req[0] != SPI_REQUEST_BYTE:
        raise BridgeError("SPI request must be 0xA5 followed by op_cmd[4] and challenge[32]")
    return req[1:5], req[5:37]


def build_spi_request(op_cmd, challenge):
    op_cmd = bytes(op_cmd)
    challenge = bytes(challenge)
    if len(op_cmd) != 4 or len(challenge) != 32:
        raise BridgeError("op_cmd must be 4 bytes and challenge 32 bytes")
    return bytes([SPI_REQUEST_BYTE]) + op_cmd + challenge


def build_spi_reply(pin, signature):
    pin = bytes(pin)
    signature = bytes(signature)
    if len(pin) != 8:
        raise BridgeError("PIN must be 8 bytes")
    if len(signature) > 0xFFFF:
        raise BridgeError("signature too long")
    return bytes([SPI_STATUS_BYTE]) + pin + struct.pack(">H", len(signature)) + signature


def parse_spi_reply(reply):
    reply = bytes(reply)
    if len(reply) < 11 or reply[0] != SPI_STATUS_BYTE:
        raise BridgeError("SPI reply must start with 0x5A")
    siglen = struct.unpack(">H", reply[9:11])[0]
    if len(reply) != 11 + siglen:
        raise BridgeError("SPI reply signature length mismatch")
    return {"status": reply[0], "pin": reply[1:9], "siglen": siglen, "signature": reply[11:]}


def token_apdu(op_cmd, challenge):
    data = bytes(op_cmd) + bytes(challenge)
    return bytes([CLA_TOKEN, INS_GET_TOKEN, 0x00, 0x00, len(data)]) + data + bytes([0x00])


class CardSpiBridge:
    def __init__(self, salt):
        if len(salt) != 16:
            raise BridgeError("salt must be 16 bytes")
        self.salt = bytes(salt)
        self.tok_present = 0
        self.powered = False
        self.sessions = 0
        self.hot_pulls = 0
        self.last_binding = None

    def host_frame(self, cmd, payload=b""):
        return encode_frame(SLCR_START_HOST, cmd, payload)

    def reader_reply(self, raw):
        status, payload = decode_frame(raw, SLCR_START_READER)
        return status, payload

    def observe_presence(self, reader_frame):
        status, payload = self.reader_reply(reader_frame)
        if status == ST_NO_CARD or (payload[:1] == b"\x00" and len(payload) == 1) or status != ST_OK:
            self.remove_card()
            return 0
        present = payload == b"\x01"
        if not present:
            self.remove_card()
        else:
            self.tok_present = 1
        return self.tok_present

    def remove_card(self):
        if self.tok_present:
            self.hot_pulls += 1
        self.tok_present = 0
        self.powered = False
        self.last_binding = None

    def power_on(self, reader_frame):
        status, payload = self.reader_reply(reader_frame)
        if status != ST_OK:
            self.remove_card()
            raise BridgeError("card power-on failed")
        self.powered = True
        self.tok_present = 1
        return payload

    def spi_exchange(self, request, card_reader_frame):
        if not self.tok_present:
            raise BridgeError("tok_present=0: operator card absent, session aborted with result 6")
        op_cmd, challenge = parse_spi_request(request)
        status, payload = self.reader_reply(card_reader_frame)
        if status == ST_NO_CARD:
            self.remove_card()
            raise BridgeError("card removed during SPI exchange: tok_present=0, result 6")
        if status != ST_OK or len(payload) < 10 or payload[-2:] != b"\x90\x00":
            raise BridgeError("card refused the challenge-response APDU")
        body = payload[:-2]
        pin, signature = body[:8], body[8:]
        if len(pin) != 8 or not signature:
            raise BridgeError("card response lacks PIN or signature")
        self.sessions += 1
        self.last_binding = pin_binding(self.salt, pin)
        reply = build_spi_reply(pin, signature)
        return {"request_len": SPI_REQUEST_LEN, "reply_prefix_len": SPI_REQUEST_LEN, "op_cmd": op_cmd, "challenge": challenge, "apdu": token_apdu(op_cmd, challenge), "spi_reply": reply, "tok_present": self.tok_present, "pin_binding": self.last_binding}

    def spi_wire_bytes(self, exchange):
        return bytes(SPI_REQUEST_LEN) + exchange["spi_reply"]
