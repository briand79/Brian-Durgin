import hashlib
import struct
from dataclasses import dataclass, field

from sol_core import CRITICAL_QUORUM, LAWS, LatticeError, require_addressable

MAGIC = b"SOL1"
VERSION = 1
HEADER = struct.Struct(">4sBBBBHHHIq16s")
DIGEST_BYTES = 32
MAX_PAYLOAD = 65536
MAX_APPROVALS = 64
ML_DSA_87_SIGNATURE_BYTES = 4627
MSG_ENVELOPE = 0
MSG_REPLICATION_REQUEST = 1
MSG_REPLICATION_RESPONSE = 2
MSG_TIME_ECHO = 3
MSG_ALL_STOP = 4
MSG_RECEIPT = 5
MSG_TYPES = (0, 1, 2, 3, 4, 5)
FLAG_CRITICAL = 1
FLAG_OBSERVATION_ONLY = 2
FLAG_SIMULATION = 4
KNOWN_FLAGS = FLAG_CRITICAL | FLAG_OBSERVATION_ONLY | FLAG_SIMULATION


class FrameError(LatticeError):
    pass


@dataclass
class Frame:
    source_act: int
    destination_act: int
    law: str
    payload: bytes
    timestamp_ms: int
    nonce: bytes
    approvals: tuple = ()
    flags: int = FLAG_SIMULATION
    msg_type: int = MSG_ENVELOPE
    signature: bytes = b""
    version: int = VERSION

    @property
    def critical(self):
        return bool(self.flags & FLAG_CRITICAL)

    @property
    def observation_only(self):
        return bool(self.flags & FLAG_OBSERVATION_ONLY)


def validate_frame(frame):
    if not isinstance(frame, Frame):
        raise FrameError("frame required")
    require_addressable(frame.source_act)
    require_addressable(frame.destination_act)
    if frame.law not in LAWS:
        raise FrameError("unknown law")
    if frame.msg_type not in MSG_TYPES:
        raise FrameError("unknown message type")
    if frame.flags & ~KNOWN_FLAGS:
        raise FrameError("unknown flags")
    if not isinstance(frame.payload, (bytes, bytearray)) or len(frame.payload) > MAX_PAYLOAD:
        raise FrameError("payload too large")
    if not isinstance(frame.nonce, (bytes, bytearray)) or len(frame.nonce) != 16:
        raise FrameError("nonce must be 16 bytes")
    if isinstance(frame.timestamp_ms, bool) or not isinstance(frame.timestamp_ms, int):
        raise FrameError("timestamp must be whole milliseconds")
    if frame.timestamp_ms < 0 or frame.timestamp_ms > 253402300799999:
        raise FrameError("timestamp out of range")
    approvals = tuple(frame.approvals)
    if len(approvals) > MAX_APPROVALS:
        raise FrameError("approval count exceeds widened frame capacity")
    if len(set(approvals)) != len(approvals):
        raise FrameError("approvals must be distinct")
    for approver in approvals:
        require_addressable(approver)
    if frame.critical and len(approvals) < CRITICAL_QUORUM:
        raise FrameError("critical frame needs at least 7 distinct approvals")
    if len(frame.signature) not in (0, ML_DSA_87_SIGNATURE_BYTES):
        raise FrameError("signature must be empty in simulation or ML-DSA-87 length")
    return True


def encode_frame(frame):
    validate_frame(frame)
    approvals = tuple(frame.approvals)
    header = HEADER.pack(
        MAGIC,
        VERSION,
        LAWS.index(frame.law),
        frame.flags,
        frame.msg_type,
        frame.source_act,
        frame.destination_act,
        len(approvals),
        len(frame.payload),
        frame.timestamp_ms,
        bytes(frame.nonce),
    )
    approval_bytes = b"".join(struct.pack(">H", approver) for approver in approvals)
    body = header + approval_bytes + bytes(frame.payload)
    digest = hashlib.sha256(body).digest()
    return body + digest + struct.pack(">H", len(frame.signature)) + bytes(frame.signature)


def decode_frame(data):
    if not isinstance(data, (bytes, bytearray)):
        raise FrameError("frame bytes required")
    data = bytes(data)
    minimum = HEADER.size + DIGEST_BYTES + 2
    if len(data) < minimum:
        raise FrameError("frame too short")
    try:
        magic, version, law_index, flags, msg_type, source, destination, approval_count, payload_len, timestamp_ms, nonce = HEADER.unpack_from(data, 0)
    except struct.error as exc:
        raise FrameError("header unpack failed") from exc
    if magic != MAGIC:
        raise FrameError("bad magic")
    if version != VERSION:
        raise FrameError("unsupported version")
    if law_index >= len(LAWS):
        raise FrameError("unknown law index")
    if approval_count > MAX_APPROVALS:
        raise FrameError("approval count exceeds widened frame capacity")
    if payload_len > MAX_PAYLOAD:
        raise FrameError("payload too large")
    approvals_end = HEADER.size + approval_count * 2
    payload_end = approvals_end + payload_len
    digest_end = payload_end + DIGEST_BYTES
    if len(data) < digest_end + 2:
        raise FrameError("frame truncated")
    approvals = tuple(struct.unpack_from(">H", data, HEADER.size + index * 2)[0] for index in range(approval_count))
    payload = data[approvals_end:payload_end]
    digest = data[payload_end:digest_end]
    if hashlib.sha256(data[:payload_end]).digest() != digest:
        raise FrameError("simulation digest mismatch")
    signature_len = struct.unpack_from(">H", data, digest_end)[0]
    if signature_len not in (0, ML_DSA_87_SIGNATURE_BYTES):
        raise FrameError("signature must be empty in simulation or ML-DSA-87 length")
    if len(data) != digest_end + 2 + signature_len:
        raise FrameError("frame length mismatch, trailing or truncated bytes")
    frame = Frame(
        source_act=source,
        destination_act=destination,
        law=LAWS[law_index],
        payload=payload,
        timestamp_ms=timestamp_ms,
        nonce=nonce,
        approvals=approvals,
        flags=flags,
        msg_type=msg_type,
        signature=data[digest_end + 2:],
        version=version,
    )
    try:
        validate_frame(frame)
    except LatticeError as exc:
        raise FrameError(str(exc)) from exc
    return frame
