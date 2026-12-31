import hashlib
import struct
import sys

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
CLA_ISO = 0x00
INS_GET_RESPONSE = 0xC0
SW_OK = 0x9000
SW_MORE = 0x61
PIN_LEN = 8
HSS_LMS_SIG_LEN = 2512
LMS_H = {5: 5, 6: 10, 7: 15, 8: 20, 9: 25}
LMS_P = {1: 265, 2: 133, 3: 67, 4: 34}
MAX_RESPONSE_BYTES = 4096
MAX_CHAIN_FRAMES = 16
FRAME_DATA_MAX = SLCR_MAX_PAYLOAD - 2
CARD_PULL_ABORT = "card-pull abort: tok_present=0, SPI transaction aborted, partial signature buffer zeroed"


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


def lms_ots_p(ots_type):
    if ots_type not in LMS_P:
        raise BridgeError("unsupported LM-OTS type")
    return LMS_P[ots_type]


def lms_tree_h(lms_type):
    if lms_type not in LMS_H:
        raise BridgeError("unsupported LMS type")
    return LMS_H[lms_type]


def lms_sig_len(lms_type, ots_type):
    return 44 + lms_ots_p(ots_type) * 32 + lms_tree_h(lms_type) * 32


def parse_hss_lms_signature(sig, expected_len=HSS_LMS_SIG_LEN):
    sig = bytes(sig)
    if len(sig) != expected_len:
        raise BridgeError("HSS/LMS signature length mismatch")
    if len(sig) < 8:
        raise BridgeError("truncated HSS/LMS blob")
    nspk = struct.unpack(">I", sig[0:4])[0]
    if nspk > 7:
        raise BridgeError("HSS Nspk out of range")
    levels = nspk + 1
    off = 4
    parsed = []
    for level in range(levels):
        if off + 12 > len(sig):
            raise BridgeError("truncated LMS signature header")
        q = struct.unpack(">I", sig[off:off + 4])[0]
        ots_type = struct.unpack(">I", sig[off + 4:off + 8])[0]
        if ots_type not in LMS_P:
            raise BridgeError("unsupported LM-OTS type")
        p = LMS_P[ots_type]
        y_off = off + 40
        type_off = y_off + p * 32
        if type_off + 4 > len(sig):
            raise BridgeError("truncated LM-OTS body")
        lms_type = struct.unpack(">I", sig[type_off:type_off + 4])[0]
        if lms_type not in LMS_H:
            raise BridgeError("unsupported LMS type")
        h = LMS_H[lms_type]
        if q >= (1 << h):
            raise BridgeError("LMS OTS index out of range")
        need = lms_sig_len(lms_type, ots_type)
        if off + need > len(sig):
            raise BridgeError("truncated LMS Merkle path")
        path_off = type_off + 4
        nodes = []
        for i in range(h):
            nodes.append(sig[path_off + i * 32:path_off + (i + 1) * 32])
        parsed.append({"q": q, "ots_type": ots_type, "lms_type": lms_type, "h": h, "p": p, "path": nodes})
        off += need
        if level < levels - 1:
            if off + 56 > len(sig):
                raise BridgeError("truncated HSS signed public key")
            off += 56
    if off != len(sig):
        raise BridgeError("HSS/LMS signature has trailing bytes")
    return {"nspk": nspk, "levels": parsed, "length": len(sig)}


def validate_signature_for_spi_reply(signature):
    return parse_hss_lms_signature(signature)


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


def get_response_apdu(le):
    if not 0 <= le <= FRAME_DATA_MAX:
        raise BridgeError("GET RESPONSE Le must fit one SLCR-1 frame")
    le_byte = 0x00 if le >= 256 else le
    return bytes([CLA_ISO, INS_GET_RESPONSE, 0x00, 0x00, le_byte])


def split_apdu_payload(payload):
    payload = bytes(payload)
    if len(payload) < 2:
        raise BridgeError("APDU response shorter than SW1 SW2")
    return payload[:-2], payload[-2], payload[-1]


def remaining_from_sw2(sw2):
    return 256 if sw2 == 0 else sw2


def zero_buffer(buf):
    if isinstance(buf, bytearray):
        for i in range(len(buf)):
            buf[i] = 0
        del buf[:]
    return bytearray()


def reader_frame(status, payload):
    return encode_frame(SLCR_START_READER, status, payload)


def host_xfer_frame(apdu):
    return encode_frame(SLCR_START_HOST, CMD_XFER, apdu)


class MockSmartCard:
    def __init__(self, pin, signature, chunk=FRAME_DATA_MAX, pull_at_frame=None, corrupt_at_frame=None, bad_sw=None, infinite_chain=False, expected_pin=None):
        pin = bytes(pin)
        signature = bytes(signature)
        if len(pin) != PIN_LEN:
            raise BridgeError("PIN must be 8 bytes")
        self.pin = pin
        self.signature = signature
        self.body = pin + signature
        self.chunk = chunk
        self.pull_at_frame = pull_at_frame
        self.corrupt_at_frame = corrupt_at_frame
        self.bad_sw = bad_sw
        self.infinite_chain = infinite_chain
        self.expected_pin = None if expected_pin is None else bytes(expected_pin)
        self.offset = 0
        self.frame_index = 0
        self.present = 1
        self.powered = False
        self.last_apdu = None
        self.apdus = []

    def tok_present(self):
        return self.present

    def pull(self):
        self.present = 0
        self.powered = False

    def insert(self):
        self.present = 1

    def power_on(self):
        if not self.present:
            return reader_frame(ST_NO_CARD, b"")
        self.powered = True
        return reader_frame(ST_OK, bytes.fromhex("3B00"))

    def presence_frame(self):
        if not self.present:
            return reader_frame(ST_NO_CARD, b"")
        return reader_frame(ST_OK, b"\x01")

    def _chunk_len(self, remaining):
        if remaining <= 0:
            return 0
        return remaining if remaining <= self.chunk else self.chunk

    def _status_word(self, remaining_after):
        if self.infinite_chain:
            return SW_MORE, 0x00
        if remaining_after <= 0:
            return 0x90, 0x00
        if remaining_after > 255:
            return SW_MORE, 0x00
        return SW_MORE, remaining_after

    def transceive(self, apdu):
        apdu = bytes(apdu)
        self.frame_index += 1
        self.last_apdu = apdu
        self.apdus.append(apdu)
        if self.pull_at_frame is not None and self.frame_index >= self.pull_at_frame:
            self.pull()
        if not self.present:
            return reader_frame(ST_NO_CARD, b"")
        if not self.powered:
            return reader_frame(ST_NO_CARD, b"")
        if self.expected_pin is not None and self.pin != self.expected_pin:
            payload = bytes([0x63, 0xC0])
            frame = reader_frame(ST_OK, payload)
            return self._maybe_corrupt(frame)
        if len(apdu) >= 4 and apdu[0] == CLA_ISO and apdu[1] == INS_GET_RESPONSE:
            return self._emit_chunk()
        if len(apdu) >= 4 and apdu[0] == CLA_TOKEN and apdu[1] == INS_GET_TOKEN:
            self.offset = 0
            return self._emit_chunk()
        return self._maybe_corrupt(reader_frame(ST_OK, bytes([0x6D, 0x00])))

    def _emit_chunk(self):
        remaining = len(self.body) - self.offset
        take = 1 if self.infinite_chain else self._chunk_len(remaining)
        if take <= 0:
            take = 1 if self.infinite_chain else 0
        chunk = self.body[self.offset:self.offset + take] if not self.infinite_chain else b"\x00"
        if not self.infinite_chain:
            self.offset += take
        left = 1 if self.infinite_chain else len(self.body) - self.offset
        sw1, sw2 = self._status_word(left)
        if self.bad_sw is not None and left <= 0:
            sw1, sw2 = self.bad_sw
        payload = chunk + bytes([sw1, sw2])
        return self._maybe_corrupt(reader_frame(ST_OK, payload))

    def _maybe_corrupt(self, frame):
        if self.corrupt_at_frame is not None and self.frame_index == self.corrupt_at_frame:
            bad = bytearray(frame)
            bad[-1] ^= 0x01
            return bytes(bad)
        return frame


class PcscReaderAdapter:
    def __init__(self, connection):
        self.connection = connection
        self.powered = True

    def tok_present(self):
        try:
            atr = self.connection.getATR()
        except Exception:
            return 0
        return 1 if atr else 0

    def presence_frame(self):
        if not self.tok_present():
            return reader_frame(ST_NO_CARD, b"")
        return reader_frame(ST_OK, b"\x01")

    def power_on(self):
        try:
            self.connection.connect()
            atr = self.connection.getATR()
        except Exception:
            return reader_frame(ST_NO_CARD, b"")
        self.powered = True
        return reader_frame(ST_OK, bytes(atr) if atr else bytes.fromhex("3B00"))

    def transceive(self, apdu):
        if not self.tok_present():
            return reader_frame(ST_NO_CARD, b"")
        try:
            data, sw1, sw2 = self.connection.transmit(list(bytes(apdu)))
        except Exception:
            return reader_frame(ST_NO_CARD, b"")
        payload = bytes(data) + bytes([sw1 & 0xFF, sw2 & 0xFF])
        if len(payload) > SLCR_MAX_PAYLOAD:
            raise BridgeError("PC/SC response above SLCR-1 frame limit")
        return reader_frame(ST_OK, payload)


def open_pcsc_reader(index=0):
    try:
        from smartcard.System import readers
    except ImportError:
        return None
    found = readers()
    if not found or index >= len(found):
        return None
    reader = found[index]
    connection = reader.createConnection()
    adapter = PcscReaderAdapter(connection)
    adapter.power_on()
    return adapter


def select_reader(mock):
    live = open_pcsc_reader()
    if live is not None and live.tok_present():
        return live
    return mock


class ChainedCardSpiBridge:
    def __init__(self, salt, expected_pin=None, expected_binding=None, require_lms_structure=False):
        if len(salt) != 16:
            raise BridgeError("salt must be 16 bytes")
        self.salt = bytes(salt)
        self.expected_pin = None if expected_pin is None else bytes(expected_pin)
        self.expected_binding = None if expected_binding is None else bytes(expected_binding)
        self.require_lms_structure = bool(require_lms_structure)
        self.tok_present = 0
        self.powered = False
        self.sessions = 0
        self.hot_pulls = 0
        self.last_binding = None
        self.partial = bytearray()
        self.frames = []
        self.spi_aborted = False
        self.wiped = False

    def host_frame(self, cmd, payload=b""):
        return encode_frame(SLCR_START_HOST, cmd, payload)

    def reader_reply(self, raw):
        return decode_frame(raw, SLCR_START_READER)

    def observe_presence(self, reader_frame_bytes):
        status, payload = self.reader_reply(reader_frame_bytes)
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
        self.partial = zero_buffer(self.partial)
        self.wiped = True

    def power_on(self, reader_frame_bytes):
        status, payload = self.reader_reply(reader_frame_bytes)
        if status != ST_OK:
            self.remove_card()
            raise BridgeError("card power-on failed")
        self.powered = True
        self.tok_present = 1
        return payload

    def abort_card_pull(self):
        self.spi_aborted = True
        self.partial = zero_buffer(self.partial)
        self.wiped = True
        self.remove_card()
        raise BridgeError(CARD_PULL_ABORT)

    def require_present(self, reader):
        if hasattr(reader, "tok_present") and reader.tok_present() == 0:
            self.abort_card_pull()
        if hasattr(reader, "presence_frame"):
            if self.observe_presence(reader.presence_frame()) == 0:
                self.abort_card_pull()
        if not self.tok_present:
            self.abort_card_pull()

    def xfer(self, reader, apdu):
        self.require_present(reader)
        raw = reader.transceive(apdu)
        try:
            status, payload = self.reader_reply(raw)
        except BridgeError:
            self.partial = zero_buffer(self.partial)
            raise
        if status == ST_NO_CARD:
            self.abort_card_pull()
        if hasattr(reader, "tok_present") and reader.tok_present() == 0:
            self.abort_card_pull()
        if status == ST_BAD_CRC:
            self.partial = zero_buffer(self.partial)
            raise BridgeError("bad SLCR-1 CRC")
        if status != ST_OK:
            self.partial = zero_buffer(self.partial)
            raise BridgeError("reader refused the APDU transfer")
        self.frames.append({"apdu": bytes(apdu), "payload": payload, "length": len(payload)})
        return payload

    def next_le(self, sw2, assembled):
        want = remaining_from_sw2(sw2)
        room = MAX_RESPONSE_BYTES - assembled
        if room <= 0:
            raise BridgeError("oversized payload rejected")
        if want > room:
            want = room
        if want > FRAME_DATA_MAX:
            want = FRAME_DATA_MAX
        return want

    def assemble_response(self, reader, first_apdu):
        self.partial = bytearray()
        self.frames = []
        self.spi_aborted = False
        self.wiped = False
        payload = self.xfer(reader, first_apdu)
        data, sw1, sw2 = split_apdu_payload(payload)
        if len(data) > MAX_RESPONSE_BYTES:
            self.partial = zero_buffer(self.partial)
            raise BridgeError("oversized payload rejected")
        self.partial.extend(data)
        frames_seen = 1
        while sw1 == SW_MORE:
            if frames_seen >= MAX_CHAIN_FRAMES:
                self.partial = zero_buffer(self.partial)
                raise BridgeError("max-chain-limit exceeded")
            if len(self.partial) >= MAX_RESPONSE_BYTES:
                self.partial = zero_buffer(self.partial)
                raise BridgeError("oversized payload rejected")
            le = self.next_le(sw2, len(self.partial))
            payload = self.xfer(reader, get_response_apdu(le))
            data, sw1, sw2 = split_apdu_payload(payload)
            if len(self.partial) + len(data) > MAX_RESPONSE_BYTES:
                self.partial = zero_buffer(self.partial)
                raise BridgeError("oversized payload rejected")
            if not data and sw1 == SW_MORE:
                self.partial = zero_buffer(self.partial)
                raise BridgeError("empty 0x61 chain frame rejected")
            self.partial.extend(data)
            frames_seen += 1
        if (sw1 << 8 | sw2) != SW_OK:
            self.partial = zero_buffer(self.partial)
            raise BridgeError("card refused the challenge-response APDU")
        if frames_seen > MAX_CHAIN_FRAMES:
            self.partial = zero_buffer(self.partial)
            raise BridgeError("max-chain-limit exceeded")
        body = bytes(self.partial)
        self.partial = zero_buffer(self.partial)
        return body

    def bind_pin(self, pin):
        pin = bytes(pin)
        if len(pin) != PIN_LEN:
            raise BridgeError("card response lacks PIN or signature")
        binding = pin_binding(self.salt, pin)
        if self.expected_pin is not None and pin != self.expected_pin:
            raise BridgeError("wrong PIN refused")
        if self.expected_binding is not None and binding != self.expected_binding:
            raise BridgeError("wrong PIN refused")
        self.last_binding = binding
        return binding

    def spi_exchange(self, request, reader):
        if not self.tok_present:
            raise BridgeError("tok_present=0: operator card absent, session aborted with result 6")
        self.require_present(reader)
        op_cmd, challenge = parse_spi_request(request)
        body = self.assemble_response(reader, token_apdu(op_cmd, challenge))
        if len(body) < PIN_LEN + 1:
            raise BridgeError("card response lacks PIN or signature")
        pin, signature = body[:PIN_LEN], body[PIN_LEN:]
        if not signature:
            raise BridgeError("card response lacks PIN or signature")
        if len(signature) > MAX_RESPONSE_BYTES:
            raise BridgeError("oversized payload rejected")
        binding = self.bind_pin(pin)
        if self.require_lms_structure:
            try:
                validate_signature_for_spi_reply(signature)
            except BridgeError as exc:
                self.partial = zero_buffer(self.partial)
                raise BridgeError("HSS/LMS structural check failed before SPI reply assembly: " + str(exc))
        self.sessions += 1
        reply = build_spi_reply(pin, signature)
        return {
            "request_len": SPI_REQUEST_LEN,
            "reply_prefix_len": SPI_REQUEST_LEN,
            "op_cmd": op_cmd,
            "challenge": challenge,
            "apdu": token_apdu(op_cmd, challenge),
            "spi_reply": reply,
            "tok_present": self.tok_present,
            "pin_binding": binding,
            "signature": signature,
            "pin": pin,
            "frames": list(self.frames),
            "frame_count": len(self.frames),
            "sw": SW_OK,
        }

    def spi_exchange_frames(self, request, card_reader_frame):
        class Once:
            def __init__(self, frame):
                self.frame = frame
                self.used = False

            def tok_present(self):
                return 1

            def transceive(self, apdu):
                if self.used:
                    raise BridgeError("single-frame adapter cannot chain")
                self.used = True
                return self.frame

        return self.spi_exchange(request, Once(card_reader_frame))

    def spi_wire_bytes(self, exchange):
        return bytes(SPI_REQUEST_LEN) + exchange["spi_reply"]


def demo_signature(length):
    return bytes((i * 17 + 31) & 0xFF for i in range(length))


def run_demo(sig_len=HSS_LMS_SIG_LEN):
    salt = hashlib.sha256(b"G255-ISO7816-demo-salt").digest()[:16]
    pin = b"20261213"
    signature = demo_signature(sig_len)
    card = MockSmartCard(pin, signature, expected_pin=pin)
    card.power_on()
    bridge = ChainedCardSpiBridge(salt, expected_pin=pin, expected_binding=pin_binding(salt, pin))
    bridge.observe_presence(card.presence_frame())
    bridge.power_on(card.power_on())
    request = build_spi_request((5).to_bytes(4, "big"), hashlib.sha256(b"iso7816-demo").digest())
    exchange = bridge.spi_exchange(request, card)
    parsed = parse_spi_reply(exchange["spi_reply"])
    if parsed["signature"] != signature:
        raise BridgeError("demo signature mismatch")
    print("ISO 7816-4 chained bridge demo")
    print("signature bytes: " + str(len(signature)))
    print("SLCR-1 frames: " + str(exchange["frame_count"]))
    print("PIN binding: " + exchange["pin_binding"].hex())
    print("tok_present: " + str(exchange["tok_present"]))
    print("SW: 0x9000")
    print("PASS")
    return 0


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("-h", "--help"):
        print("Usage: slcr1_iso7816_chained_bridge.py [--bytes N]")
        print("Runs a mock ISO 7816-4 response-chaining SPI exchange.")
        return 0
    sig_len = HSS_LMS_SIG_LEN
    if args:
        if len(args) == 2 and args[0] == "--bytes":
            sig_len = int(args[1])
        else:
            print("Usage: slcr1_iso7816_chained_bridge.py [--bytes N]")
            return 2
    try:
        return run_demo(sig_len)
    except BridgeError as error:
        print(str(error))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
