import argparse
import hashlib
import json
import os
import re
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (HERE, HERE / "src"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import sol_lattice_host_driver as slhd
import sol_lattice_udp_gateway as gw
import sol_lattice_wire_codec as wc
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

SYSTEM_NAME = "Sol Lattice AI Omega Prime"
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
EDA = Path(os.environ.get("GALACTUS_EDA_BIN", "/home/box/eda_tools/oss-cad-suite/bin"))
HTTP_HOST = "127.0.0.1"
HTTP_PORT = 8755
UDP_PORT = 50255
KEY = hashlib.sha256(b"G255-TEST-aead-key").digest()
NOW_S = 100000
DECL = 0x80
REG = {
    "ID": 0x00,
    "VERSION": 0x01,
    "NODE": 0x02,
    "STATUS": 0x03,
    "OPER": 0x05,
    "TIMEBASE_LO": 0x06,
    "TIMEBASE_HI": 0x07,
    "GATE": 0x0F,
    "RT_STATUS": 0x28,
    "ENV_LAST": 0x50,
    "ENV_ACC": 0x51,
    "ENV_REF": 0x52,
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


class BridgeError(RuntimeError):
    pass


def find_dir(name):
    for base in (HERE, HERE.parent):
        cand = base / name
        if cand.is_dir():
            return cand
    raise BridgeError(name + " directory not found next to the bridge")


def find_file(name):
    for base in (HERE, HERE / "src", HERE.parent, HERE.parent / "src"):
        cand = base / name
        if cand.is_file():
            return cand
    raise BridgeError(name + " not found next to the bridge")


def load_hex(path):
    return bytes(int(x, 16) for x in Path(path).read_text().split())


class LiveChip:
    def __init__(self, build_dir):
        self.build_dir = Path(build_dir)
        self.build_dir.mkdir(parents=True, exist_ok=True)
        rtl = find_dir("rtl")
        tb = find_file("tb_galactus255_cosim_bridge.v")
        self.vvp_path = self.build_dir / "galactus255_board_cosim.vvp"
        cmd = [str(EDA / "iverilog"), "-g2005", "-I", str(rtl), "-o", str(self.vvp_path), str(tb)]
        cmd += sorted(str(p) for p in rtl.glob("*.v"))
        t0 = time.monotonic()
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        self.compile_s = round(time.monotonic() - t0, 3)
        self.proc = subprocess.Popen([str(EDA / "vvp"), "-n", str(self.vvp_path)], cwd=str(self.build_dir), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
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
        self.counters = {
            "http_requests": 0,
            "status_reads": 0,
            "reg_reads": 0,
            "reg_writes": 0,
            "envelopes_requested": 0,
            "envelopes_fed_to_chip": 0,
            "gateway_refused": 0,
            "codec_refused": 0,
        }
        self.env_counter = 0
        self.log = []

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

    def read_reg(self, addr):
        return self.tx.read_reg(addr)

    def snapshot(self):
        with self.lock:
            regs = {}
            for name, addr in REG.items():
                regs[name] = self.read_reg(addr)
            tb = (regs["TIMEBASE_HI"] << 32) | regs["TIMEBASE_LO"]
            sim = self.chip.status("STATUS")
            self.counters["status_reads"] += 1
            return {
                "system": SYSTEM_NAME,
                "credit": CREDIT,
                "live_chip": {
                    "simulator": "Icarus Verilog vvp",
                    "top": "galactus255_board",
                    "testbench": "tb_galactus255_cosim_bridge.v",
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
                    "ENV_LAST": "0x%08X" % regs["ENV_LAST"],
                    "GATE": "0x%08X" % regs["GATE"],
                    "RT_STATUS": "0x%08X" % regs["RT_STATUS"],
                    "TIMEBASE": tb,
                    "TIMEBASE_LO": "0x%08X" % regs["TIMEBASE_LO"],
                    "TIMEBASE_HI": "0x%08X" % regs["TIMEBASE_HI"],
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
                    "sol_bytes": sim.get("sol_bytes"),
                    "cycle": sim.get("cycle"),
                },
                "bridge_counters": dict(self.counters, chip_uart_reads=self.tx.reads, chip_uart_writes=self.tx.writes, chip_commands=self.chip.commands),
                "udp_gateway": {"host": "127.0.0.1", "port": self.udp_port, "stats": dict(self.gateway.stats)},
                "uptime_s": round(time.time() - self.started, 3),
            }

    def reg_read(self, body):
        addr = parse_int(body.get("addr"), "addr", 0, 0xFF)
        with self.lock:
            value = self.read_reg(addr)
            self.counters["reg_reads"] += 1
        return {"addr": addr, "addr_hex": "0x%02X" % addr, "value": value, "value_hex": "0x%08X" % value, "source": "live vvp galactus255_board UART read"}

    def reg_write(self, body):
        addr = parse_int(body.get("addr"), "addr", 0, 0xFF)
        value = parse_int(body.get("value"), "value", 0, 0xFFFFFFFF)
        with self.lock:
            before = self.read_reg(addr)
            self.tx.write_reg(addr, value)
            after = self.read_reg(addr)
            status = self.read_reg(REG["STATUS"])
            self.counters["reg_writes"] += 1
        return {"addr": addr, "addr_hex": "0x%02X" % addr, "written": value, "written_hex": "0x%08X" % value, "ack": "0x%02X" % self.tx.acks[-1], "readback_before": before, "readback_before_hex": "0x%08X" % before, "readback_after": after, "readback_after_hex": "0x%08X" % after, "status_after": "0x%08X" % status, "source": "live vvp galactus255_board UART write"}

    def route_through_gateway(self, dgram, src, dst):
        self.capture.take()
        drops_before = len(self.gateway.drops)
        fwd_before = self.gateway.stats["forwarded"]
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
            }
            self.log.append({"src": src, "dst": dst, "verdict": verdict, "delta": result["delta"]})
            return result

    def close(self):
        try:
            self.gateway.close()
        except OSError:
            pass
        self.chip.close()


ALLOWED_ORIGINS = ("https://briand79.github.io",)


BRIDGE = None


class Handler(BaseHTTPRequestHandler):
    server_version = "SolLatticeLiveBridge/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[bridge] " + (fmt % args) + "\n")

    def allowed_origin(self):
        origin = self.headers.get("Origin")
        if origin is None:
            return None
        if origin in ALLOWED_ORIGINS:
            return origin
        port = self.server.server_address[1]
        for host in ("127.0.0.1", "localhost"):
            if origin == "http://" + host + ":" + str(port):
                return origin
        return None

    def cors(self):
        origin = self.allowed_origin()
        if origin is not None:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Cache-Control", "no-store")

    def send_json(self, code, obj):
        data = json.dumps(obj, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.cors()
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        BRIDGE.counters["http_requests"] += 1
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html", "/gui_live_bridge_console.html"):
            page = find_file("gui_live_bridge_console.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.cors()
            self.end_headers()
            self.wfile.write(page)
        elif path == "/api/status":
            try:
                self.send_json(200, BRIDGE.snapshot())
            except (BridgeError, OSError) as exc:
                self.send_json(503, {"error": str(exc)})
        else:
            self.send_json(404, {"error": "unknown endpoint"})

    def read_body(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        obj = json.loads(raw.decode("utf-8"))
        if not isinstance(obj, dict):
            raise ValueError("JSON body must be an object")
        return obj

    def do_POST(self):
        BRIDGE.counters["http_requests"] += 1
        path = self.path.split("?", 1)[0]
        try:
            body = self.read_body()
        except (ValueError, UnicodeDecodeError) as exc:
            self.send_json(400, {"error": "bad JSON body: " + str(exc)})
            return
        try:
            if path == "/api/reg/read":
                self.send_json(200, BRIDGE.reg_read(body))
            elif path == "/api/reg/write":
                self.send_json(200, BRIDGE.reg_write(body))
            elif path == "/api/envelope/send":
                self.send_json(200, BRIDGE.envelope_send(body))
            else:
                self.send_json(404, {"error": "unknown endpoint"})
        except ValueError as exc:
            self.send_json(400, {"error": str(exc)})
        except (BridgeError, OSError) as exc:
            self.send_json(503, {"error": str(exc)})


def main(argv=None):
    global BRIDGE
    ap = argparse.ArgumentParser(prog="sol_lattice_live_gui_bridge.py")
    ap.add_argument("--http-host", default=HTTP_HOST)
    ap.add_argument("--http-port", type=int, default=HTTP_PORT)
    ap.add_argument("--udp-port", type=int, default=UDP_PORT)
    ap.add_argument("--build-dir", default=None)
    args = ap.parse_args(argv)
    print(SYSTEM_NAME + " live GUI-to-FPGA bridge starting: compiling and booting the live galactus255_board vvp chip", flush=True)
    BRIDGE = LiveBridge(udp_port=args.udp_port, build_dir=args.build_dir)
    server = ThreadingHTTPServer((args.http_host, args.http_port), Handler)
    server.daemon_threads = True
    port = server.server_address[1]

    def stop(signum, frame):
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print("READY http://" + args.http_host + ":" + str(port) + " udp=127.0.0.1:" + str(BRIDGE.udp_port) + " vvp_pid=" + str(BRIDGE.chip.proc.pid), flush=True)
    print(CREDIT, flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        BRIDGE.close()
        print("STOPPED live vvp chip exited rc=" + str(BRIDGE.chip.proc.returncode), flush=True)


if __name__ == "__main__":
    main()
