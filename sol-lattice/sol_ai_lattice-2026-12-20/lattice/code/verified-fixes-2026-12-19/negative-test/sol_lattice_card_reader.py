"""
SOL LATTICE - smart-card reader toolkit (EHVB-54, 2026-12-14).

Read-only host software for a custom or commercial smart-card reader. It talks to
contact cards (ISO/IEC 7816) and contactless cards (ISO/IEC 14443 ISO-DEP) at the
APDU level, parses the ATR, handles T=0 61xx / 6Cxx procedure status words,
selects applications by AID, enumerates known applets (PIV, DoD CAC legacy,
GlobalPlatform, EMV) and reads public PIV data objects.

Transports
  PcscTransport    any PC/SC reader (needs pyscard)
  SerialTransport  the custom reader over UART or USB-serial (needs pyserial),
                   speaking the SLCR-1 framed protocol documented in FRAME_SPEC
  SimulatedCard    in-memory card for tests, no hardware
  LoopbackReader   reference reader-side implementation of SLCR-1 around any
                   Transport, usable as a firmware test double

Read-only by design
  Only SELECT, READ BINARY, READ RECORD, GET DATA and GET RESPONSE leave this
  program. VERIFY is allowed with no data (retry-counter query) and with a PIN only
  through PinGuard: one attempt, explicit PIN, retry counter checked first, stop on
  any 63Cx. No writes, no key operations, no PUK, no brute force.

This code reads cards you own. Copying, cloning or altering a government ID is a
crime (18 U.S.C. 701 and 499). Nothing here creates or emulates a credential.
"""
from __future__ import annotations

import argparse
import contextlib
import dataclasses
import getpass
import hashlib
import json
import os
import struct
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
GRID = os.environ.get("SOL_LATTICE_GRID", os.path.join(HERE, "grid"))
for _p in (HERE, GRID):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

VERSION = "sol-lattice-card-reader/v1"
LEDGER_KIND = "CARD_READ_ATTESTED"
DOM_CARD_READ = b"SOL-LATTICE/CARD-READ/v1\x00"
MLDSA_CTX_CARD = b"SOL-LATTICE/CARD-READ/v1"
MAX_SHORT = 256
DEFAULT_MIN_RETRIES = 3
PIN_FLOOR = 2


class CardError(Exception):
    pass


class AtrError(CardError):
    pass


class TlvError(CardError):
    pass


class TransportError(CardError):
    pass


class ReadOnlyViolation(CardError):
    pass


class PinError(CardError):
    pass


class PinRefused(PinError):
    pass


class PinWarning(PinError):
    def __init__(self, message, retries=None):
        super().__init__(message)
        self.retries = retries


def hexs(data: bytes) -> str:
    return bytes(data).hex().upper()


def unhex(text: str) -> bytes:
    return bytes.fromhex("".join(text.split()))


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


@dataclasses.dataclass(frozen=True)
class Tlv:
    tag: int
    value: bytes

    @property
    def tag_bytes(self) -> bytes:
        return tag_to_bytes(self.tag)


def tag_to_bytes(tag: int) -> bytes:
    if tag < 0:
        raise TlvError("negative tag")
    out = tag.to_bytes(max(1, (tag.bit_length() + 7) // 8), "big")
    return out


def encode_length(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    if n < 0x100:
        return bytes([0x81, n])
    if n < 0x10000:
        return bytes([0x82]) + n.to_bytes(2, "big")
    if n < 0x1000000:
        return bytes([0x83]) + n.to_bytes(3, "big")
    raise TlvError("length too large")


def _own_build_tlv(tag: int, value: bytes) -> bytes:
    return tag_to_bytes(tag) + encode_length(len(value)) + bytes(value)


def _own_parse_tlv(data: bytes) -> list:
    data = bytes(data)
    out = []
    i = 0
    n = len(data)
    while i < n:
        if data[i] in (0x00, 0xFF):
            i += 1
            continue
        start = i
        first = data[i]
        i += 1
        if first & 0x1F == 0x1F:
            while True:
                if i >= n:
                    raise TlvError("truncated tag")
                b = data[i]
                i += 1
                if not b & 0x80:
                    break
        tag = int.from_bytes(data[start:i], "big")
        if i >= n:
            raise TlvError("missing length")
        ln = data[i]
        i += 1
        if ln & 0x80:
            cnt = ln & 0x7F
            if cnt == 0 or cnt > 3:
                raise TlvError("unsupported length form")
            if i + cnt > n:
                raise TlvError("truncated length")
            ln = int.from_bytes(data[i:i + cnt], "big")
            i += cnt
        if i + ln > n:
            raise TlvError("value overruns buffer for tag %X" % tag)
        out.append(Tlv(tag, data[i:i + ln]))
        i += ln
    return out


def _norm_items(res):
    items = res.items() if isinstance(res, dict) else res
    out = []
    for item in items:
        if hasattr(item, "tag") and hasattr(item, "value"):
            t, v = item.tag, item.value
        else:
            t, v = item[0], item[1]
        if isinstance(t, str):
            t = int(t, 16)
        elif isinstance(t, (bytes, bytearray)):
            t = int.from_bytes(t, "big")
        out.append(Tlv(int(t), bytes(v)))
    return out


def _resolve_emv_tlv():
    """Reuse the TLV decoder of sol_lattice_emv_bind when it is importable and agrees on a probe vector."""
    try:
        import sol_lattice_emv_bind as E
    except Exception:
        return None
    probe = bytes.fromhex("5A0212349F3601AA")
    want = [Tlv(0x5A, bytes.fromhex("1234")), Tlv(0x9F36, b"\xaa")]
    for name, kwargs in (("decode", {"recurse": False}), ("parse_tlv", {}), ("tlv_parse", {}), ("ber_tlv_parse", {})):
        fn = getattr(E, name, None)
        if not callable(fn):
            continue
        try:
            if _norm_items(fn(probe, **kwargs)) != want:
                continue
        except Exception:
            continue

        def parse(data, _fn=fn, _kw=kwargs):
            return _norm_items(_fn(bytes(data), **_kw))

        return parse
    return None


_EMV_PARSE = None if os.environ.get("SOL_CARD_TLV") == "own" else _resolve_emv_tlv()
TLV_SOURCE = "sol_lattice_emv_bind" if _EMV_PARSE else "builtin"


def parse_tlv(data: bytes) -> list:
    """Parse flat BER-TLV into Tlv items. Handles multi-byte tags, 81/82/83 lengths and 00/FF padding. Uses the EMV binding helpers when present."""
    if _EMV_PARSE is not None:
        try:
            return _EMV_PARSE(data)
        except Exception:
            pass
    return _own_parse_tlv(data)


def build_tlv(tag: int, value: bytes) -> bytes:
    return _own_build_tlv(tag, value)


def tlv_find(data: bytes, *path: int):
    """Walk a path of tags, descending into each value, and return the matching Tlv or None."""
    cur = bytes(data)
    found = None
    for tag in path:
        found = None
        for t in parse_tlv(cur):
            if t.tag == tag:
                found = t
                break
        if found is None:
            return None
        cur = found.value
    return found


def compact_tlv(data: bytes) -> list:
    out = []
    i = 0
    while i < len(data):
        tag = data[i] >> 4
        ln = data[i] & 0x0F
        i += 1
        if i + ln > len(data):
            break
        out.append((tag, bytes(data[i:i + ln])))
        i += ln
    return out


FI_TABLE = {0: 372, 1: 372, 2: 558, 3: 744, 4: 1116, 5: 1488, 6: 1860, 9: 512, 10: 768, 11: 1024, 12: 1536, 13: 2048}
FMAX_TABLE = {0: 4.0, 1: 5.0, 2: 6.0, 3: 8.0, 4: 12.0, 5: 16.0, 6: 20.0, 9: 5.0, 10: 7.5, 11: 10.0, 12: 15.0, 13: 20.0}
DI_TABLE = {1: 1, 2: 2, 3: 4, 4: 8, 5: 16, 6: 32, 7: 64, 8: 12, 9: 20}
CLOCK_STOP = {0: "not supported", 1: "state L", 2: "state H", 3: "no preference"}


@dataclasses.dataclass
class Atr:
    raw: bytes
    convention: str
    t0: int
    k: int
    interface: dict
    protocols: list
    historical: bytes
    tck: int | None
    tck_ok: bool | None
    fi: int | None
    di: int | None
    fmax_mhz: float | None
    cycles_per_etu: float | None
    guard_time: int
    specific_mode: bool
    specific_protocol: int | None
    wi: int | None
    ifsc: int | None
    bwi: int | None
    cwi: int | None
    error_detection: str | None
    voltage_classes: list
    clock_stop: str | None
    contactless_pseudo: bool
    hist_category: int | None
    hist_tlv: list
    warnings: list

    def summary(self) -> dict:
        return {
            "atr": hexs(self.raw),
            "convention": self.convention,
            "protocols": ["T=%d" % p for p in self.protocols],
            "fi": self.fi,
            "di": self.di,
            "fmax_mhz": self.fmax_mhz,
            "cycles_per_etu": self.cycles_per_etu,
            "guard_time": self.guard_time,
            "specific_mode": self.specific_mode,
            "ifsc": self.ifsc,
            "bwi": self.bwi,
            "cwi": self.cwi,
            "error_detection": self.error_detection,
            "voltage_classes": self.voltage_classes,
            "clock_stop": self.clock_stop,
            "historical": hexs(self.historical),
            "historical_ascii": "".join(chr(b) if 32 <= b < 127 else "." for b in self.historical),
            "tck": None if self.tck is None else "%02X" % self.tck,
            "tck_ok": self.tck_ok,
            "contactless_pseudo_atr": self.contactless_pseudo,
            "warnings": self.warnings,
        }


def parse_atr(raw: bytes) -> Atr:
    """Decode an Answer To Reset per ISO/IEC 7816-3: TS, T0, TAi/TBi/TCi/TDi, protocols, historical bytes, TCK, Fi/Di, IFSC, BWI/CWI and voltage classes."""
    raw = bytes(raw)
    if len(raw) < 2 or len(raw) > 33:
        raise AtrError("ATR length %d outside 2..33" % len(raw))
    ts = raw[0]
    if ts == 0x3B:
        convention = "direct"
    elif ts == 0x3F:
        convention = "inverse"
    else:
        raise AtrError("bad TS byte %02X" % ts)
    t0 = raw[1]
    k = t0 & 0x0F
    y = t0 >> 4
    i = 2
    level = 1
    interface = {}
    protocols = []
    prev_proto = None
    warnings = []
    while True:
        entry = {}
        for bit, name in ((0x1, "TA"), (0x2, "TB"), (0x4, "TC"), (0x8, "TD")):
            if y & bit:
                if i >= len(raw):
                    raise AtrError("ATR truncated in interface bytes")
                entry[name] = raw[i]
                i += 1
        interface[level] = entry
        entry["_proto"] = prev_proto
        if "TD" in entry:
            y = entry["TD"] >> 4
            prev_proto = entry["TD"] & 0x0F
            protocols.append(prev_proto)
            level += 1
            if level > 8:
                raise AtrError("too many interface levels")
        else:
            break
    if not protocols:
        protocols = [0]
    if i + k > len(raw):
        raise AtrError("historical bytes overrun the ATR")
    historical = raw[i:i + k]
    i += k
    needs_tck = any(p != 0 for p in protocols)
    tck = None
    tck_ok = None
    if i < len(raw):
        tck = raw[i]
        i += 1
        x = 0
        for b in raw[1:]:
            x ^= b
        tck_ok = x == 0
        if i != len(raw):
            warnings.append("trailing bytes after TCK")
    elif needs_tck:
        warnings.append("TCK missing although a protocol other than T=0 is offered")
    if tck is not None and not needs_tck:
        warnings.append("TCK present although only T=0 is offered")
    if tck_ok is False:
        warnings.append("TCK checksum mismatch")
    lvl1 = interface.get(1, {})
    ta1 = lvl1.get("TA", 0x11)
    fi_code, di_code = ta1 >> 4, ta1 & 0x0F
    fi = FI_TABLE.get(fi_code)
    di = DI_TABLE.get(di_code)
    fmax = FMAX_TABLE.get(fi_code)
    cpe = (fi / di) if fi and di else None
    guard = lvl1.get("TC", 0)
    lvl2 = interface.get(2, {})
    specific = "TA" in lvl2
    spec_proto = (lvl2["TA"] & 0x0F) if specific else None
    wi = lvl2.get("TC", 10) if 0 in protocols else None
    ifsc = bwi = cwi = None
    edc = None
    classes = []
    clock_stop = None
    for lv in sorted(interface):
        if lv < 3:
            continue
        e = interface[lv]
        p = e["_proto"]
        if p == 1:
            if "TA" in e and ifsc is None:
                ifsc = e["TA"]
            if "TB" in e and bwi is None:
                bwi, cwi = e["TB"] >> 4, e["TB"] & 0x0F
            if "TC" in e and edc is None:
                edc = "CRC" if e["TC"] & 1 else "LRC"
        elif p == 15 and "TA" in e:
            ui = e["TA"] & 0x3F
            for bit, cls in ((0x01, "A 5V"), (0x02, "B 3V"), (0x04, "C 1.8V")):
                if ui & bit:
                    classes.append(cls)
            clock_stop = CLOCK_STOP.get(e["TA"] >> 6)
    if 1 in protocols:
        if ifsc is None:
            ifsc = 32
        if bwi is None:
            bwi, cwi = 4, 13
        if edc is None:
            edc = "LRC"
    pseudo = (t0 >> 4) == 8 and len(raw) >= 4 and raw[2] == 0x80 and raw[3] == 0x01
    cat = historical[0] if historical else None
    htlv = []
    if cat == 0x80:
        try:
            if not pseudo:
                raise TlvError("compact form")
            htlv = [("%X" % u.tag, hexs(u.value)) for u in _own_parse_tlv(historical[1:])]
        except TlvError:
            htlv = [("%X" % c, hexs(v)) for c, v in compact_tlv(historical[1:])]
    for lv in interface.values():
        lv.pop("_proto", None)
    return Atr(raw, convention, t0, k, interface, protocols, historical, tck, tck_ok, fi, di, fmax, cpe, guard,
               specific, spec_proto, wi, ifsc, bwi, cwi, edc, classes, clock_stop, pseudo, cat, htlv, warnings)


SW_TABLE = {
    0x9000: ("success", "ok"),
    0x6200: ("no information, warning", "warning"),
    0x6281: ("part of returned data may be corrupted", "warning"),
    0x6282: ("end of file reached before Le bytes", "warning"),
    0x6283: ("selected file deactivated", "warning"),
    0x6284: ("FCI not formatted correctly", "warning"),
    0x6300: ("authentication failed, no counter info", "warning"),
    0x6400: ("execution error, state unchanged", "error"),
    0x6581: ("memory failure", "error"),
    0x6700: ("wrong length", "error"),
    0x6800: ("class function not supported", "error"),
    0x6881: ("logical channel not supported", "error"),
    0x6882: ("secure messaging not supported", "error"),
    0x6900: ("command not allowed", "error"),
    0x6981: ("command incompatible with file structure", "error"),
    0x6982: ("security status not satisfied", "error"),
    0x6983: ("authentication method blocked", "error"),
    0x6984: ("referenced data invalidated", "error"),
    0x6985: ("conditions of use not satisfied", "error"),
    0x6986: ("command not allowed, no current EF", "error"),
    0x6987: ("expected secure messaging data objects missing", "error"),
    0x6988: ("secure messaging data objects incorrect", "error"),
    0x6A80: ("incorrect parameters in data field", "error"),
    0x6A81: ("function not supported", "error"),
    0x6A82: ("file or application not found", "error"),
    0x6A83: ("record not found", "error"),
    0x6A84: ("not enough memory space", "error"),
    0x6A86: ("incorrect P1 or P2", "error"),
    0x6A87: ("Lc inconsistent with P1 or P2", "error"),
    0x6A88: ("referenced data not found", "error"),
    0x6B00: ("wrong parameters P1 or P2", "error"),
    0x6D00: ("instruction not supported", "error"),
    0x6E00: ("class not supported", "error"),
    0x6F00: ("no precise diagnosis", "error"),
}


@dataclasses.dataclass(frozen=True)
class StatusWord:
    sw: int
    name: str
    category: str
    retries: int | None = None

    @property
    def ok(self) -> bool:
        return self.sw == 0x9000


def decode_sw(sw1: int, sw2: int) -> StatusWord:
    """Turn SW1 SW2 into a StatusWord with a name, a category (ok, warning, error, more, retry) and the retry count for 63Cx."""
    sw = (sw1 << 8) | sw2
    if sw in SW_TABLE:
        name, cat = SW_TABLE[sw]
        return StatusWord(sw, name, cat)
    if sw1 == 0x61:
        return StatusWord(sw, "%d more bytes available, use GET RESPONSE" % (sw2 or 256), "more")
    if sw1 == 0x6C:
        return StatusWord(sw, "wrong Le, resend with Le=%d" % (sw2 or 256), "retry")
    if sw1 == 0x63 and (sw2 & 0xF0) == 0xC0:
        return StatusWord(sw, "verification failed or pending, %d tries left" % (sw2 & 0x0F), "warning", sw2 & 0x0F)
    if sw1 == 0x62:
        return StatusWord(sw, "warning, state unchanged", "warning")
    if sw1 == 0x63:
        return StatusWord(sw, "warning, state changed", "warning")
    if sw1 == 0x67:
        return StatusWord(sw, "wrong length", "error")
    if sw1 == 0x68:
        return StatusWord(sw, "functions in CLA not supported", "error")
    if sw1 == 0x69:
        return StatusWord(sw, "command not allowed", "error")
    if sw1 == 0x6A:
        return StatusWord(sw, "wrong parameters", "error")
    if sw1 == 0x90 or sw1 == 0x91:
        return StatusWord(sw, "proprietary success", "ok" if sw1 == 0x90 else "warning")
    if sw1 in (0x64, 0x65, 0x66):
        return StatusWord(sw, "execution error", "error")
    return StatusWord(sw, "unknown status", "error")


@dataclasses.dataclass
class Response:
    data: bytes
    sw1: int
    sw2: int

    @property
    def sw(self) -> int:
        return (self.sw1 << 8) | self.sw2

    @property
    def ok(self) -> bool:
        return self.sw == 0x9000

    @property
    def status(self) -> StatusWord:
        return decode_sw(self.sw1, self.sw2)

    @classmethod
    def parse(cls, raw: bytes) -> "Response":
        raw = bytes(raw)
        if len(raw) < 2:
            raise CardError("response shorter than a status word")
        return cls(raw[:-2], raw[-2], raw[-1])


def build_apdu(cla: int, ins: int, p1: int, p2: int, data: bytes = b"", le: int | None = None) -> bytes:
    """Build a short-form command APDU (cases 1 to 4)."""
    data = bytes(data)
    if len(data) > 255:
        raise CardError("short APDU only: Lc above 255")
    out = bytes([cla, ins, p1, p2])
    if data:
        out += bytes([len(data)]) + data
    if le is not None:
        if not 0 <= le <= 256:
            raise CardError("Le out of range")
        out += bytes([le & 0xFF])
    return out


def with_le(apdu: bytes, le: int) -> bytes:
    """Return the same APDU with its Le byte set to le, used for the 6Cxx resend."""
    apdu = bytes(apdu)
    if len(apdu) == 4:
        return apdu + bytes([le])
    if len(apdu) == 5:
        return apdu[:4] + bytes([le])
    lc = apdu[4]
    if len(apdu) == 5 + lc:
        return apdu + bytes([le])
    return apdu[:5 + lc] + bytes([le])


def split_apdu(apdu: bytes):
    """Split an APDU into cla, ins, p1, p2, data and le."""
    apdu = bytes(apdu)
    if len(apdu) < 4:
        raise CardError("APDU shorter than header")
    cla, ins, p1, p2 = apdu[:4]
    rest = apdu[4:]
    if not rest:
        return cla, ins, p1, p2, b"", None
    if len(rest) == 1:
        return cla, ins, p1, p2, b"", rest[0]
    lc = rest[0]
    if len(rest) == 1 + lc:
        return cla, ins, p1, p2, rest[1:], None
    if len(rest) == 2 + lc:
        return cla, ins, p1, p2, rest[1:1 + lc], rest[1 + lc]
    raise CardError("APDU length does not match Lc")


class Transport:
    """Common interface: connect returns the ATR, transmit takes a command APDU and returns response data plus SW1 SW2."""
    name = "transport"

    def connect(self) -> bytes:
        raise NotImplementedError

    def transmit(self, apdu: bytes) -> bytes:
        raise NotImplementedError

    def close(self) -> None:
        return None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


class PcscTransport(Transport):
    """PC/SC reader through pyscard, selected by index or name fragment."""
    name = "pcsc"

    def __init__(self, reader: str | int | None = None):
        self.reader = reader
        self._conn = None

    @staticmethod
    def list_readers() -> list:
        try:
            from smartcard.System import readers
        except ImportError as e:
            raise TransportError("pyscard is not installed") from e
        return [str(r) for r in readers()]

    def connect(self) -> bytes:
        try:
            from smartcard.System import readers
        except ImportError as e:
            raise TransportError("pyscard is not installed") from e
        found = readers()
        if not found:
            raise TransportError("no PC/SC readers")
        pick = None
        if self.reader is None:
            pick = found[0]
        elif isinstance(self.reader, int):
            pick = found[self.reader]
        else:
            for r in found:
                if self.reader.lower() in str(r).lower():
                    pick = r
                    break
        if pick is None:
            raise TransportError("reader not found: %s" % self.reader)
        self._conn = pick.createConnection()
        self._conn.connect()
        return bytes(self._conn.getATR())

    def transmit(self, apdu: bytes) -> bytes:
        if self._conn is None:
            raise TransportError("not connected")
        data, sw1, sw2 = self._conn.transmit(list(apdu))
        return bytes(data) + bytes([sw1, sw2])

    def close(self) -> None:
        if self._conn is not None:
            with contextlib.suppress(Exception):
                self._conn.disconnect()
            self._conn = None


FRAME_SPEC = """SLCR-1 framed serial protocol (host <-> custom reader)
Link: UART 8N1, default 115200 baud, no flow control.
Host frame  : A5 | CMD(1) | LEN(2, big endian) | PAYLOAD | CRC16(2, big endian)
Reader frame: 5A | STATUS(1) | LEN(2, big endian) | PAYLOAD | CRC16(2, big endian)
CRC16 is CRC-16/CCITT-FALSE (poly 1021, init FFFF) over CMD or STATUS, LEN and PAYLOAD. Check value for 313233343536373839 is 29B1.
LEN is at most 0200. The reader answers every host frame with exactly one reader frame.
Commands
  01 PING       payload empty; reply payload 'SLCR' | version(1) | firmware text
  02 POWER_ON   payload voltage(1): 00 auto, 01 class A 5V, 02 class B 3V, 03 class C 1.8V; reply payload is the ATR
  03 POWER_OFF  payload empty; contacts are deactivated in the order I/O, CLK, RST, VCC
  04 XFER       payload is a command APDU (case 1 to 4, short); reply payload is the card response data plus SW1 SW2
  05 RESET      warm reset (RST low then high); reply payload is the ATR
  06 PRESENCE   payload empty; reply payload 01 card present, 00 absent
  07 INTERFACE  payload 00 contact, 01 contactless (13.56 MHz front end)
Status
  00 OK, 01 bad CRC, 02 no card, 03 ATR timeout, 04 card mute, 05 protocol or parity error,
  06 unknown command, 07 overcurrent, 08 voltage class unsupported, 09 bad length
Reader duties: T=0 procedure bytes and T=1 block handling (IFSD, WTX, chaining) stay in the reader. 61xx and 6Cxx are returned to the host untouched. PPS is the reader's choice; it should report the negotiated parameters in the firmware text of PING.
"""

SLCR_START_HOST = 0xA5
SLCR_START_READER = 0x5A
SLCR_MAX_PAYLOAD = 0x0200
CMD_PING, CMD_POWER_ON, CMD_POWER_OFF, CMD_XFER, CMD_RESET, CMD_PRESENCE, CMD_INTERFACE = 1, 2, 3, 4, 5, 6, 7
ST_OK, ST_BAD_CRC, ST_NO_CARD, ST_ATR_TIMEOUT, ST_MUTE, ST_PROTO, ST_BAD_CMD, ST_OVERCURRENT, ST_VOLTAGE, ST_BAD_LEN = range(10)
ST_NAMES = {0: "ok", 1: "bad crc", 2: "no card", 3: "atr timeout", 4: "card mute", 5: "protocol error",
            6: "unknown command", 7: "overcurrent", 8: "voltage class unsupported", 9: "bad length"}


def crc16(data: bytes, init: int = 0xFFFF) -> int:
    """CRC-16/CCITT-FALSE used by SLCR-1 frames."""
    crc = init
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def encode_frame(start: int, code: int, payload: bytes = b"") -> bytes:
    """Build one SLCR-1 frame: start byte, code, 16-bit length, payload, CRC."""
    payload = bytes(payload)
    if len(payload) > SLCR_MAX_PAYLOAD:
        raise TransportError("payload above frame limit")
    body = bytes([code]) + struct.pack(">H", len(payload)) + payload
    return bytes([start]) + body + struct.pack(">H", crc16(body))


def decode_frame(raw: bytes, start: int):
    """Validate and split one complete SLCR-1 frame."""
    raw = bytes(raw)
    if len(raw) < 6 or raw[0] != start:
        raise TransportError("bad frame start")
    ln = struct.unpack(">H", raw[2:4])[0]
    if ln > SLCR_MAX_PAYLOAD:
        raise TransportError("frame length above limit")
    if len(raw) != 6 + ln:
        raise TransportError("frame length mismatch")
    body = raw[1:4 + ln]
    if struct.unpack(">H", raw[4 + ln:])[0] != crc16(body):
        raise TransportError("bad crc")
    return raw[1], raw[4:4 + ln]


def _read_exact(link, n: int) -> bytes:
    buf = b""
    while len(buf) < n:
        chunk = link.read(n - len(buf))
        if not chunk:
            raise TransportError("link timeout")
        buf += chunk
    return buf


def read_frame(link, start: int):
    """Read exactly one SLCR-1 frame from a link object with read(n)."""
    head = _read_exact(link, 1)
    if head[0] != start:
        raise TransportError("bad frame start")
    hdr = _read_exact(link, 3)
    ln = struct.unpack(">H", hdr[1:3])[0]
    if ln > SLCR_MAX_PAYLOAD:
        raise TransportError("frame length above limit")
    rest = _read_exact(link, ln + 2)
    return decode_frame(head + hdr + rest, start)


class SerialTransport(Transport):
    """Custom reader over UART or USB serial using the SLCR-1 framed protocol in FRAME_SPEC. A prebuilt link object may be injected for tests."""
    name = "serial"

    def __init__(self, port: str | None = None, baud: int = 115200, timeout: float = 2.0, link=None,
                 voltage: int = 0, contactless: bool = False):
        self.port, self.baud, self.timeout = port, baud, timeout
        self.voltage, self.contactless = voltage, contactless
        self._link = link
        self._own = link is None
        self.firmware = ""

    def _call(self, cmd: int, payload: bytes = b"") -> bytes:
        if self._link is None:
            raise TransportError("not connected")
        self._link.write(encode_frame(SLCR_START_HOST, cmd, payload))
        status, data = read_frame(self._link, SLCR_START_READER)
        if status != ST_OK:
            raise TransportError("reader status %02X %s" % (status, ST_NAMES.get(status, "unknown")))
        return data

    def connect(self) -> bytes:
        if self._link is None:
            try:
                import serial
            except ImportError as e:
                raise TransportError("pyserial is not installed") from e
            if not self.port:
                raise TransportError("serial port required")
            self._link = serial.Serial(self.port, self.baud, timeout=self.timeout)
        hello = self._call(CMD_PING)
        if hello[:4] != b"SLCR":
            raise TransportError("device did not answer SLCR-1")
        self.firmware = hello[5:].decode("ascii", "replace")
        self._call(CMD_INTERFACE, bytes([1 if self.contactless else 0]))
        return self._call(CMD_POWER_ON, bytes([self.voltage]))

    def presence(self) -> bool:
        return self._call(CMD_PRESENCE)[:1] == b"\x01"

    def warm_reset(self) -> bytes:
        return self._call(CMD_RESET)

    def transmit(self, apdu: bytes) -> bytes:
        return self._call(CMD_XFER, bytes(apdu))

    def close(self) -> None:
        if self._link is not None:
            with contextlib.suppress(Exception):
                self._call(CMD_POWER_OFF)
            if self._own:
                with contextlib.suppress(Exception):
                    self._link.close()
            self._link = None


class LoopbackReader:
    """Reader-side reference implementation of SLCR-1 wrapped around any Transport. Acts as a firmware test double."""
    def __init__(self, card: Transport, firmware: str = "loopback 1.0"):
        self.card = card
        self.firmware = firmware
        self._out = bytearray()
        self.powered = False
        self.interface = 0

    def write(self, data: bytes) -> int:
        try:
            cmd, payload = decode_frame(data, SLCR_START_HOST)
        except TransportError as e:
            status = ST_BAD_CRC if "crc" in str(e) else ST_BAD_LEN
            self._out += encode_frame(SLCR_START_READER, status)
            return len(data)
        status, reply = self._handle(cmd, payload)
        self._out += encode_frame(SLCR_START_READER, status, reply)
        return len(data)

    def read(self, n: int) -> bytes:
        chunk = bytes(self._out[:n])
        del self._out[:n]
        return chunk

    def close(self) -> None:
        self.powered = False

    def _handle(self, cmd: int, payload: bytes):
        if cmd == CMD_PING:
            return ST_OK, b"SLCR" + bytes([1]) + self.firmware.encode("ascii")
        if cmd == CMD_INTERFACE:
            self.interface = payload[0] if payload else 0
            return ST_OK, b""
        if cmd in (CMD_POWER_ON, CMD_RESET):
            if cmd == CMD_POWER_ON and payload and payload[0] > 3:
                return ST_VOLTAGE, b""
            try:
                atr = self.card.connect()
            except CardError:
                return ST_NO_CARD, b""
            self.powered = True
            return ST_OK, atr
        if cmd == CMD_POWER_OFF:
            self.powered = False
            return ST_OK, b""
        if cmd == CMD_PRESENCE:
            return ST_OK, b"\x01"
        if cmd == CMD_XFER:
            if not self.powered:
                return ST_NO_CARD, b""
            try:
                return ST_OK, self.card.transmit(payload)
            except CardError:
                return ST_PROTO, b""
        return ST_BAD_CMD, b""


READ_ONLY_INS = {0xA4: "SELECT", 0xB0: "READ BINARY", 0xB2: "READ RECORD", 0xC0: "GET RESPONSE",
                 0xCA: "GET DATA", 0xCB: "GET DATA"}
INS_VERIFY = 0x20
PIN_KEY_REFS = (0x80, 0x00)


class Session:
    """Read-only card session. Enforces the instruction allow-list, resends on 6Cxx and follows 61xx with GET RESPONSE."""
    def __init__(self, transport: Transport, max_chain: int = 64):
        self.transport = transport
        self.max_chain = max_chain
        self.atr: Atr | None = None
        self.authenticated: set = set()
        self.trace: list = []
        self._pin_window = False

    def open(self) -> Atr:
        raw = self.transport.connect()
        self.atr = parse_atr(raw)
        return self.atr

    def close(self) -> None:
        self.transport.close()

    def __enter__(self):
        if self.atr is None:
            self.open()
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def _check(self, apdu: bytes) -> None:
        cla, ins, p1, p2, data, le = split_apdu(apdu)
        if ins in READ_ONLY_INS:
            return
        if ins == INS_VERIFY and p2 in PIN_KEY_REFS and p1 == 0x00:
            if not data:
                return
            if self._pin_window:
                return
        raise ReadOnlyViolation("INS %02X is not allowed in read-only mode" % ins)

    def _raw(self, apdu: bytes) -> Response:
        self._check(apdu)
        reply = self.transport.transmit(apdu)
        self.trace.append((hexs(apdu), hexs(reply)))
        return Response.parse(reply)

    def transmit(self, apdu: bytes) -> Response:
        apdu = bytes(apdu)
        r = self._raw(apdu)
        if r.sw1 == 0x6C:
            r = self._raw(with_le(apdu, r.sw2))
        data = bytearray(r.data)
        loops = 0
        while r.sw1 == 0x61:
            loops += 1
            if loops > self.max_chain:
                raise CardError("GET RESPONSE chain longer than %d" % self.max_chain)
            r = self._raw(bytes([0x00, 0xC0, 0x00, 0x00, r.sw2]))
            data += r.data
        return Response(bytes(data), r.sw1, r.sw2)

    def select(self, aid: bytes, first: bool = True) -> Response:
        return self.transmit(build_apdu(0x00, 0xA4, 0x04, 0x00 if first else 0x02, aid, 0x00))

    def get_data_piv(self, tag: int) -> Response:
        body = build_tlv(0x5C, tag_to_bytes(tag))
        return self.transmit(build_apdu(0x00, 0xCB, 0x3F, 0xFF, body, 0x00))

    def get_data_gp(self, p1: int, p2: int, cla: int = 0x80) -> Response:
        return self.transmit(build_apdu(cla, 0xCA, p1, p2, b"", 0x00))

    def read_record(self, record: int, sfi: int) -> Response:
        return self.transmit(build_apdu(0x00, 0xB2, record, (sfi << 3) | 0x04, b"", 0x00))

    def pin_status(self, key_ref: int = 0x80) -> dict:
        r = self.transmit(build_apdu(0x00, INS_VERIFY, 0x00, key_ref))
        st = r.status
        return {
            "sw": "%04X" % r.sw,
            "verified": r.sw == 0x9000,
            "blocked": r.sw == 0x6983,
            "retries": st.retries,
            "supported": r.sw not in (0x6A88, 0x6A86, 0x6D00, 0x6E00),
        }

    @contextlib.contextmanager
    def pin_window(self):
        self._pin_window = True
        try:
            yield
        finally:
            self._pin_window = False


class PinGuard:
    """Holds one explicit PIN for one attempt. Refuses bad input, the PUK and low retry floors, and never prints the PIN."""
    def __init__(self, pin: str, key_ref: int = 0x80, min_retries: int = DEFAULT_MIN_RETRIES):
        if not isinstance(pin, str) or not pin:
            raise PinRefused("a PIN must be passed explicitly")
        if not 6 <= len(pin) <= 8 or not pin.isascii() or not pin.isprintable():
            raise PinRefused("PIN must be 6 to 8 printable ASCII characters")
        if key_ref not in PIN_KEY_REFS:
            raise PinRefused("only the PIV application PIN (80) and global PIN (00) are allowed")
        if min_retries < PIN_FLOOR:
            raise PinRefused("minimum retries cannot be below %d" % PIN_FLOOR)
        self._pin = pin
        self.key_ref = key_ref
        self.min_retries = min_retries
        self.used = False

    def __repr__(self) -> str:
        return "PinGuard(key_ref=%02X, min_retries=%d, used=%s)" % (self.key_ref, self.min_retries, self.used)

    def _take(self) -> bytes:
        pin = self._pin
        self._pin = None
        return pin.encode("ascii").ljust(8, b"\xff")


def verify_pin(session: Session, guard: PinGuard) -> dict:
    """Check the retry counter first, make at most one VERIFY, and stop on any 63Cx or lockout."""
    if guard.used or guard._pin is None:
        raise PinRefused("this PinGuard has already made its one attempt")
    status = session.pin_status(guard.key_ref)
    if status["verified"]:
        session.authenticated.add(guard.key_ref)
        return {"verified": True, "attempted": False, "retries": None}
    if status["blocked"]:
        raise PinRefused("PIN is blocked on the card")
    if status["retries"] is None:
        raise PinRefused("card did not report a retry counter (sw %s)" % status["sw"])
    if status["retries"] < guard.min_retries:
        raise PinRefused("retry counter %d is below the minimum %d" % (status["retries"], guard.min_retries))
    guard.used = True
    payload = guard._take()
    with session.pin_window():
        r = session.transmit(build_apdu(0x00, INS_VERIFY, 0x00, guard.key_ref, payload))
    if r.sw == 0x9000:
        session.authenticated.add(guard.key_ref)
        return {"verified": True, "attempted": True, "retries": None}
    if r.sw == 0x6983:
        raise PinRefused("PIN is now blocked")
    if r.sw1 == 0x63:
        raise PinWarning("PIN rejected, stopping: %s" % r.status.name, r.status.retries)
    raise PinError("VERIFY failed with %04X %s" % (r.sw, r.status.name))


@dataclasses.dataclass(frozen=True)
class KnownAid:
    name: str
    group: str
    aid: bytes


def _k(name, group, hx):
    return KnownAid(name, group, bytes.fromhex(hx.replace(" ", "")))


PIV_AID = bytes.fromhex("A000000308000010000100")
PIV_AID_PREFIX = bytes.fromhex("A000000308000010" + "00")
KNOWN_AIDS = (
    _k("PIV card application", "piv", "A000000308000010000100"),
    _k("PIV card application (9-byte)", "piv", "A00000030800001000"),
    _k("DoD CAC card capability container", "cac", "A000000116DB00"),
    _k("DoD CAC PKI applet 0", "cac", "A0000000790100"),
    _k("DoD CAC PKI applet 1", "cac", "A0000000790101"),
    _k("DoD CAC PKI applet 2", "cac", "A0000000790102"),
    _k("GlobalPlatform issuer security domain", "gp", "A000000151000000"),
    _k("Legacy card manager", "gp", "A000000003000000"),
    _k("EMV proximity PSE", "emv", "325041592E5359532E4444463031"),
    _k("EMV contact PSE", "emv", "315041592E5359532E4444463031"),
    _k("Visa credit or debit", "emv", "A0000000031010"),
    _k("Visa Electron", "emv", "A0000000032010"),
    _k("Mastercard credit or debit", "emv", "A0000000041010"),
    _k("Maestro", "emv", "A0000000043060"),
    _k("American Express", "emv", "A00000002501"),
    _k("Discover", "emv", "A0000001523010"),
    _k("JCB", "emv", "A0000000651010"),
    _k("UnionPay debit", "emv", "A000000333010101"),
    _k("Interac", "emv", "A0000002771010"),
    _k("NFC Forum Type 4 NDEF", "other", "D2760000850101"),
    _k("FIDO", "other", "A0000006472F0001"),
    _k("OpenPGP", "other", "D27600012401"),
    _k("OATH", "other", "A00000052101"),
)

PIV_OBJECTS = {
    "CHUID": (0x5FC102, "open"),
    "CCC": (0x5FC107, "open"),
    "DISCOVERY": (0x7E, "open"),
    "SECURITY_OBJECT": (0x5FC106, "open"),
    "PIV_AUTH_CERT": (0x5FC105, "open"),
    "CARD_AUTH_CERT": (0x5FC101, "open"),
    "DIGITAL_SIGNATURE_CERT": (0x5FC10A, "open"),
    "KEY_MANAGEMENT_CERT": (0x5FC10B, "open"),
    "KEY_HISTORY": (0x5FC10C, "open"),
    "FINGERPRINTS": (0x5FC103, "pin"),
    "PRINTED_INFORMATION": (0x5FC109, "pin"),
    "FACIAL_IMAGE": (0x5FC108, "pin"),
    "IRIS_IMAGES": (0x5FC121, "pin"),
}
PIV_OBJECTS.update({"RETIRED_CERT_%02d" % n: (0x5FC10C + n, "open") for n in range(1, 21)})
PUBLIC_DEFAULT = ("DISCOVERY", "CHUID", "CCC", "CARD_AUTH_CERT", "PIV_AUTH_CERT", "DIGITAL_SIGNATURE_CERT",
                  "KEY_MANAGEMENT_CERT", "SECURITY_OBJECT")

CPLC_FIELDS = (("ic_fabricator", 2), ("ic_type", 2), ("os_id", 2), ("os_release_date", 2), ("os_release_level", 2),
               ("ic_fabrication_date", 2), ("ic_serial", 4), ("ic_batch", 2), ("ic_module_fabricator", 2),
               ("ic_module_packaging_date", 2), ("icc_manufacturer", 2), ("ic_embedding_date", 2),
               ("ic_prepersonalizer", 2), ("ic_prepersonalization_date", 2), ("ic_prepersonalization_equipment", 4),
               ("ic_personalizer", 2), ("ic_personalization_date", 2), ("ic_personalization_equipment", 4))


def classify_select(r: Response) -> str:
    if r.sw == 0x9000:
        return "present"
    if r.sw == 0x6283:
        return "present_deactivated"
    if r.sw in (0x6A82, 0x6A81, 0x6985, 0x6999, 0x6D00):
        return "absent"
    if r.sw == 0x6982:
        return "present_locked"
    return "other"


def parse_fci(data: bytes) -> dict:
    out = {}
    if not data:
        return out
    try:
        top = parse_tlv(data)
    except TlvError:
        return {"raw": hexs(data)}
    fci = None
    for t in top:
        if t.tag == 0x6F:
            fci = t
    if fci is None:
        out["raw"] = hexs(data)
        for t in top:
            if t.tag == 0x61:
                out.setdefault("pivapt", []).append(hexs(t.value))
        return out
    try:
        for t in parse_tlv(fci.value):
            if t.tag == 0x84:
                out["df_name"] = hexs(t.value)
                out["df_name_ascii"] = "".join(chr(b) if 32 <= b < 127 else "." for b in t.value)
            elif t.tag == 0xA5:
                for u in parse_tlv(t.value):
                    if u.tag == 0x50:
                        out["label"] = u.value.decode("ascii", "replace")
                    elif u.tag == 0x88:
                        out["sfi"] = u.value[0] if u.value else None
                    elif u.tag == 0x9F38:
                        out["pdol"] = hexs(u.value)
                    elif u.tag == 0xBF0C:
                        out["issuer_discretionary"] = hexs(u.value)
                    elif u.tag == 0x5F2D:
                        out["languages"] = u.value.decode("ascii", "replace")
                    else:
                        out.setdefault("other", {})["%X" % u.tag] = hexs(u.value)
            else:
                out.setdefault("other", {})["%X" % t.tag] = hexs(t.value)
    except TlvError:
        out["raw"] = hexs(data)
    return out


def enumerate_aids(session: Session, aids=KNOWN_AIDS) -> list:
    """SELECT every known AID and report present, absent or locked with the parsed FCI."""
    results = []
    for k in aids:
        r = session.select(k.aid)
        results.append({
            "name": k.name,
            "group": k.group,
            "aid": hexs(k.aid),
            "result": classify_select(r),
            "sw": "%04X" % r.sw,
            "status": r.status.name,
            "fci": parse_fci(r.data) if r.sw in (0x9000, 0x6283) else {},
        })
    return results


def read_pse_records(session: Session, max_records: int = 16) -> list:
    """Read EMV payment system directory records through READ RECORD."""
    out = []
    for name in (bytes.fromhex("325041592E5359532E4444463031"), bytes.fromhex("315041592E5359532E4444463031")):
        r = session.select(name)
        if r.sw != 0x9000:
            continue
        fci = parse_fci(r.data)
        sfi = fci.get("sfi")
        if not sfi:
            continue
        for rec in range(1, max_records + 1):
            rr = session.read_record(rec, sfi)
            if rr.sw != 0x9000:
                break
            entries = []
            top = tlv_find(rr.data, 0x70)
            if top is not None:
                for t in parse_tlv(top.value):
                    if t.tag == 0x61:
                        e = {}
                        for u in parse_tlv(t.value):
                            if u.tag == 0x4F:
                                e["aid"] = hexs(u.value)
                            elif u.tag == 0x50:
                                e["label"] = u.value.decode("ascii", "replace")
                            elif u.tag == 0x87:
                                e["priority"] = u.value[0] if u.value else None
                        entries.append(e)
            out.append({"pse": name.decode("ascii"), "record": rec, "applications": entries})
    return out


def unwrap_piv_object(data: bytes):
    for t in parse_tlv(data):
        if t.tag in (0x53, 0x7E):
            return t
    return None


def parse_chuid(value: bytes) -> dict:
    """Split a PIV CHUID into FASC-N, GUID, expiration and signature length."""
    labels = {0x30: "fasc_n", 0x32: "organizational_identifier", 0x33: "duns", 0x34: "guid",
              0x35: "expiration_date", 0x36: "cardholder_uuid", 0x3E: "issuer_signature", 0xFE: "error_detection"}
    out = {}
    for t in parse_tlv(value):
        key = labels.get(t.tag, "tag_%X" % t.tag)
        if t.tag == 0x35:
            out[key] = t.value.decode("ascii", "replace")
        elif t.tag == 0x3E:
            out[key + "_bytes"] = len(t.value)
        else:
            out[key] = hexs(t.value)
    return out


def parse_cert_object(value: bytes) -> dict:
    """Extract a PIV certificate object: tag 70 DER, tag 71 gzip flag. Returns size and SHA-256 only."""
    cert = tlv_find(value, 0x70)
    info = tlv_find(value, 0x71)
    if cert is None:
        return {"error": "no certificate tag 70"}
    der = cert.value
    gz = bool(info and info.value and info.value[0] & 0x01)
    if gz:
        try:
            der = zlib.decompress(der, 47)
        except zlib.error:
            return {"error": "gzip decompression failed", "compressed": True}
    return {"der_bytes": len(der), "sha256": hexs(sha256(der)), "gzip": gz, "looks_like_der": der[:1] == b"\x30"}


def parse_discovery(value: bytes) -> dict:
    out = {}
    aid = tlv_find(value, 0x4F)
    pol = tlv_find(value, 0x5F2F)
    if aid is not None:
        out["aid"] = hexs(aid.value)
    if pol is not None:
        out["pin_usage_policy"] = hexs(pol.value)
    return out


def parse_cplc(data: bytes) -> dict:
    """Decode the 42-byte GlobalPlatform CPLC (9F7F) into named fields."""
    body = data
    t = tlv_find(data, 0x9F7F)
    if t is not None:
        body = t.value
    if len(body) < 42:
        return {"error": "CPLC shorter than 42 bytes", "raw": hexs(body)}
    out = {}
    pos = 0
    for name, size in CPLC_FIELDS:
        out[name] = hexs(body[pos:pos + size])
        pos += size
    return out


def read_piv_objects(session: Session, names=PUBLIC_DEFAULT, include_protected: bool = False, show_ids: bool = False) -> dict:
    """Read PIV data objects with GET DATA 00 CB 3F FF. PIN-protected objects are skipped unless a PIN was verified. Identifiers are hashed unless show_ids is set."""
    results = {}
    for name in names:
        tag, access = PIV_OBJECTS[name]
        entry = {"tag": "%X" % tag, "access": access}
        if access == "pin" and not (include_protected and session.authenticated):
            entry["status"] = "skipped_pin_protected"
            results[name] = entry
            continue
        r = session.get_data_piv(tag)
        entry["sw"] = "%04X" % r.sw
        entry["status"] = r.status.name
        if r.sw != 0x9000:
            results[name] = entry
            continue
        entry["bytes"] = len(r.data)
        entry["sha256"] = hexs(sha256(r.data))
        obj = unwrap_piv_object(r.data)
        if obj is not None:
            if name == "CHUID":
                parsed = parse_chuid(obj.value)
                if not show_ids:
                    for key in ("fasc_n", "guid", "cardholder_uuid", "organizational_identifier", "duns"):
                        if key in parsed:
                            parsed[key] = "sha256:" + hexs(sha256(bytes.fromhex(parsed[key])))[:16]
                entry["parsed"] = parsed
            elif name == "DISCOVERY":
                entry["parsed"] = parse_discovery(obj.value)
            elif name.endswith("CERT"):
                entry["parsed"] = parse_cert_object(obj.value)
            elif name.startswith("RETIRED_CERT"):
                entry["parsed"] = parse_cert_object(obj.value)
        results[name] = entry
    return results


def read_card(session: Session, show_ids: bool = False) -> dict:
    """Full read-only pass: ATR, AID enumeration, PIV public objects, CPLC and EMV directory."""
    atr = session.atr or session.open()
    enum = enumerate_aids(session)
    present = [e for e in enum if e["result"] in ("present", "present_deactivated", "present_locked")]
    report = {"format": VERSION, "atr": atr.summary(), "applications": enum, "piv": None, "cplc": None}
    if any(e["group"] == "piv" for e in present):
        sel = session.select(PIV_AID)
        if sel.sw != 0x9000:
            sel = session.select(PIV_AID_PREFIX)
        if sel.sw == 0x9000:
            report["piv"] = {
                "pin_status": session.pin_status(0x80),
                "objects": read_piv_objects(session, show_ids=show_ids),
            }
    sel = session.select(bytes.fromhex("A000000151000000"))
    if sel.sw == 0x9000:
        r = session.get_data_gp(0x9F, 0x7F)
        if r.sw == 0x9000:
            report["cplc"] = parse_cplc(r.data)
    report["pse"] = read_pse_records(session)
    return report


def card_read_digest(report: dict) -> dict:
    """Reduce a read to hashes, AIDs and the ATR. No raw cardholder identifiers."""
    objects = {}
    piv = report.get("piv") or {}
    for name, e in (piv.get("objects") or {}).items():
        if "sha256" in e:
            objects[name] = {"bytes": e["bytes"], "sha256": e["sha256"]}
    return {
        "format": VERSION,
        "atr": report["atr"]["atr"],
        "applications_present": sorted(e["aid"] for e in report["applications"] if e["result"].startswith("present")),
        "piv_objects": objects,
        "cplc_sha256": hexs(sha256(json.dumps(report["cplc"], sort_keys=True).encode())) if report.get("cplc") else None,
        "ts_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def canonical_json(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def attest_card_read(report: dict, signer, ledger) -> dict:
    """Sign the digest with ML-DSA-87 and LMS through a PQSigner and append it to a Sol Lattice hash-chained ledger."""
    digest = card_read_digest(report)
    digest_hash = sha256(DOM_CARD_READ + canonical_json(digest))
    sig = signer.sign(digest_hash, MLDSA_CTX_CARD)
    ident = signer.identity
    rec = ledger.append(LEDGER_KIND, {
        "digest": digest,
        "digest_sha256": hexs(digest_hash),
        "identity": {"mldsa87_pk_sha256": hexs(sha256(bytes.fromhex(ident["mldsa87_pk"]))),
                     "lms_pk_sha256": hexs(sha256(bytes.fromhex(ident["lms_pk"])))},
        "signature": sig,
    })
    return {"digest": digest, "digest_sha256": hexs(digest_hash), "ledger_record": rec, "signature": sig,
            "identity": ident}


def verify_card_attestation(att: dict) -> bool:
    """Check the digest hash and the ML-DSA-87 signature of an attestation."""
    if not isinstance(att, dict):
        return False
    if "digest" not in att or not isinstance(att.get("digest_sha256"), str):
        return False
    ident = att.get("identity")
    sig = att.get("signature")
    if not isinstance(ident, dict) or not isinstance(sig, dict):
        return False
    pk_hex = ident.get("mldsa87_pk")
    sig_hex = sig.get("mldsa87")
    if not isinstance(pk_hex, str) or not isinstance(sig_hex, str):
        return False
    import sol_lattice_pqc as PQ
    try:
        digest_hash = sha256(DOM_CARD_READ + canonical_json(att["digest"]))
        if hexs(digest_hash) != att["digest_sha256"]:
            return False
        pk = bytes.fromhex(pk_hex)
        sig_bytes = bytes.fromhex(sig_hex)
        return PQ.verify(pk, digest_hash, sig_bytes, MLDSA_CTX_CARD)
    except (TypeError, ValueError, KeyError):
        return False


class SimApp:
    def __init__(self, aid: bytes, label: str = "", objects: dict | None = None, protected=(), pin: str | None = None,
                 retries: int = 3, records: dict | None = None, sfi: int | None = None, cplc: bytes | None = None,
                 extra_fci: bytes = b""):
        self.aid = bytes(aid)
        self.label = label
        self.objects = dict(objects or {})
        self.protected = set(protected)
        self.pin = pin
        self.retries = retries
        self.max_retries = retries
        self.verified = False
        self.records = dict(records or {})
        self.sfi = sfi
        self.cplc = cplc
        self.extra_fci = extra_fci

    def fci(self) -> bytes:
        inner = build_tlv(0x84, self.aid)
        a5 = b""
        if self.label:
            a5 += build_tlv(0x50, self.label.encode("ascii"))
        if self.sfi is not None:
            a5 += build_tlv(0x88, bytes([self.sfi]))
        a5 += self.extra_fci
        if a5:
            inner += build_tlv(0xA5, a5)
        return build_tlv(0x6F, inner)


class SimulatedCard(Transport):
    """In-memory card with T=0 style 61xx and 6Cxx behaviour, PIV objects, a PIN with retry counter, GlobalPlatform CPLC and an EMV directory."""
    name = "simulated"

    def __init__(self, apps=(), atr: bytes | None = None, t0_strict: bool = True):
        self.apps = list(apps)
        self.atr = atr if atr is not None else default_sim_atr()
        self.t0_strict = t0_strict
        self.current: SimApp | None = None
        self.pending = b""
        self.log: list = []
        self.connected = False

    def connect(self) -> bytes:
        self.connected = True
        self.current = None
        self.pending = b""
        return self.atr

    def _deliver(self, data: bytes, le: int | None) -> bytes:
        if le is None:
            if not data:
                return b"\x90\x00"
            if self.t0_strict:
                self.pending = data
                return bytes([0x61, min(len(data), 256) & 0xFF])
            le = 0
        n = 256 if le == 0 else le
        if self.t0_strict and len(data) < n:
            return bytes([0x6C, len(data) & 0xFF])
        head, rest = data[:n], data[n:]
        if rest:
            self.pending = rest
            return head + bytes([0x61, min(len(rest), 256) & 0xFF])
        return head + b"\x90\x00"

    def transmit(self, apdu: bytes) -> bytes:
        if not self.connected:
            raise TransportError("card not powered")
        self.log.append(bytes(apdu))
        cla, ins, p1, p2, data, le = split_apdu(apdu)
        if ins == 0xC0:
            n = 256 if (le or 0) == 0 else le
            if not self.pending:
                return b"\x6F\x00"
            head, self.pending = self.pending[:n], self.pending[n:]
            if self.pending:
                return head + bytes([0x61, min(len(self.pending), 256) & 0xFF])
            return head + b"\x90\x00"
        self.pending = b""
        if ins == 0xA4 and p1 == 0x04:
            for app in self.apps:
                if app.aid == data or (data and app.aid.startswith(data) and p2 in (0x00, 0x02)):
                    self.current = app
                    return self._deliver(app.fci(), le)
            return b"\x6A\x82"
        if self.current is None:
            return b"\x69\x85"
        app = self.current
        if ins == 0xCB and p1 == 0x3F and p2 == 0xFF:
            t = tlv_find(data, 0x5C)
            if t is None:
                return b"\x6A\x80"
            tag = int.from_bytes(t.value, "big")
            if tag not in app.objects:
                return b"\x6A\x82"
            if tag in app.protected and not app.verified:
                return b"\x69\x82"
            return self._deliver(app.objects[tag], le)
        if ins == 0xCA and cla == 0x80 and (p1, p2) == (0x9F, 0x7F) and app.cplc is not None:
            return self._deliver(build_tlv(0x9F7F, app.cplc), le)
        if ins == 0xB2:
            rec = app.records.get(p1)
            if rec is None or (p2 >> 3) != app.sfi:
                return b"\x6A\x83"
            return self._deliver(rec, le)
        if ins == 0x20 and p2 == 0x80:
            if app.pin is None:
                return b"\x6A\x88"
            if app.retries == 0:
                return b"\x69\x83"
            if not data:
                return b"\x90\x00" if app.verified else bytes([0x63, 0xC0 | app.retries])
            if data.rstrip(b"\xff") == app.pin.encode("ascii"):
                app.verified = True
                app.retries = app.max_retries
                return b"\x90\x00"
            app.retries -= 1
            return b"\x69\x83" if app.retries == 0 else bytes([0x63, 0xC0 | app.retries])
        return b"\x6D\x00"


def default_sim_atr() -> bytes:
    body = bytes([0xF8, 0x13, 0x00, 0x00, 0x81, 0x31, 0xFE, 0x45]) + b"SOLSIM01"
    x = 0
    for b in body:
        x ^= b
    return b"\x3B" + body + bytes([x])


def default_sim_card(pin: str = "123456", retries: int = 3, t0_strict: bool = True, with_emv: bool = True) -> SimulatedCard:
    """Build the standard simulated PIV, GlobalPlatform and EMV card used by the tests."""
    chuid = (build_tlv(0x30, bytes(range(25))) + build_tlv(0x34, bytes(range(16, 32)))
             + build_tlv(0x35, b"20301231") + build_tlv(0x3E, b"\x00" * 64) + build_tlv(0xFE, b""))
    der = b"\x30\x82\x03\x00" + bytes((i * 7) % 251 for i in range(768))
    cert_obj = build_tlv(0x70, zlib.compress(der)) + build_tlv(0x71, b"\x01") + build_tlv(0xFE, b"")
    big_der = b"\x30\x82\x02\x00" + bytes((i * 13) % 251 for i in range(520))
    big_obj = build_tlv(0x70, big_der) + build_tlv(0x71, b"\x00") + build_tlv(0xFE, b"")
    objects = {
        0x5FC102: build_tlv(0x53, chuid),
        0x5FC105: build_tlv(0x53, big_obj),
        0x5FC101: build_tlv(0x53, cert_obj),
        0x7E: build_tlv(0x7E, build_tlv(0x4F, PIV_AID) + build_tlv(0x5F2F, b"\x40\x10")),
        0x5FC103: build_tlv(0x53, b"\x00" * 40),
        0x5FC108: build_tlv(0x53, b"\x00" * 40),
    }
    piv = SimApp(PIV_AID, objects=objects, protected=(0x5FC103, 0x5FC108), pin=pin, retries=retries)
    cplc = bytes.fromhex("4790" "5051" "4091" "7288" "0140" "3002" "00012345" "0006" "4790" "5051" "4790" "5052"
                         "0000" "5053" "00000000" "0000" "5054" "00000000")
    gp = SimApp(bytes.fromhex("A000000151000000"), cplc=cplc)
    apps = [piv, gp]
    if with_emv:
        ppse_entry = build_tlv(0x61, build_tlv(0x4F, bytes.fromhex("A0000000031010")) + build_tlv(0x50, b"SIM VISA")
                               + build_tlv(0x87, b"\x01"))
        ppse = SimApp(bytes.fromhex("325041592E5359532E4444463031"), label="",
                      extra_fci=build_tlv(0xBF0C, ppse_entry))
        pse = SimApp(bytes.fromhex("315041592E5359532E4444463031"), sfi=1,
                     records={1: build_tlv(0x70, ppse_entry)})
        visa = SimApp(bytes.fromhex("A0000000031010"), label="SIM VISA")
        apps += [ppse, pse, visa]
    return SimulatedCard(apps, t0_strict=t0_strict)


def _signer_from_args(args):
    import sol_lattice_xrp_bind as XB
    if args.ephemeral_key:
        return XB.PQSigner.generate("card-reader-ephemeral")
    if not (args.key_dir and args.key_name and args.hss_state):
        raise CardError("give --ephemeral-key or all of --key-dir, --key-name and --hss-state")
    return XB.PQSigner.from_files(args.key_dir, args.key_name, args.hss_state)


def _make_transport(args) -> Transport:
    if args.transport == "sim":
        return default_sim_card(pin=os.environ.get("SOL_CARD_SIM_PIN", "123456"))
    if args.transport == "pcsc":
        reader = args.reader
        if reader is not None and reader.isdigit():
            reader = int(reader)
        return PcscTransport(reader)
    if args.transport == "serial":
        return SerialTransport(args.port, args.baud, voltage=args.voltage, contactless=args.contactless)
    raise CardError("unknown transport")


def _pin_guard(args):
    pin = None
    if args.pin_env:
        pin = os.environ.get(args.pin_env)
        if not pin:
            raise PinRefused("environment variable %s is empty" % args.pin_env)
    elif args.pin_prompt:
        pin = getpass.getpass("PIV PIN: ")
    if pin is None:
        return None
    return PinGuard(pin, min_retries=args.min_retries)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="sol_lattice_card_reader", description="Read-only smart-card reader toolkit")
    ap.add_argument("command", choices=("readers", "atr", "enumerate", "piv", "cplc", "pin-status", "read", "attest", "frame-spec"))
    ap.add_argument("--transport", choices=("sim", "pcsc", "serial"), default="sim")
    ap.add_argument("--reader")
    ap.add_argument("--port")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--voltage", type=int, default=0)
    ap.add_argument("--contactless", action="store_true")
    ap.add_argument("--show-ids", action="store_true")
    ap.add_argument("--pin-env")
    ap.add_argument("--pin-prompt", action="store_true")
    ap.add_argument("--min-retries", type=int, default=DEFAULT_MIN_RETRIES)
    ap.add_argument("--ledger")
    ap.add_argument("--ephemeral-key", action="store_true")
    ap.add_argument("--key-dir")
    ap.add_argument("--key-name")
    ap.add_argument("--hss-state")
    args = ap.parse_args(argv)
    if args.command == "frame-spec":
        print(FRAME_SPEC)
        return 0
    if args.command == "readers":
        print(json.dumps(PcscTransport.list_readers()))
        return 0
    try:
        with Session(_make_transport(args)) as s:
            if args.command == "atr":
                out = s.atr.summary()
            elif args.command == "enumerate":
                out = enumerate_aids(s)
            elif args.command == "cplc":
                sel = s.select(bytes.fromhex("A000000151000000"))
                r = s.get_data_gp(0x9F, 0x7F) if sel.ok else sel
                out = parse_cplc(r.data) if r.ok else {"sw": "%04X" % r.sw, "status": r.status.name}
            elif args.command == "pin-status":
                s.select(PIV_AID)
                out = s.pin_status(0x80)
            elif args.command == "piv":
                s.select(PIV_AID)
                guard = _pin_guard(args)
                if guard is not None:
                    verify_pin(s, guard)
                out = read_piv_objects(s, names=tuple(PIV_OBJECTS) if guard else PUBLIC_DEFAULT,
                                       include_protected=guard is not None, show_ids=args.show_ids)
            else:
                out = read_card(s, show_ids=args.show_ids)
                if args.command == "attest":
                    import sol_lattice_hardening as H
                    ledger = H.HardeningLedger(args.ledger) if args.ledger else H.HardeningLedger()
                    att = attest_card_read(out, _signer_from_args(args), ledger)
                    out = {"digest": att["digest"], "digest_sha256": att["digest_sha256"],
                           "ledger_index": att["ledger_record"].get("i"),
                           "mldsa87_signature_bytes": len(att["signature"]["mldsa87"]) // 2,
                           "lms_signature_bytes": len(att["signature"]["lms"]) // 2,
                           "verified": verify_card_attestation(att), "ledger_ok": ledger.verify()[0]}
        print(json.dumps(out, indent=2, sort_keys=True))
        return 0
    except PinWarning as e:
        print(json.dumps({"stopped": str(e), "retries_left": e.retries}))
        return 3
    except CardError as e:
        print(json.dumps({"error": str(e)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
