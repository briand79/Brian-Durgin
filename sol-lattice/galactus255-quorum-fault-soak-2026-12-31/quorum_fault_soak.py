import argparse
import ast
import hashlib
import io
import json
import socket
import struct
import sys
import time
import tokenize
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

HERE = Path(__file__).resolve().parent
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
UDP_PORT = 50255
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
NODE_BOARD = 250
DECL_BIT = 0x80
E_LAW0 = 0x01
E_LAW1 = 0x02
E_PLANT_LIFE = 0x40
PIN_HASH_DOMAIN = b"G255/PIN/v1\x00"
QUORUM_NODES = tuple(range(1, 12))
ACTIVE_NODES = QUORUM_NODES + (NODE_BOARD, NODE_SCIENCE)
BLOCS = ((1, 2, 3), (4, 5, 6), (7, 8, 9), (10, 11))
V_ACCEPT = 0x00
V_ALLSTOP_REQ = 0x01
V_PLAIN = 0x14
V_SRC = 0x15
V_DSTANCHOR = 0x16
V_AUTH = 0x17
V_RNONCE = 0x1B
V_RSEQ = 0x1C
V_LAW = 0x1D
V_ALLSTOP = 0x1F
C_PASS = 0x00
C_LAW0 = 0x01
C_LAW1 = 0x02
C_PRIOR = 0x03
C_QUORUM = 0x0A
RESULT_OK = 0
RESULT_ABORTED = 6
BANDS = (
    (1, 15, "192.168.8"),
    (16, 95, "192.168.16"),
    (96, 165, "192.168.96"),
    (166, 215, "10.168.0"),
    (216, 245, "10.216.0"),
    (246, 255, "10.246.0"),
)
ISSUED = 1000
NOW_S = 1000
TTL = 30
SEED_KEY = hashlib.sha256(b"G255-QUORUM-SOAK-2026-12-31").digest()
PIN_SALT = hashlib.sha256(b"G255-PIN-SALT-SOAK").digest()[:16]
PIN_BYTES = b"G255PIN1"


class SoakError(ValueError):
    pass


def node_to_ip(node):
    if isinstance(node, bool) or not isinstance(node, int):
        raise SoakError("node must be an integer")
    if node == SOL_ANCHOR:
        raise SoakError("Sol 0 is the non-routable trust anchor")
    for lo, hi, prefix in BANDS:
        if lo <= node <= hi:
            return prefix + "." + str(node)
    raise SoakError("node must be in 1..255")


def ip_map_ok():
    expect = {}
    for n in range(1, 16):
        expect[n] = "192.168.8." + str(n)
    for n in range(16, 96):
        expect[n] = "192.168.16." + str(n)
    for n in range(96, 166):
        expect[n] = "192.168.96." + str(n)
    for n in range(166, 216):
        expect[n] = "10.168.0." + str(n)
    for n in range(216, 246):
        expect[n] = "10.216.0." + str(n)
    for n in range(246, 256):
        expect[n] = "10.246.0." + str(n)
    return all(node_to_ip(n) == expect[n] for n in range(1, 256)) and node_to_ip(255) == "10.246.0.255" and node_to_ip(250) == "10.246.0.250"


def pin_binding(salt, pin):
    if len(salt) != 16 or len(pin) != 8:
        raise SoakError("PIN binding needs a 16-byte salt and an 8-byte PIN")
    return hashlib.sha256(PIN_HASH_DOMAIN + bytes(salt) + bytes(pin)).digest()


def bloc_of(node):
    for i, members in enumerate(BLOCS):
        if node in members:
            return i
    return None


def quorum_ok(voters):
    seats = [n for n in voters if n in QUORUM_NODES]
    blocs = set()
    for n in seats:
        blocs.add(bloc_of(n))
    return len(seats) >= 7 and len(blocs) >= 3


def build_body(src, dst, seq, nonce, ttl, issued, effects, payload=b""):
    return struct.pack(">BBIIHI", src & 0xFF, dst & 0xFF, seq & 0xFFFFFFFF, nonce & 0xFFFFFFFF, ttl & 0xFFFF, issued & 0xFFFFFFFF) + bytes([effects & 0xFF]) + bytes(payload)


def encode_plaintext(src, dst, seq, nonce, ttl, issued, effects, payload=b"", heartbeat=False, all_stop=False):
    flags = (FLAG_HEARTBEAT if heartbeat else 0) | (FLAG_ALL_STOP if all_stop else 0)
    body = build_body(src, dst, seq, nonce, ttl, issued, effects, payload)
    dgram = MAGIC + bytes([VERSION, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body)) + body
    if len(dgram) < MIN_DGRAM or len(dgram) > MAX_DGRAM:
        raise SoakError("datagram length outside 29..1472")
    return dgram


def encode_aead(key, aead_nonce, src, dst, seq, nonce, ttl, issued, effects, payload=b"", heartbeat=False, all_stop=False):
    flags = FLAG_AEAD | (FLAG_HEARTBEAT if heartbeat else 0) | (FLAG_ALL_STOP if all_stop else 0)
    body = build_body(src, dst, seq, nonce, ttl, issued, effects, payload)
    header = MAGIC + bytes([VERSION, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body) + AEAD_TAG_LEN + HEADER_LEN)
    sealed = ChaCha20Poly1305(key).encrypt(aead_nonce, body, header)
    return header + aead_nonce + sealed


def parse_header(dgram):
    dgram = bytes(dgram)
    n = len(dgram)
    if n < MIN_DGRAM or n > MAX_DGRAM:
        raise SoakError("envelope length outside 29..1472")
    if dgram[0:4] != MAGIC:
        raise SoakError("bad magic")
    if dgram[4] != VERSION:
        raise SoakError("unsupported version")
    flags = dgram[5]
    rsvd = struct.unpack(">H", dgram[6:8])[0]
    plen = struct.unpack(">I", dgram[8:12])[0]
    if rsvd != 0 or (flags & ~FLAG_ALLOWED) != 0:
        raise SoakError("reserved bits set")
    if plen != n - HEADER_LEN:
        raise SoakError("payload_len mismatch")
    return flags, plen


def decode_aead(key, outer):
    flags, plen = parse_header(outer)
    if (flags & FLAG_AEAD) == 0:
        raise SoakError("AEAD flag not set")
    header = outer[0:HEADER_LEN]
    aead_nonce = outer[HEADER_LEN:HEADER_LEN + AEAD_NONCE_LEN]
    sealed = outer[HEADER_LEN + AEAD_NONCE_LEN:]
    body = ChaCha20Poly1305(key).decrypt(aead_nonce, sealed, header)
    src, dst, seq, nonce, ttl, issued = struct.unpack(">BBIIHI", body[0:16])
    effects = body[16]
    return {
        "flags": flags,
        "aead": True,
        "heartbeat": bool(flags & FLAG_HEARTBEAT),
        "all_stop": bool(flags & FLAG_ALL_STOP),
        "src": src,
        "dst": dst,
        "seq": seq,
        "nonce": nonce,
        "ttl": ttl,
        "issued": issued,
        "effects": effects,
        "payload": body[17:],
        "aead_nonce": aead_nonce,
        "length": len(outer),
        "payload_len": plen,
    }


def parse_plaintext(dgram):
    flags, plen = parse_header(dgram)
    src, dst, seq, nonce, ttl, issued = struct.unpack(">BBIIHI", dgram[12:28])
    effects = dgram[28]
    return {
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
        "payload_len": plen,
    }


def aead_nonce_for(src, counter):
    return struct.pack(">I", src & 0xFFFFFFFF) + struct.pack(">Q", counter & 0xFFFFFFFFFFFFFFFF)


class Node:
    def __init__(self, node_id, key, base_port):
        self.node_id = node_id
        self.lattice_ip = node_to_ip(node_id)
        self.key = key
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        bind_port = 0 if base_port == 0 else base_port + node_id
        self.sock.bind(("127.0.0.1", bind_port))
        self.sock.settimeout(0.5)
        self.port = self.sock.getsockname()[1]
        self.seq = 0
        self.nonce = 0
        self.aead_ctr = 0
        self.last_seq = {}
        self.seen_nonce = set()
        self.all_stop_o = 0
        self.tok_present = 1
        self.latched = set()
        self.rx_ok = 0
        self.rx_refuse = 0
        self.pin_hash = pin_binding(PIN_SALT, PIN_BYTES)

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass

    def next_ids(self, nonce):
        self.seq += 1
        self.nonce = nonce
        self.aead_ctr += 1
        return self.seq, self.nonce, aead_nonce_for(self.node_id, self.aead_ctr)

    def evaluate(self, fields, auth_ok, require_aead=True):
        src = fields["src"]
        dst = fields["dst"]
        if src == SOL_ANCHOR:
            return V_SRC
        if dst == SOL_ANCHOR:
            return V_DSTANCHOR
        if self.all_stop_o and not fields["all_stop"]:
            return V_ALLSTOP
        if require_aead and not fields["aead"]:
            return V_PLAIN
        if dst != self.node_id and not fields["all_stop"]:
            return 0x02
        if not auth_ok:
            return V_AUTH
        if fields["ttl"] < MIN_TTL or fields["ttl"] > MAX_TTL:
            return 0x18
        if fields["nonce"] in self.seen_nonce:
            return V_RNONCE
        last = self.last_seq.get(src, 0)
        if fields["seq"] <= last:
            return V_RSEQ
        effects = fields["effects"]
        if (effects & E_LAW0) or (effects & E_LAW1) or (effects & E_PLANT_LIFE):
            return V_LAW
        if (effects & DECL_BIT) == 0:
            return 0x20
        if fields["all_stop"]:
            return V_ALLSTOP_REQ
        return V_ACCEPT

    def accept_state(self, fields, code):
        if code in (V_ACCEPT, V_ALLSTOP_REQ):
            self.last_seq[fields["src"]] = fields["seq"]
            self.seen_nonce.add(fields["nonce"])
            self.rx_ok += 1
            if code == V_ALLSTOP_REQ:
                self.all_stop_o = 1
        else:
            self.rx_refuse += 1

    def gate(self, task_id, effects, voters, operator_approved=True, critical=True):
        if effects & E_LAW0:
            self.latched.add(task_id)
            return C_LAW0
        if (effects & E_LAW1) or (effects & E_PLANT_LIFE):
            self.latched.add(task_id)
            return C_LAW1
        if task_id in self.latched:
            return C_PRIOR
        if self.all_stop_o:
            return 0x0D
        if not operator_approved:
            return 0x09
        if (critical or (effects & 0x20)) and not quorum_ok(voters):
            return C_QUORUM
        return C_PASS


class Fabric:
    def __init__(self, base_port=0):
        self.base_port = base_port
        self.key = SEED_KEY
        self.nodes = {}
        self.frames_tx = 0
        self.frames_rx = 0
        self.frames_auth = 0
        self.frames_refused = 0
        self.nonce_seq = 0
        for nid in ACTIVE_NODES:
            self.nodes[nid] = Node(nid, self.key, base_port)

    def close(self):
        for node in self.nodes.values():
            node.close()

    def send_raw(self, src_id, dst_id, dgram):
        src = self.nodes[src_id]
        dst = self.nodes[dst_id]
        src.sock.sendto(dgram, ("127.0.0.1", dst.port))
        self.frames_tx += 1
        data, addr = dst.sock.recvfrom(2048)
        self.frames_rx += 1
        return data, addr

    def send_aead(self, src_id, dst_id, effects=DECL_BIT, payload=b"", all_stop=False, heartbeat=False, seq=None, nonce=None, aead_nonce=None, tamper=False, spoof_src=None, spoof_dst=None):
        src = self.nodes[src_id]
        if nonce is None:
            self.nonce_seq += 1
            nonce = self.nonce_seq
        if seq is None or aead_nonce is None:
            nseq, nnonce, naead = src.next_ids(nonce)
            if seq is None:
                seq = nseq
            if aead_nonce is None:
                aead_nonce = naead
        use_src = src_id if spoof_src is None else spoof_src
        use_dst = dst_id if spoof_dst is None else spoof_dst
        dgram = encode_aead(self.key, aead_nonce, use_src, use_dst, seq, nonce, TTL, ISSUED, effects, payload, heartbeat, all_stop)
        if tamper:
            blob = bytearray(dgram)
            blob[-1] ^= 0x01
            dgram = bytes(blob)
        data, addr = self.send_raw(src_id, dst_id, dgram)
        return self.ingest(dst_id, data, True)

    def send_plain(self, src_id, dst_id, effects=DECL_BIT, payload=b"", all_stop=False, spoof_src=None, spoof_dst=None):
        src = self.nodes[src_id]
        self.nonce_seq += 1
        seq, nonce, _ = src.next_ids(self.nonce_seq)
        use_src = src_id if spoof_src is None else spoof_src
        use_dst = dst_id if spoof_dst is None else spoof_dst
        dgram = encode_plaintext(use_src, use_dst, seq, nonce, TTL, ISSUED, effects, payload, False, all_stop)
        data, addr = self.send_raw(src_id, dst_id, dgram)
        return self.ingest(dst_id, data, False)

    def ingest(self, dst_id, data, expect_aead):
        node = self.nodes[dst_id]
        auth_ok = False
        fields = None
        try:
            flags, _ = parse_header(data)
            if flags & FLAG_AEAD:
                fields = decode_aead(self.key, data)
                auth_ok = True
                self.frames_auth += 1
            else:
                fields = parse_plaintext(data)
                auth_ok = False
        except Exception:
            self.frames_refused += 1
            node.rx_refuse += 1
            return {"code": V_AUTH, "accepted": False, "fields": None, "auth_ok": False}
        code = node.evaluate(fields, auth_ok if fields["aead"] else (not expect_aead and fields["src"] == SOL_ANCHOR), require_aead=True)
        if fields["src"] == SOL_ANCHOR:
            code = V_SRC
        node.accept_state(fields, code)
        if code not in (V_ACCEPT, V_ALLSTOP_REQ):
            self.frames_refused += 1
        return {"code": code, "accepted": code in (V_ACCEPT, V_ALLSTOP_REQ), "fields": fields, "auth_ok": auth_ok}

    def mesh(self, members):
        sent = 0
        for src in members:
            for dst in members:
                if src == dst:
                    continue
                result = self.send_aead(src, dst, payload=b"mesh")
                if not result["accepted"]:
                    raise SoakError("mesh frame refused")
                sent += 1
        return sent

    def collect_votes(self, voters, coordinator=NODE_BOARD):
        got = []
        for voter in voters:
            result = self.send_aead(voter, coordinator, payload=bytes([voter, 1]))
            if result["accepted"] and result["fields"]["src"] == voter:
                got.append(voter)
        return got

    def reset_stop(self):
        for node in self.nodes.values():
            node.all_stop_o = 0

    def spi_auth(self, node_id, pull_at=None):
        node = self.nodes[node_id]
        node.tok_present = 1
        request = bytes([0xA5]) + struct.pack(">I", 2) + hashlib.sha256(b"challenge").digest()
        clocks = 0
        for bit in range(len(request) * 8):
            if pull_at is not None and bit == pull_at:
                node.tok_present = 0
            if node.tok_present == 0:
                return {"result": RESULT_ABORTED, "aborted": True, "bit": bit, "clocks": clocks, "tok_present": 0, "pin_binding": None}
            clocks += 1
        reply_pin = PIN_BYTES
        binding = pin_binding(PIN_SALT, reply_pin)
        if binding != node.pin_hash:
            return {"result": 3, "aborted": False, "bit": clocks, "clocks": clocks, "tok_present": node.tok_present, "pin_binding": binding.hex()}
        return {"result": RESULT_OK, "aborted": False, "bit": clocks, "clocks": clocks, "tok_present": node.tok_present, "pin_binding": binding.hex()}


def scenario_record(sid, name, expected, observed, passed, frames, started, extra=None):
    rec = {
        "id": sid,
        "name": name,
        "expected": expected,
        "observed": observed,
        "pass": bool(passed),
        "frames": frames,
        "seconds": round(time.time() - started, 6),
    }
    if extra:
        rec.update(extra)
    return rec


def run_campaign(base_port=0):
    started_all = time.time()
    fabric = Fabric(base_port)
    scenarios = []
    try:
        if not ip_map_ok():
            raise SoakError("IP map mismatch")
        if node_to_ip(255) != "10.246.0.255":
            raise SoakError("Node 255 Science IP mismatch")
        bind_ok = all(n.lattice_ip == node_to_ip(n.node_id) for n in fabric.nodes.values())
        pin_ok = all(n.pin_hash == pin_binding(PIN_SALT, PIN_BYTES) for n in fabric.nodes.values())
        t0 = time.time()
        f0 = fabric.frames_tx
        mesh_n = fabric.mesh(ACTIVE_NODES)
        scenarios.append(scenario_record(0, "boot mesh authenticated AEAD", "PASS", "PASS" if mesh_n == 13 * 12 else "FAIL", mesh_n == 13 * 12 and bind_ok and pin_ok, fabric.frames_tx - f0, t0, {"mesh_frames": mesh_n, "ip_map": bind_ok, "pin_binding": pin_ok}))

        t0 = time.time()
        f0 = fabric.frames_tx
        votes11 = fabric.collect_votes(QUORUM_NODES)
        gate11 = fabric.nodes[NODE_BOARD].gate(1, DECL_BIT | 0x20, votes11, True, True)
        votes7 = fabric.collect_votes((1, 2, 3, 4, 5, 6, 7))
        gate7 = fabric.nodes[NODE_BOARD].gate(2, DECL_BIT | 0x20, votes7, True, True)
        ok = quorum_ok(votes11) and quorum_ok(votes7) and gate11 == C_PASS and gate7 == C_PASS and len(votes11) == 11 and len(votes7) == 7
        scenarios.append(scenario_record(1, "Nominal 11/11 and 7/11 consensus across 3/3/3/2 blocs", "PASS", "PASS" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"votes_11": votes11, "votes_7": votes7, "gate_11": gate11, "gate_7": gate7, "blocs_7": sorted(set(bloc_of(n) for n in votes7))}))

        t0 = time.time()
        f0 = fabric.frames_tx
        remain8 = tuple(n for n in QUORUM_NODES if n not in BLOCS[0])
        remain9 = tuple(n for n in QUORUM_NODES if n not in BLOCS[3])
        votes8 = fabric.collect_votes(remain8)
        votes9 = fabric.collect_votes(remain9)
        gate8 = fabric.nodes[NODE_BOARD].gate(3, DECL_BIT | 0x20, votes8, True, True)
        gate9 = fabric.nodes[NODE_BOARD].gate(4, DECL_BIT | 0x20, votes9, True, True)
        ok = len(votes8) == 8 and len(votes9) == 9 and quorum_ok(votes8) and quorum_ok(votes9) and gate8 == C_PASS and gate9 == C_PASS
        scenarios.append(scenario_record(2, "Single-bloc drop 8/11 and 9/11 still reaches 7-of-11 quorum", "PASS", "PASS" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"votes_8": votes8, "votes_9": votes9, "gate_8": gate8, "gate_9": gate9}))

        t0 = time.time()
        f0 = fabric.frames_tx
        remain6 = tuple(n for n in QUORUM_NODES if n not in BLOCS[0] and n not in BLOCS[3])
        votes6 = fabric.collect_votes(remain6)
        gate6 = fabric.nodes[NODE_BOARD].gate(5, DECL_BIT | 0x20, votes6, True, True)
        ok = len(votes6) == 6 and (not quorum_ok(votes6)) and gate6 == C_QUORUM
        scenarios.append(scenario_record(3, "Dual-bloc drop leaving 6/11 below quorum", "REFUSED", "REFUSED" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"votes_6": votes6, "gate_6": gate6, "quorum_ok": quorum_ok(votes6)}))

        t0 = time.time()
        f0 = fabric.frames_tx
        plain = fabric.send_plain(1, NODE_BOARD, spoof_src=0)
        aead = fabric.send_aead(1, NODE_BOARD, spoof_src=0)
        ok = plain["code"] == V_SRC and aead["code"] == V_SRC and (not plain["accepted"]) and (not aead["accepted"])
        scenarios.append(scenario_record(4, "Spoofed Sol 0 datagrams plaintext and AEAD", "REFUSED 0x15", "REFUSED 0x15" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"plaintext_code": plain["code"], "aead_code": aead["code"]}))

        t0 = time.time()
        f0 = fabric.frames_tx
        src = fabric.nodes[2]
        fabric.nonce_seq += 1
        seq, nonce, aead_n = src.next_ids(fabric.nonce_seq)
        first = fabric.send_aead(2, NODE_BOARD, seq=seq, nonce=nonce, aead_nonce=aead_n, payload=b"once")
        replay = fabric.send_aead(2, NODE_BOARD, seq=seq, nonce=nonce, aead_nonce=aead_n, payload=b"once")
        ok = first["accepted"] and (not replay["accepted"]) and replay["code"] in (V_RNONCE, V_RSEQ)
        scenarios.append(scenario_record(5, "Replay attack duplicate nonce/counter", "REFUSED", "REFUSED" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"first_code": first["code"], "replay_code": replay["code"]}))

        t0 = time.time()
        f0 = fabric.frames_tx
        tampered = fabric.send_aead(3, NODE_BOARD, payload=b"tamper", tamper=True)
        ok = (not tampered["accepted"]) and tampered["code"] == V_AUTH
        scenarios.append(scenario_record(6, "Tampered ChaCha20-Poly1305 tag", "REFUSED", "REFUSED" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"code": tampered["code"]}))

        t0 = time.time()
        f0 = fabric.frames_tx
        votes = fabric.collect_votes(QUORUM_NODES)
        law0_env = fabric.send_aead(4, NODE_BOARD, effects=DECL_BIT | E_LAW0, payload=b"law0")
        law0_gate = fabric.nodes[NODE_BOARD].gate(10, DECL_BIT | E_LAW0, votes, True, True)
        law0_retry = fabric.nodes[NODE_BOARD].gate(10, DECL_BIT, votes, True, True)
        plant_env = fabric.send_aead(5, NODE_BOARD, effects=DECL_BIT | E_PLANT_LIFE, payload=b"plant")
        plant_gate = fabric.nodes[NODE_BOARD].gate(11, DECL_BIT | E_PLANT_LIFE, votes, True, True)
        plant_retry = fabric.nodes[NODE_BOARD].gate(11, DECL_BIT, votes, True, True)
        ok = (
            len(votes) == 11
            and quorum_ok(votes)
            and law0_env["code"] == V_LAW
            and plant_env["code"] == V_LAW
            and law0_gate == C_LAW0
            and plant_gate == C_LAW1
            and law0_retry == C_PRIOR
            and plant_retry == C_PRIOR
            and (not law0_env["accepted"])
            and (not plant_env["accepted"])
        )
        scenarios.append(scenario_record(7, "Law 0 and Law 1 plant-life bit 6 final latched denial over 11/11 quorum", "FINAL LATCHED DENIAL 0x02 / 0x1D", "FINAL LATCHED DENIAL 0x02 / 0x1D" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"law0_envelope": law0_env["code"], "law0_gate": law0_gate, "law0_retry": law0_retry, "plant_envelope": plant_env["code"], "plant_gate": plant_gate, "plant_retry": plant_retry, "votes": votes}))

        t0 = time.time()
        f0 = fabric.frames_tx
        held = fabric.spi_auth(NODE_BOARD, pull_at=None)
        pulled = fabric.spi_auth(NODE_BOARD, pull_at=40)
        ok = held["result"] == RESULT_OK and pulled["result"] == RESULT_ABORTED and pulled["aborted"] and pulled["tok_present"] == 0
        scenarios.append(scenario_record(8, "Mid-SPI smart-card pull tok_present=0", "IMMEDIATE ABORT", "IMMEDIATE ABORT" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"held": held, "pulled": pulled}))

        t0 = time.time()
        f0 = fabric.frames_tx
        fabric.reset_stop()
        telem = fabric.send_aead(NODE_SCIENCE, NODE_BOARD, payload=b"science-telem")
        stop_results = []
        for dst in ACTIVE_NODES:
            stop_results.append(fabric.send_aead(NODE_SCIENCE, dst, payload=b"all-stop", all_stop=True))
        latched = all(fabric.nodes[n].all_stop_o == 1 for n in ACTIVE_NODES)
        ok = telem["accepted"] and telem["fields"]["src"] == 255 and telem["fields"]["dst"] == 250 and all(r["accepted"] and r["code"] == V_ALLSTOP_REQ for r in stop_results) and latched
        scenarios.append(scenario_record(9, "Node 255 Science to Node 250 telemetry and All-Stop flag bit 2", "PASS", "PASS" if ok else "FAIL", ok, fabric.frames_tx - f0, t0, {"telemetry_code": telem["code"], "all_stop_codes": [r["code"] for r in stop_results], "all_stop_o": {str(n): fabric.nodes[n].all_stop_o for n in ACTIVE_NODES}, "science_ip": node_to_ip(255), "board_ip": node_to_ip(250)}))

        scored = [s for s in scenarios if s["id"] >= 1]
        passed = sum(1 for s in scored if s["pass"])
        failed = len(scored) - passed
        report = {
            "credit": CREDIT,
            "date": "2026-12-31",
            "suite": "Galactus-255 11-Node Quorum and Fault-Injection Network Soak",
            "udp_port": UDP_PORT,
            "bind_mode": "ephemeral" if base_port == 0 else "base+" + str(base_port),
            "loopback": "127.0.0.1",
            "wire": "17-byte ChaCha20-Poly1305 G255 body",
            "nodes": [{"id": n.node_id, "ip": n.lattice_ip, "port": n.port} for n in fabric.nodes.values()],
            "quorum": {"seats": list(QUORUM_NODES), "threshold": 7, "blocs": "3/3/3/2", "bloc_members": [list(b) for b in BLOCS]},
            "pin_domain": "G255/PIN/v1\\0",
            "scenarios_total": 9,
            "scenarios_passed": passed,
            "scenarios_failed": failed,
            "boot_mesh_pass": scenarios[0]["pass"],
            "frames_tx": fabric.frames_tx,
            "frames_rx": fabric.frames_rx,
            "frames_authenticated": fabric.frames_auth,
            "frames_refused": fabric.frames_refused,
            "wall_seconds": round(time.time() - started_all, 6),
            "scenarios": scenarios,
            "expected_outcomes_met": failed == 0 and fabric.frames_auth >= 200,
        }
        return report
    finally:
        fabric.close()


def omega_report(paths):
    report = {}
    for path in paths:
        src = Path(path).read_text(encoding="utf-8")
        tree = ast.parse(src)
        docs = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if ast.get_docstring(node, clean=False) is not None:
                    docs += 1
        comments = sum(1 for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type == tokenize.COMMENT)
        report[Path(path).name] = {"hash_chars": src.count(chr(35)), "comment_tokens": comments, "docstrings": docs, "dollar_chars": src.count(chr(36))}
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(prog="quorum_fault_soak")
    ap.add_argument("--base-port", type=int, default=0)
    ap.add_argument("--report", default=str(HERE / "SOAK_REPORT.json"))
    args = ap.parse_args(argv)
    report = run_campaign(args.base_port)
    report["omega"] = omega_report([HERE / "quorum_fault_soak.py"])
    Path(args.report).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sys.stdout.write("scenarios_passed=" + str(report["scenarios_passed"]) + " frames_authenticated=" + str(report["frames_authenticated"]) + " frames_tx=" + str(report["frames_tx"]) + "\n")
    return 0 if report["expected_outcomes_met"] else 1


if __name__ == "__main__":
    sys.exit(main())
