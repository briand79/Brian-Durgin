import hashlib
import hmac
import ipaddress
import os
import socket
import struct

MAGIC = b"OMG1"
VERSION = 1
UDP_PORT_RECORD = 50255
SOL_ANCHOR = 0
ZERO_LOOPBACK_ACT = 256
NONCE_LEN = 16
TAG_LEN = 32
HEADER = struct.Struct("!4sBHHQI16s32sI")
WIREGUARD_SUBNET = ipaddress.ip_network("10.99.0.0/16")
BAND_SUBNETS = (
    ipaddress.ip_network("192.168.8.0/24"),
    ipaddress.ip_network("192.168.16.0/24"),
    ipaddress.ip_network("192.168.96.0/24"),
    ipaddress.ip_network("10.168.0.0/24"),
    ipaddress.ip_network("10.216.0.0/24"),
    ipaddress.ip_network("10.246.0.0/24"),
)
ALLOWED_SOURCE_SUBNETS = (WIREGUARD_SUBNET,) + BAND_SUBNETS
REASONS = (
    "OK",
    "BAD_MAGIC",
    "BAD_VERSION",
    "TRUNCATED",
    "BAD_LENGTH",
    "SOL_ANCHOR_FORBIDDEN",
    "ACT_256_LOOPBACK_FORBIDDEN",
    "ACT_OUT_OF_RANGE",
    "SUBNET_FORBIDDEN",
    "NONCE_MISMATCH",
    "TAG_MISMATCH",
    "REPLAY_REFUSED",
    "SEQ_ROLLBACK_REFUSED",
)


def derive_nonce(key, src_act, dst_act, seq, salt):
    material = b"|".join((b"omega-nonce-v1", str(src_act).encode(), str(dst_act).encode(), str(seq).encode(), salt))
    return hmac.new(key, material, hashlib.sha256).digest()[:NONCE_LEN]


def compute_tag(key, header_without_tag, payload):
    return hmac.new(key, header_without_tag + payload, hashlib.sha256).digest()


def build_frame(key, src_act, dst_act, seq, payload, salt=None, prev_hash=None):
    if salt is None:
        salt = os.urandom(NONCE_LEN)
    if prev_hash is None:
        prev_hash = bytes(32)
    nonce = derive_nonce(key, src_act, dst_act, seq, salt)
    header_without_tag = HEADER.pack(MAGIC, VERSION, src_act, dst_act, seq, UDP_PORT_RECORD, nonce, prev_hash, len(payload))
    tag = compute_tag(key, header_without_tag, payload)
    return header_without_tag + payload + tag, nonce


def source_subnet_allowed(source_ip):
    address = ipaddress.ip_address(source_ip)
    if address.is_loopback:
        return True
    return any(address in subnet for subnet in ALLOWED_SOURCE_SUBNETS)


class FrameReceiver:
    def __init__(self, key):
        self.key = key
        self.seen_nonces = set()
        self.last_seq_by_src = {}

    def verify(self, frame, source_ip):
        if len(frame) < HEADER.size + TAG_LEN:
            return False, "TRUNCATED", None
        magic, version, src_act, dst_act, seq, port, nonce, prev_hash, payload_len = HEADER.unpack(frame[:HEADER.size])
        if magic != MAGIC:
            return False, "BAD_MAGIC", None
        if version != VERSION or port != UDP_PORT_RECORD:
            return False, "BAD_VERSION", None
        if len(frame) != HEADER.size + payload_len + TAG_LEN:
            return False, "BAD_LENGTH", None
        if src_act == SOL_ANCHOR or dst_act == SOL_ANCHOR:
            return False, "SOL_ANCHOR_FORBIDDEN", None
        if src_act == ZERO_LOOPBACK_ACT or dst_act == ZERO_LOOPBACK_ACT:
            return False, "ACT_256_LOOPBACK_FORBIDDEN", None
        if not 1 <= src_act <= 255 or not 1 <= dst_act <= 255:
            return False, "ACT_OUT_OF_RANGE", None
        if not source_subnet_allowed(source_ip):
            return False, "SUBNET_FORBIDDEN", None
        payload = frame[HEADER.size:HEADER.size + payload_len]
        tag = frame[HEADER.size + payload_len:]
        expected_tag = compute_tag(self.key, frame[:HEADER.size], payload)
        if not hmac.compare_digest(tag, expected_tag):
            return False, "NONCE_MISMATCH", None
        nonce_key = (src_act, nonce)
        if nonce_key in self.seen_nonces:
            return False, "REPLAY_REFUSED", None
        if seq <= self.last_seq_by_src.get(src_act, 0):
            return False, "SEQ_ROLLBACK_REFUSED", None
        self.seen_nonces.add(nonce_key)
        self.last_seq_by_src[src_act] = seq
        return True, "OK", {"src_act": src_act, "dst_act": dst_act, "seq": seq, "nonce": nonce.hex(), "payload": payload}


def run_localhost_exchange_detailed(key, frames):
    receiver = FrameReceiver(key)
    results = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(("127.0.0.1", 0))
            server.settimeout(2.0)
            address = server.getsockname()
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                client.bind(("127.0.0.1", 0))
                for frame in frames:
                    client.sendto(frame, address)
                    data, peer = server.recvfrom(65535)
                    results.append(receiver.verify(data, peer[0]))
        return {"transport": "udp_127.0.0.1", "results": results}
    except PermissionError:
        receiver = FrameReceiver(key)
        results = []
        left, right = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
        with left, right:
            right.settimeout(2.0)
            for frame in frames:
                left.send(frame)
                data = right.recv(65535)
                results.append(receiver.verify(data, "127.0.0.1"))
        return {"transport": "unix_datagram_fallback_udp_sendto_blocked", "results": results}


def run_localhost_exchange(key, frames):
    return run_localhost_exchange_detailed(key, frames)["results"]
