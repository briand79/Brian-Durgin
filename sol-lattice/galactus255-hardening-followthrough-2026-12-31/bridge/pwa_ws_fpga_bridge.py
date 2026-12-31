import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
for extra in (HERE, HERE / "src"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import hardened_ws_udp_guards as guards
import sol_lattice_host_driver as slhd
import sol_lattice_udp_gateway as gw
import sol_lattice_wire_codec as wc
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

SYSTEM_NAME = "Sol Lattice AI Omega Prime"
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
HTTP_HOST = "127.0.0.1"
HTTP_PORT = 8755
UDP_PORT = 50255
KEY = hashlib.sha256(b"G255-TEST-aead-key").digest()
NOW_S = 100000
DECL = 0x80
PLANT_LIFE = 0xC0
WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
STATIC_PATHS = ("/", "/index.html", "/live_bridge_console.html", "/pwa_live_bridge_client.js")
REG = {
    "ID": 0x00,
    "VERSION": 0x01,
    "NODE": 0x02,
    "STATUS": 0x03,
    "OPER": 0x05,
    "TIMEBASE_LO": 0x06,
    "TIMEBASE_HI": 0x07,
    "TASK_ID": 0x08,
    "TASK_EFF": 0x09,
    "TASK_SUBMIT": 0x0E,
    "GATE": 0x0F,
    "RESUME_Q": 0x13,
    "RT_STATUS": 0x28,
    "ENV_LAST": 0x50,
    "ENV_ACC": 0x51,
    "ENV_REF": 0x52,
    "VOTES": 0x68,
}
VERDICT_NAMES = {
    0x00: "accepted",
    0x01: "accepted ALL_STOP request (flag bit 2)",
    0x02: "not addressed to this node",
    0x10: "bad magic",
    0x11: "bad version",
    0x12: "reserved bits set",
    0x13: "bad length",
    0x14: "plaintext refused (AEAD required)",
    0x15: "src is Sol 0 trust anchor",
    0x16: "dst is Sol 0 trust anchor",
    0x17: "AEAD authentication failed",
    0x18: "TTL out of range",
    0x19: "expired",
    0x1A: "issued in the future",
    0x1B: "replayed nonce",
    0x1C: "replayed sequence",
    0x1D: "Eight Laws refusal",
    0x1E: "route withdrawn",
    0x1F: "all-stop active",
    0x20: "effects not declared",
}
LAW_NAMES = {
    0x00: "PASS",
    0x01: "Law 0 final",
    0x02: "Law 1 final",
    0x03: "prior final denial latched",
    0x04: "unauthorized",
    0x05: "self-preservation override",
    0x06: "disobeys signed authority",
    0x07: "effects not declared",
    0x08: "reserved bit",
    0x09: "no operator approval",
    0x0A: "quorum",
    0x0B: "frozen",
    0x0C: "ledger full",
    0x0D: "all-stop",
    0x0E: "sequencer busy",
}


class BridgeError(RuntimeError):
    pass


def find_dir(name):
    for base in (HERE, HERE / "src"):
        cand = base / name
        if cand.is_dir():
            return cand
    raise BridgeError(name + " directory not found next to the bridge")


def find_file(name):
    for base in (HERE, HERE / "src"):
        cand = base / name
        if cand.is_file():
            return cand
    raise BridgeError(name + " not found next to the bridge")


def load_hex(path):
    return bytes(int(x, 16) for x in Path(path).read_text().split())


def eda_tool(name):
    env = os.environ.get("GALACTUS_EDA_BIN", "")
    if env:
        cand = Path(env) / name
        if cand.is_file():
            return str(cand)
    found = shutil.which(name)
    if found:
        return found
    fallback = Path("/home/box/eda_tools/oss-cad-suite/bin") / name
    if fallback.is_file():
        return str(fallback)
    raise BridgeError(name + " not found")


def origin_allowed(origin):
    return guards.origin_allowed(origin)


def cors_origin(origin):
    return guards.cors_allow_origin(origin)


class LiveChip:
    def __init__(self, build_dir):
        self.build_dir = Path(build_dir)
        self.build_dir.mkdir(parents=True, exist_ok=True)
        rtl = find_dir("rtl")
        tb = find_file("tb_galactus255_cosim_bridge.v")
        self.vvp_path = self.build_dir / "galactus255_board_cosim.vvp"
        cmd = [eda_tool("iverilog"), "-g2005", "-I", str(rtl), "-o", str(self.vvp_path), str(tb)]
        cmd += sorted(str(p) for p in rtl.glob("*.v"))
        t0 = time.monotonic()
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        self.compile_s = round(time.monotonic() - t0, 3)
        self.proc = subprocess.Popen([eda_tool("vvp"), "-n", str(self.vvp_path)], cwd=str(self.build_dir), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        self.commands = 0
        self.read_until("READY")

    def alive(self):
        return self.proc.poll() is None

    def read_until(self, tag):
        lines = []
        while True:
            line = self.proc.stdout.readline()
            if line == "":
                raise BridgeError("live vvp chip process closed")
            line = line.rstrip("\n")
            if line.startswith("R "):
                lines.append(line)
                if line.split()[1] == tag:
                    return lines

    def cmd(self, text, tag):
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()
        self.commands += 1
        return self.read_until(tag)

    def status(self, command="STATUS"):
        out = {}
        for key, value in re.findall(r"(\w+)=(\S+)", self.cmd(command, command.split()[0])[-1]):
            out[key] = value
        return out

    def close(self):
        try:
            if self.alive():
                self.cmd("QUIT", "QUIT")
        except (BridgeError, OSError, ValueError):
            pass
        finally:
            try:
                self.proc.stdin.close()
            except OSError:
                pass
            try:
                self.proc.wait(timeout=60)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=30)


class ChipTransport:
    def __init__(self, chip):
        self.chip = chip
        self.reads = 0
        self.writes = 0
        self.acks = []

    def write_reg(self, addr, value):
        line = self.chip.cmd("WR %02x %08x" % (addr, value), "WR")[-1]
        ack = int(line.split()[4], 16)
        self.writes += 1
        self.acks.append(ack)
        if ack != slhd.ACK_OK:
            raise BridgeError("register write not acknowledged with K")

    def read_reg(self, addr):
        line = self.chip.cmd("RD %02x" % addr, "RD")[-1]
        self.reads += 1
        return int(line.split()[3], 16)

    def close(self):
        pass


class CaptureBridge:
    def __init__(self):
        self.frames = []
        self.lock = threading.Lock()

    def send(self, frame):
        with self.lock:
            self.frames.append(bytes(frame))

    def take(self):
        with self.lock:
            out = list(self.frames)
            self.frames = []
        return out

    def close(self):
        pass


def raw_body(src, dst, seq, nonce, ttl, issued, effects, payload=b""):
    return struct.pack(">BBIIHI", src, dst, seq, nonce, ttl, issued) + bytes([effects]) + payload


def raw_plaintext(src, dst, seq, nonce, ttl, issued, effects, all_stop):
    body = raw_body(src, dst, seq, nonce, ttl, issued, effects)
    flags = wc.FLAG_ALL_STOP if all_stop else 0
    return wc.MAGIC + bytes([wc.VERSION, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body)) + body


def raw_aead(src, dst, seq, nonce, ttl, issued, effects, all_stop, aead_nonce):
    body = raw_body(src, dst, seq, nonce, ttl, issued, effects)
    flags = wc.FLAG_AEAD | (wc.FLAG_ALL_STOP if all_stop else 0)
    header = wc.MAGIC + bytes([wc.VERSION, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body) + wc.AEAD_TAG_LEN + wc.HEADER_LEN)
    sealed = ChaCha20Poly1305(KEY).encrypt(aead_nonce, body, header)
    return header + aead_nonce + sealed


def parse_int(value, name, lo, hi):
    if isinstance(value, str):
        try:
            value = int(value, 0)
        except ValueError:
            raise ValueError(name + " must be an integer")
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + " must be an integer")
    if value < lo or value > hi:
        raise ValueError(name + " must be in " + str(lo) + ".." + str(hi))
    return value


def parse_bool(value, name, default):
    if value is None:
        return default
    if not isinstance(value, bool):
        raise ValueError(name + " must be true or false")
    return value


def ws_accept_key(key):
    digest = hashlib.sha1((key + WS_GUID).encode("ascii")).digest()
    return base64.b64encode(digest).decode("ascii")


def ws_send(sock, payload, opcode=1):
    data = payload if isinstance(payload, (bytes, bytearray)) else payload.encode("utf-8")
    header = bytearray()
    header.append(0x80 | (opcode & 0x0F))
    n = len(data)
    if n < 126:
        header.append(n)
    elif n < 65536:
        header.append(126)
        header.extend(struct.pack(">H", n))
    else:
        header.append(127)
        header.extend(struct.pack(">Q", n))
    sock.sendall(bytes(header) + data)


def ws_recv(sock):
    hdr = recvn(sock, 2)
    if hdr is None:
        return None, None
    raw = bytearray(hdr)
    n = hdr[1] & 0x7F
    if n == 126:
        ext = recvn(sock, 2)
        if ext is None:
            return None, None
        raw += ext
        n = struct.unpack(">H", ext)[0]
    elif n == 127:
        ext = recvn(sock, 8)
        if ext is None:
            return None, None
        raw += ext
        n = struct.unpack(">Q", ext)[0]
    if n > guards.MAX_WS_FRAME:
        raise BridgeError("WebSocket frame exceeds max payload cap")
    if hdr[1] & 0x80:
        mask = recvn(sock, 4)
        if mask is None:
            return None, None
        raw += mask
    data = recvn(sock, n) if n else b""
    if data is None:
        return None, None
    raw += data
    frame = guards.parse_ws_frame(bytes(raw))
    return frame["opcode"], frame["payload"]


def recvn(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            return None
        buf.extend(chunk)
    return bytes(buf)


class LiveBridge:
    def __init__(self, udp_port=UDP_PORT, build_dir=None):
        self.lock = threading.RLock()
        self.started = time.time()
        self.chip = LiveChip(build_dir if build_dir else HERE / "build_sim")
        self.tx = ChipTransport(self.chip)
        self.driver = slhd.SolLatticeHostDriver(self.tx)
        self.boot_and_provision()
        self.capture = CaptureBridge()
        self.gateway = gw.Gateway(bind_host="127.0.0.1", bind_port=udp_port, bridge=self.capture, allow_loopback=True)
        self.udp_port = self.gateway.open()
        self.gw_thread = threading.Thread(target=self.gateway.serve_forever, daemon=True)
        self.gw_thread.start()
        self.rate_limiter = guards.SlidingWindowRateLimiter()
        self.counters = {
            "http_requests": 0,
            "ws_clients": 0,
            "ws_messages": 0,
            "rate_limited": 0,
            "status_reads": 0,
            "telemetry_reads": 0,
            "envelopes_requested": 0,
            "envelopes_fed_to_chip": 0,
            "gateway_refused": 0,
            "codec_refused": 0,
            "all_stop_requests": 0,
            "law_tasks": 0,
        }
        self.env_counter = 0
        self.task_counter = 40
        self.log = []
        self.clients = []
        self.clients_lock = threading.Lock()
        self.stop_pump = threading.Event()
        self.pump_thread = threading.Thread(target=self.pump_telemetry, daemon=True)
        self.pump_thread.start()

    def boot_and_provision(self):
        self.chip.status("COLD")
        self.chip.status("RSTN 1")
        self.chip.status("PLL 1")
        self.chip.cmd("RUN 8", "RUN")
        self.chip.cmd("ENTROPY 0123456789abcdef0011223344556677", "ENTROPY")
        vec = find_dir("vectors")
        keys = load_hex(vec / "keystore.hex")
        sig = load_hex(vec / "prov_sig.hex")
        if keys[:32] != KEY:
            raise BridgeError("keystore AEAD key does not match the bridge test key")
        self.driver.load_cram(0x000, keys)
        self.driver.load_cram(0x800, sig)
        self.tx.write_reg(0x65, len(sig))
        self.tx.write_reg(0x60, 1)
        st = self.chip.status("WAITCRYPTO")
        if st.get("sealed") != "1":
            raise BridgeError("key store did not seal on the live chip")
        self.tx.write_reg(0x55, NOW_S)
        ident = self.driver.verify_identity()
        self.identity = {"id": ident[0] if isinstance(ident[0], str) else hex(ident[0]), "version": ident[1] if isinstance(ident[1], int) else str(ident[1])}
        self.sealed = True

    def rate_ok(self, peer):
        if self.rate_limiter.allow(peer):
            return True
        with self.lock:
            self.counters["rate_limited"] += 1
        return False

    def read_reg(self, addr):
        return self.tx.read_reg(addr)

    def quorum_state(self, votes_reg, resume_reg, gate_reg):
        votes = votes_reg & 0x7FF
        count = (votes_reg >> 16) & 0x0F
        met = bool((votes_reg >> 20) & 1)
        resume_ok = bool((resume_reg >> 11) & 1)
        gate_qn = (gate_reg >> 24) & 0x0F
        return {
            "rule": "7-of-11",
            "votes": votes,
            "count": count,
            "gate_qcount": gate_qn,
            "met": met,
            "resume_quorum_ok": resume_ok,
            "required_votes": 7,
            "seats": 11,
        }

    def telemetry(self):
        with self.lock:
            regs = {}
            for name, addr in REG.items():
                regs[name] = self.read_reg(addr)
            tb = (regs["TIMEBASE_HI"] << 32) | regs["TIMEBASE_LO"]
            sim = self.chip.status("STATUS")
            self.counters["telemetry_reads"] += 1
            gate = regs["GATE"]
            env_last = regs["ENV_LAST"]
            law_code = gate & 0xFF
            env_code = env_last & 0xFF
            return {
                "type": "telemetry",
                "system": SYSTEM_NAME,
                "credit": CREDIT,
                "chip_id": "0x%08X" % regs["ID"],
                "version": "0x%08X" % regs["VERSION"],
                "node": regs["NODE"] & 0xFF,
                "key_store_sealed": bool((regs["STATUS"] >> 17) & 1) and self.sealed,
                "eight_laws_verdict": "0x%02X" % law_code,
                "eight_laws_name": LAW_NAMES.get(law_code, "code 0x%02X" % law_code),
                "env_last_code": "0x%02X" % env_code,
                "env_last_name": VERDICT_NAMES.get(env_code, "code 0x%02X" % env_code),
                "quorum": self.quorum_state(regs["VOTES"], regs["RESUME_Q"], gate),
                "all_stop_o": sim.get("all_stop"),
                "live_chip": {
                    "simulator": "Icarus Verilog vvp",
                    "top": "galactus255_board",
                    "testbench": "tb_galactus255_cosim_bridge.v",
                    "rtl": "Hardened v2 + A101 + P1 plant-life bit 6",
                    "vvp_pid": self.chip.proc.pid,
                    "vvp_alive": self.chip.alive(),
                    "compiled_vvp": str(self.chip.vvp_path),
                    "compile_seconds": self.chip.compile_s,
                    "key_store_sealed": self.sealed,
                    "identity": self.identity,
                },
                "registers": {
                    "ID": "0x%08X" % regs["ID"],
                    "VERSION": "0x%08X" % regs["VERSION"],
                    "NODE": regs["NODE"] & 0xFF,
                    "STATUS": "0x%08X" % regs["STATUS"],
                    "OPER": "0x%08X" % regs["OPER"],
                    "ENV_ACC": regs["ENV_ACC"],
                    "ENV_REF": regs["ENV_REF"],
                    "ENV_LAST": "0x%08X" % env_last,
                    "GATE": "0x%08X" % gate,
                    "VOTES": "0x%08X" % regs["VOTES"],
                    "RESUME_Q": "0x%08X" % regs["RESUME_Q"],
                    "RT_STATUS": "0x%08X" % regs["RT_STATUS"],
                    "TIMEBASE": tb,
                },
                "status_bits": {
                    "frozen": bool((regs["STATUS"] >> 2) & 1),
                    "all_stop": bool((regs["STATUS"] >> 3) & 1),
                    "key_store_sealed": bool((regs["STATUS"] >> 17) & 1),
                },
                "sim_signals": {
                    "all_stop_o": sim.get("all_stop"),
                    "frozen_o": sim.get("frozen"),
                    "sealed": sim.get("sealed"),
                    "env_code": sim.get("env_code"),
                    "env_src": sim.get("env_src"),
                    "env_dst": sim.get("env_dst"),
                    "env_acc": sim.get("env_acc"),
                    "env_ref": sim.get("env_ref"),
                    "gate_code": sim.get("gate_code"),
                    "cycle": sim.get("cycle"),
                },
                "bridge_counters": dict(self.counters, chip_uart_reads=self.tx.reads, chip_uart_writes=self.tx.writes, chip_commands=self.chip.commands),
                "udp_gateway": {"host": "127.0.0.1", "port": self.udp_port, "stats": dict(self.gateway.stats)},
                "uptime_s": round(time.time() - self.started, 3),
            }

    def snapshot(self):
        data = self.telemetry()
        with self.lock:
            self.counters["status_reads"] += 1
        data["type"] = "status"
        return data

    def route_through_gateway(self, dgram, src, dst):
        self.capture.take()
        drops_before = len(self.gateway.drops)
        try:
            src_ip = gw.node_to_ip(src)
        except gw.GatewayError:
            src_ip = "127.0.0.1"
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.sendto(dgram, ("127.0.0.1", self.udp_port))
        finally:
            sock.close()
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            frames = self.capture.take()
            if frames:
                frame = frames[0]
                if frame[0:4] != gw.BRIDGE_MAGIC:
                    raise BridgeError("bad gateway bridge frame")
                direction, hint, length = struct.unpack(">BBH", frame[4:8])
                payload = frame[8:8 + length]
                try:
                    dst_ip = gw.node_to_ip(dst)
                except gw.GatewayError:
                    dst_ip = None
                return {"forwarded": True, "src_ip": src_ip, "dst_ip": dst_ip, "bridge_hint": hint, "payload": payload, "reason": None}
            if len(self.gateway.drops) > drops_before:
                reason = self.gateway.drops[-1][1]
                return {"forwarded": False, "src_ip": src_ip, "dst_ip": None, "bridge_hint": None, "payload": None, "reason": reason}
            time.sleep(0.005)
        raise BridgeError("UDP-50255 gateway did not answer in time")

    def feed_chip(self, payload):
        info = self.chip.cmd("SOL " + payload.hex(), "SOLST")
        line = info[0]
        out = {}
        for key, value in re.findall(r"(\w+)=(\S+)", line):
            out[key] = int(value) if value.isdigit() else value
        return out

    def submit_law_task(self, task_id, effects):
        self.tx.write_reg(REG["TASK_ID"], task_id)
        self.tx.write_reg(REG["TASK_EFF"], effects)
        self.tx.write_reg(REG["TASK_SUBMIT"], 1)
        self.chip.cmd("RUN 20", "RUN")
        verdict = self.read_reg(REG["GATE"])
        self.counters["law_tasks"] += 1
        code = verdict & 0xFF
        return {
            "task_id": task_id,
            "effects": effects,
            "gate": "0x%08X" % verdict,
            "code": "0x%02X" % code,
            "name": LAW_NAMES.get(code, "code 0x%02X" % code),
            "pass": bool((verdict >> 31) & 1),
            "qcount": (verdict >> 24) & 0x0F,
        }

    def envelope_send(self, body):
        src = parse_int(body.get("src", 20), "src", 0, 255)
        dst = parse_int(body.get("dst", 250), "dst", 0, 255)
        seq = parse_int(body.get("seq"), "seq", 0, 0xFFFFFFFF) if body.get("seq") is not None else None
        effects = parse_int(body.get("effects", DECL), "effects", 0, 0xFF)
        all_stop = parse_bool(body.get("all_stop"), "all_stop", False)
        aead = parse_bool(body.get("aead"), "aead", True)
        nonce = parse_int(body.get("nonce"), "nonce", 0, 0xFFFFFFFF) if body.get("nonce") is not None else None
        with self.lock:
            self.counters["envelopes_requested"] += 1
            self.env_counter += 1
            n = self.env_counter
            if seq is None:
                seq = 1000 + n
            if nonce is None:
                nonce = 0x5000 + n
            ttl = 30
            issued = NOW_S
            result = {
                "system": SYSTEM_NAME,
                "request": {"src": src, "dst": dst, "seq": seq, "effects": effects, "all_stop": all_stop, "aead": aead},
            }
            try:
                src_ip = gw.node_to_ip(src)
            except gw.GatewayError as exc:
                src_ip = None
                result["src_ip_error"] = str(exc)
            try:
                dst_ip = gw.node_to_ip(dst)
            except gw.GatewayError as exc:
                dst_ip = None
                result["dst_ip_error"] = str(exc)
            result["src_ip"] = src_ip
            result["dst_ip"] = dst_ip
            result["src_band"] = gw.band_of(src)
            result["dst_band"] = gw.band_of(dst)
            codec_note = None
            try:
                if aead:
                    dgram = wc.encode_aead(KEY, n.to_bytes(12, "big"), src, dst, seq, nonce, ttl, issued, effects, b"", False, all_stop)
                else:
                    dgram = wc.encode_plaintext(src, dst, seq, nonce, ttl, issued, effects, b"", False, all_stop)
                encoded_by = "sol_lattice_wire_codec.py"
            except wc.SolLatticeWireError as exc:
                codec_note = str(exc)
                self.counters["codec_refused"] += 1
                if aead:
                    dgram = raw_aead(src, dst, seq, nonce, ttl, issued, effects, all_stop, n.to_bytes(12, "big"))
                else:
                    dgram = raw_plaintext(src, dst, seq, nonce, ttl, issued, effects, all_stop)
                encoded_by = "raw G255 frame (codec refused to encode: " + codec_note + ")"
            result["encoded_by"] = encoded_by
            result["codec_refusal"] = codec_note
            result["envelope_hex"] = dgram.hex()
            result["envelope_len"] = len(dgram)
            result["envelope_flags"] = "0x%02X" % dgram[5]
            result["all_stop_flag_bit2"] = bool(dgram[5] & wc.FLAG_ALL_STOP)
            result["body_len"] = 17
            before = {"ENV_ACC": self.read_reg(REG["ENV_ACC"]), "ENV_REF": self.read_reg(REG["ENV_REF"]), "ENV_LAST": self.read_reg(REG["ENV_LAST"]), "STATUS": self.read_reg(REG["STATUS"])}
            route = self.route_through_gateway(dgram, src, dst)
            result["gateway"] = {"udp_port": self.udp_port, "forwarded": route["forwarded"], "reason": route["reason"], "bridge_hint": route["bridge_hint"], "stats": dict(self.gateway.stats)}
            chip_info = None
            if route["forwarded"]:
                if route["payload"] != dgram:
                    raise BridgeError("gateway forwarded bytes differ from the encoded envelope")
                chip_info = self.feed_chip(route["payload"])
                self.counters["envelopes_fed_to_chip"] += 1
            else:
                self.counters["gateway_refused"] += 1
            after = {"ENV_ACC": self.read_reg(REG["ENV_ACC"]), "ENV_REF": self.read_reg(REG["ENV_REF"]), "ENV_LAST": self.read_reg(REG["ENV_LAST"]), "STATUS": self.read_reg(REG["STATUS"])}
            sim = self.chip.status("STATUS")
            d_acc = after["ENV_ACC"] - before["ENV_ACC"]
            d_ref = after["ENV_REF"] - before["ENV_REF"]
            code = after["ENV_LAST"] & 0xFF
            result["registers_before"] = {k: ("0x%08X" % v if k in ("ENV_LAST", "STATUS") else v) for k, v in before.items()}
            result["registers_after"] = {k: ("0x%08X" % v if k in ("ENV_LAST", "STATUS") else v) for k, v in after.items()}
            result["delta"] = {"ENV_ACC": d_acc, "ENV_REF": d_ref}
            law = None
            if (effects & 0x40) != 0:
                self.task_counter = (self.task_counter + 1) & 0xFF
                if self.task_counter == 0:
                    self.task_counter = 41
                law = self.submit_law_task(self.task_counter, effects)
            if not route["forwarded"]:
                verdict = "refused by UDP gateway: " + str(route["reason"])
                accepted = False
            elif d_acc > 0:
                verdict = VERDICT_NAMES.get(code, "accepted")
                accepted = True
            elif d_ref > 0:
                verdict = "refused by live chip: " + VERDICT_NAMES.get(code, "code 0x%02X" % code)
                accepted = False
            else:
                verdict = "not counted by live chip: " + VERDICT_NAMES.get(code, "code 0x%02X" % code)
                accepted = False
            result["hardware"] = {
                "fed_to_live_chip": bool(route["forwarded"]),
                "accepted": accepted,
                "verdict": verdict,
                "env_last_code": "0x%02X" % code,
                "env_last_src": (after["ENV_LAST"] >> 8) & 0xFF,
                "env_last_dst": (after["ENV_LAST"] >> 16) & 0xFF,
                "env_last_effects": (after["ENV_LAST"] >> 24) & 0xFF,
                "all_stop_status_bit3": bool((after["STATUS"] >> 3) & 1),
                "all_stop_o": sim.get("all_stop"),
                "chip_feed": chip_info,
                "eight_laws": law,
                "law1_code": None if law is None else law["code"],
            }
            self.log.append({"src": src, "dst": dst, "verdict": verdict, "delta": result["delta"]})
            self.broadcast({"type": "result", "result": result})
            return result

    def all_stop(self, body=None):
        body = body or {}
        src = parse_int(body.get("src", 30), "src", 1, 255)
        dst = parse_int(body.get("dst", 250), "dst", 1, 255)
        req = {"src": src, "dst": dst, "effects": DECL, "all_stop": True, "aead": True}
        if body.get("seq") is not None:
            req["seq"] = body.get("seq")
        with self.lock:
            self.counters["all_stop_requests"] += 1
        result = self.envelope_send(req)
        result["all_stop_requested"] = True
        return result

    def add_client(self, sock):
        with self.clients_lock:
            self.clients.append(sock)
            self.counters["ws_clients"] = len(self.clients)

    def drop_client(self, sock):
        with self.clients_lock:
            if sock in self.clients:
                self.clients.remove(sock)
            self.counters["ws_clients"] = len(self.clients)

    def broadcast(self, obj):
        payload = json.dumps(obj, separators=(",", ":"))
        dead = []
        with self.clients_lock:
            targets = list(self.clients)
        for sock in targets:
            try:
                ws_send(sock, payload, 1)
            except OSError:
                dead.append(sock)
        for sock in dead:
            self.drop_client(sock)

    def pump_telemetry(self):
        while not self.stop_pump.wait(1.0):
            try:
                if self.chip.alive():
                    self.broadcast(self.telemetry())
            except (BridgeError, OSError, ValueError):
                pass

    def handle_ws_message(self, text):
        self.counters["ws_messages"] += 1
        obj = guards.parse_json_bounded(text)
        if not isinstance(obj, dict):
            raise ValueError("JSON body must be an object")
        op = obj.get("op") or obj.get("type") or "send"
        if op in ("status", "telemetry"):
            return self.telemetry() if op == "telemetry" else self.snapshot()
        if op in ("all_stop", "all-stop"):
            return self.all_stop(obj)
        return self.envelope_send(obj)

    def close(self):
        self.stop_pump.set()
        try:
            self.gateway.close()
        except OSError:
            pass
        self.chip.close()


BRIDGE = None


class Handler(BaseHTTPRequestHandler):
    server_version = "SolLatticePwaWsFpgaBridge/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[pwa-ws-bridge] " + (fmt % args) + "\n")

    def cors(self):
        origin = self.headers.get("Origin")
        allowed = cors_origin(origin)
        if allowed:
            self.send_header("Access-Control-Allow-Origin", allowed)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Cache-Control", "no-store")

    def origin_ok(self):
        return origin_allowed(self.headers.get("Origin"))

    def send_json(self, code, obj):
        data = json.dumps(obj, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.cors()
        self.end_headers()
        self.wfile.write(data)

    def send_bytes(self, code, data, content_type):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.cors()
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        if not self.origin_ok():
            self.send_json(403, {"error": "origin refused"})
            return
        self.send_response(204)
        self.cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        BRIDGE.counters["http_requests"] += 1
        path = self.path.split("?", 1)[0]
        if path == "/ws":
            self.handle_websocket()
            return
        if path not in STATIC_PATHS and not self.origin_ok():
            self.send_json(403, {"error": "origin refused"})
            return
        if path in ("/", "/index.html", "/live_bridge_console.html"):
            page = find_file("live_bridge_console.html").read_bytes()
            self.send_bytes(200, page, "text/html; charset=utf-8")
        elif path == "/pwa_live_bridge_client.js":
            script = find_file("pwa_live_bridge_client.js").read_bytes()
            self.send_bytes(200, script, "application/javascript; charset=utf-8")
        elif path == "/api/status":
            try:
                self.send_json(200, BRIDGE.snapshot())
            except (BridgeError, OSError) as exc:
                self.send_json(503, {"error": guards.safe_error_message(exc)})
        elif path == "/api/telemetry":
            try:
                self.send_json(200, BRIDGE.telemetry())
            except (BridgeError, OSError) as exc:
                self.send_json(503, {"error": guards.safe_error_message(exc)})
        else:
            self.send_json(404, {"error": "unknown endpoint"})

    def read_body(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        if length > guards.MAX_JSON_BYTES:
            raise ValueError("JSON payload exceeds max size")
        raw = self.rfile.read(length)
        obj = guards.parse_json_bounded(raw)
        if not isinstance(obj, dict):
            raise ValueError("JSON body must be an object")
        return obj

    def do_POST(self):
        BRIDGE.counters["http_requests"] += 1
        path = self.path.split("?", 1)[0]
        if not self.origin_ok():
            self.send_json(403, {"error": "origin refused"})
            return
        if not BRIDGE.rate_ok(self.client_address[0]):
            self.send_json(429, {"error": "rate limit exceeded"})
            return
        try:
            body = self.read_body()
        except (ValueError, UnicodeDecodeError) as exc:
            self.send_json(400, {"error": "bad JSON body: " + guards.safe_error_message(exc)})
            return
        try:
            if path == "/api/send":
                self.send_json(200, BRIDGE.envelope_send(body))
            elif path == "/api/all-stop":
                self.send_json(200, BRIDGE.all_stop(body))
            else:
                self.send_json(404, {"error": "unknown endpoint"})
        except ValueError as exc:
            self.send_json(400, {"error": guards.safe_error_message(exc)})
        except (BridgeError, OSError) as exc:
            self.send_json(503, {"error": guards.safe_error_message(exc)})

    def handle_websocket(self):
        origin = self.headers.get("Origin")
        if not origin_allowed(origin):
            self.send_json(403, {"error": "origin refused"})
            return
        key = self.headers.get("Sec-WebSocket-Key")
        upgrade = (self.headers.get("Upgrade") or "").lower()
        if upgrade != "websocket" or not key:
            self.send_json(400, {"error": "RFC 6455 WebSocket upgrade required"})
            return
        accept = ws_accept_key(key.strip())
        self.send_response(101, "Switching Protocols")
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", accept)
        allowed = cors_origin(origin)
        if allowed:
            self.send_header("Access-Control-Allow-Origin", allowed)
        self.end_headers()
        sock = self.connection
        peer = self.client_address[0]
        BRIDGE.add_client(sock)
        try:
            ws_send(sock, json.dumps(BRIDGE.telemetry(), separators=(",", ":")), 1)
            while True:
                try:
                    opcode, data = ws_recv(sock)
                except ValueError:
                    break
                if opcode is None or opcode == 8:
                    try:
                        ws_send(sock, b"", 8)
                    except OSError:
                        pass
                    break
                if opcode == 9:
                    ws_send(sock, data or b"", 10)
                    continue
                if opcode == 10:
                    continue
                if opcode == 1:
                    if not BRIDGE.rate_ok(peer):
                        ws_send(sock, json.dumps({"type": "error", "error": "rate limit exceeded"}, separators=(",", ":")), 1)
                        try:
                            ws_send(sock, b"", 8)
                        except OSError:
                            pass
                        break
                    try:
                        reply = BRIDGE.handle_ws_message(data.decode("utf-8"))
                        ws_send(sock, json.dumps({"type": "reply", "result": reply}, separators=(",", ":")), 1)
                    except (ValueError, UnicodeDecodeError) as exc:
                        ws_send(sock, json.dumps({"type": "error", "error": guards.safe_error_message(exc)}, separators=(",", ":")), 1)
                    except (BridgeError, OSError) as exc:
                        ws_send(sock, json.dumps({"type": "error", "error": guards.safe_error_message(exc)}, separators=(",", ":")), 1)
        except OSError:
            pass
        finally:
            BRIDGE.drop_client(sock)


def main(argv=None):
    global BRIDGE
    ap = argparse.ArgumentParser(prog="pwa_ws_fpga_bridge.py")
    ap.add_argument("--http-host", default=HTTP_HOST)
    ap.add_argument("--http-port", type=int, default=HTTP_PORT)
    ap.add_argument("--udp-port", type=int, default=UDP_PORT)
    ap.add_argument("--build-dir", default=None)
    args = ap.parse_args(argv)
    print(SYSTEM_NAME + " PWA WebSocket-to-FPGA bridge starting: compiling and booting the live galactus255_board vvp chip", flush=True)
    BRIDGE = LiveBridge(udp_port=args.udp_port, build_dir=args.build_dir)
    server = ThreadingHTTPServer((args.http_host, args.http_port), Handler)
    server.daemon_threads = True
    port = server.server_address[1]

    def stop(signum, frame):
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print("READY http://" + args.http_host + ":" + str(port) + " ws=ws://" + args.http_host + ":" + str(port) + "/ws udp=127.0.0.1:" + str(BRIDGE.udp_port) + " vvp_pid=" + str(BRIDGE.chip.proc.pid), flush=True)
    print(CREDIT, flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        BRIDGE.close()
        print("STOPPED live vvp chip exited rc=" + str(BRIDGE.chip.proc.returncode), flush=True)


if __name__ == "__main__":
    main()
