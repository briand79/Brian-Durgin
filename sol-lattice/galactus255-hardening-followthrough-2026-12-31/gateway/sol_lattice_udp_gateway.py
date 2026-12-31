import argparse
import ipaddress
import os
import socket
import struct
import sys
import threading
import time

try:
    import hardened_ws_udp_guards as guards
except ImportError:
    guards = None

UDP_PORT = 50255
MAGIC = b"G255"
VERSION = 1
FLAG_AEAD = 0x01
FLAG_HEARTBEAT = 0x02
FLAG_ALL_STOP = 0x04
FLAG_ALLOWED = FLAG_AEAD | FLAG_HEARTBEAT | FLAG_ALL_STOP
HEADER_LEN = 12
MIN_DGRAM = 29
MAX_DGRAM = 1472
BRIDGE_MAGIC = b"SLBE"
BRIDGE_TO_BOARD = 0
BRIDGE_FROM_BOARD = 1
SOL_ANCHOR = 0
BANDS = (
    ("command", 1, 15, "192.168.8"),
    ("monitoring", 16, 95, "192.168.16"),
    ("intervention", 96, 165, "192.168.96"),
    ("restoration", 166, 215, "10.168.0"),
    ("protection", 216, 245, "10.216.0"),
    ("science", 246, 255, "10.246.0"),
)


class GatewayError(ValueError):
    pass


def band_of(node):
    for name, lo, hi, prefix in BANDS:
        if lo <= node <= hi:
            return name
    return None


def node_to_ip(node):
    if isinstance(node, bool) or not isinstance(node, int):
        raise GatewayError("node must be an integer")
    if node == SOL_ANCHOR:
        raise GatewayError("Sol 0 is the non-routable trust anchor")
    for name, lo, hi, prefix in BANDS:
        if lo <= node <= hi:
            return prefix + "." + str(node)
    raise GatewayError("node must be in 1..255")


def ip_to_node(ip):
    try:
        addr = ipaddress.IPv4Address(ip)
    except (ipaddress.AddressValueError, ValueError):
        raise GatewayError("malformed IPv4 address")
    octets = addr.packed
    if octets[3] == 0:
        raise GatewayError("Sol 0 or .0 network address is not routable")
    for name, lo, hi, prefix in BANDS:
        p = [int(x) for x in prefix.split(".")]
        if octets[0] == p[0] and octets[1] == p[1] and octets[2] == p[2] and lo <= octets[3] <= hi:
            return octets[3]
    raise GatewayError("IPv4 address is outside the six Sol Lattice band subnets")


def is_loopback(ip):
    try:
        return ipaddress.IPv4Address(ip).is_loopback
    except (ipaddress.AddressValueError, ValueError):
        return False


def parse_envelope(dgram):
    if not isinstance(dgram, (bytes, bytearray)):
        raise GatewayError("envelope must be bytes")
    dgram = bytes(dgram)
    n = len(dgram)
    if n < MIN_DGRAM or n > MAX_DGRAM:
        raise GatewayError("envelope length outside 29..1472")
    if dgram[0:4] != MAGIC:
        raise GatewayError("bad magic")
    if dgram[4] != VERSION:
        raise GatewayError("unsupported version")
    flags = dgram[5]
    rsvd = struct.unpack(">H", dgram[6:8])[0]
    plen = struct.unpack(">I", dgram[8:12])[0]
    if rsvd != 0 or (flags & ~FLAG_ALLOWED) != 0:
        raise GatewayError("reserved bits set")
    aead = bool(flags & FLAG_AEAD)
    if aead:
        if plen != n - HEADER_LEN:
            raise GatewayError("payload_len mismatch")
        src = None
        dst = None
    else:
        if plen != n - HEADER_LEN:
            raise GatewayError("payload_len mismatch")
        src = dgram[12]
        dst = dgram[13]
        if src == SOL_ANCHOR or dst == SOL_ANCHOR:
            raise GatewayError("envelope names Sol 0")
    return {
        "flags": flags,
        "aead": aead,
        "heartbeat": bool(flags & FLAG_HEARTBEAT),
        "all_stop": bool(flags & FLAG_ALL_STOP),
        "src": src,
        "dst": dst,
        "length": n,
    }


def validate_inbound(src_ip, dst_ip, dgram, allow_loopback=True):
    env = parse_envelope(dgram)
    if is_loopback(src_ip) and allow_loopback:
        src_node = env["src"]
    else:
        src_node = ip_to_node(src_ip)
        if env["src"] is not None and env["src"] != src_node:
            raise GatewayError("source IP does not match envelope src node")
    if dst_ip is None or (is_loopback(dst_ip) and allow_loopback):
        dst_node = env["dst"]
    else:
        dst_node = ip_to_node(dst_ip)
        if env["dst"] is not None and env["dst"] != dst_node:
            raise GatewayError("destination IP does not match envelope dst node")
    if env["src"] == SOL_ANCHOR or env["dst"] == SOL_ANCHOR:
        raise GatewayError("envelope names Sol 0")
    return {"src_node": src_node, "dst_node": dst_node, "envelope": env}


def bridge_frame(direction, node_hint, payload):
    if node_hint is None:
        node_hint = 0
    if len(payload) > 0xFFFF:
        raise GatewayError("bridge payload too long")
    return BRIDGE_MAGIC + struct.pack(">BBH", direction, node_hint & 0xFF, len(payload)) + payload


class BridgeReader:
    def __init__(self, sock):
        self.sock = sock
        self.buf = b""

    def read_exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(4096)
            if not chunk:
                return None
            self.buf += chunk
        out = self.buf[:n]
        self.buf = self.buf[n:]
        return out

    def read_frame(self):
        hdr = self.read_exact(8)
        if hdr is None:
            return None
        if hdr[0:4] != BRIDGE_MAGIC:
            raise GatewayError("bad bridge magic")
        direction, hint, length = struct.unpack(">BBH", hdr[4:8])
        payload = self.read_exact(length)
        if payload is None:
            return None
        return direction, hint, payload


class SinkBridge:
    def __init__(self):
        self.frames = []
        self.lock = threading.Lock()

    def send(self, frame):
        with self.lock:
            self.frames.append(frame)

    def close(self):
        pass


class StreamBridge:
    def __init__(self, sock):
        self.sock = sock
        self.lock = threading.Lock()

    def send(self, frame):
        with self.lock:
            self.sock.sendall(frame)

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


class SerialBridge:
    def __init__(self, path, baud):
        import termios
        self.fd = os.open(path, os.O_RDWR | os.O_NOCTTY)
        attrs = termios.tcgetattr(self.fd)
        attrs[0] = 0
        attrs[1] = 0
        attrs[3] = 0
        speed = getattr(termios, "B" + str(baud))
        attrs[4] = speed
        attrs[5] = speed
        attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
        termios.tcsetattr(self.fd, termios.TCSANOW, attrs)
        self.lock = threading.Lock()
        self.sock = None

    def send(self, frame):
        with self.lock:
            os.write(self.fd, frame)

    def fileno(self):
        return self.fd

    def recv(self, n):
        return os.read(self.fd, n)

    def close(self):
        os.close(self.fd)


def open_bridge(spec, baud):
    if spec is None or spec == "sink":
        return SinkBridge()
    if spec.startswith("tcp-listen:"):
        port = int(spec.split(":", 1)[1])
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", port))
        srv.listen(1)
        conn, _ = srv.accept()
        srv.close()
        return StreamBridge(conn)
    if spec.startswith("tcp:"):
        host, port = spec[4:].rsplit(":", 1)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((host, int(port)))
        return StreamBridge(s)
    if spec.startswith("unix:"):
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.connect(spec[5:])
        return StreamBridge(s)
    if spec.startswith("serial:"):
        return SerialBridge(spec[7:], baud)
    raise GatewayError("unknown bridge spec")


class Gateway:
    def __init__(self, bind_host="0.0.0.0", bind_port=UDP_PORT, bridge=None, allow_loopback=True, aead_key=None, replay_protect=False, rate_limit=False):
        self.bind_host = bind_host
        self.bind_port = bind_port
        self.bridge = bridge if bridge is not None else SinkBridge()
        self.allow_loopback = allow_loopback
        self.aead_key = None if aead_key is None else bytes(aead_key)
        if self.aead_key is not None and len(self.aead_key) != 32:
            raise GatewayError("AEAD key must be 32 bytes")
        self.replay_protect = bool(replay_protect)
        self.hardened = self.aead_key is not None or self.replay_protect or bool(rate_limit)
        if self.hardened and guards is None:
            raise GatewayError("hardened_ws_udp_guards.py is required for the hardened gateway path")
        self.nonce_cache = guards.LruNonceCache() if (self.aead_key is not None or self.replay_protect) else None
        self.rate_limiter = guards.SlidingWindowRateLimiter() if rate_limit else None
        self.sock = None
        self.tx_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.running = False
        self.stats = {
            "rx_udp": 0,
            "forwarded": 0,
            "dropped": 0,
            "sol0_dropped": 0,
            "all_stop_forwarded": 0,
            "node255_forwarded": 0,
            "reverse_sent": 0,
        }
        self.drops = []
        self.lock = threading.Lock()

    def open(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.setsockopt(socket.IPPROTO_IP, socket.IP_PKTINFO, 1)
        s.bind((self.bind_host, self.bind_port))
        s.settimeout(0.2)
        self.sock = s
        self.bind_port = s.getsockname()[1]
        return self.bind_port

    def close(self):
        self.running = False
        if self.sock is not None:
            self.sock.close()
            self.sock = None

    def drop(self, reason, src_ip):
        with self.lock:
            self.stats["dropped"] += 1
            if "Sol 0" in reason:
                self.stats["sol0_dropped"] += 1
            self.drops.append((src_ip, reason))

    def validate_inbound_hardened(self, src_ip, dst_ip, dgram):
        try:
            env = guards.validate_inbound_guarded(src_ip, dst_ip, dgram, nonce_cache=self.nonce_cache, rate_limiter=self.rate_limiter, key=self.aead_key, allow_loopback=self.allow_loopback)
        except guards.GuardError as exc:
            raise GatewayError(str(exc))
        envelope = {
            "flags": env["flags"],
            "aead": env["aead"],
            "heartbeat": env["heartbeat"],
            "all_stop": env["all_stop"],
            "src": env["src"],
            "dst": env["dst"],
            "length": env.get("outer_length", env["length"]),
        }
        return {"src_node": env["src"], "dst_node": env["dst"], "envelope": envelope}

    def handle_datagram(self, data, src_ip, dst_ip):
        with self.lock:
            self.stats["rx_udp"] += 1
        try:
            if self.hardened:
                info = self.validate_inbound_hardened(src_ip, dst_ip, data)
            else:
                info = validate_inbound(src_ip, dst_ip, data, self.allow_loopback)
        except GatewayError as exc:
            self.drop(str(exc), src_ip)
            return False
        hint = info["dst_node"] if info["dst_node"] is not None else 0
        self.bridge.send(bridge_frame(BRIDGE_TO_BOARD, hint, bytes(data)))
        with self.lock:
            self.stats["forwarded"] += 1
            if info["envelope"]["all_stop"]:
                self.stats["all_stop_forwarded"] += 1
            if info["dst_node"] == 255 or info["src_node"] == 255:
                self.stats["node255_forwarded"] += 1
        return True

    def recv_once(self):
        try:
            data, anc, flags, addr = self.sock.recvmsg(65535, socket.CMSG_SPACE(12))
        except socket.timeout:
            return None
        dst_ip = None
        for level, ctype, cdata in anc:
            if level == socket.IPPROTO_IP and ctype == socket.IP_PKTINFO and len(cdata) >= 12:
                dst_ip = socket.inet_ntoa(cdata[8:12])
        return self.handle_datagram(data, addr[0], dst_ip)

    def serve_forever(self):
        self.running = True
        while self.running:
            try:
                self.recv_once()
            except OSError:
                break

    def handle_bridge_frame(self, direction, hint, payload):
        if direction != BRIDGE_FROM_BOARD:
            return False
        try:
            env = parse_envelope(payload)
        except GatewayError:
            return False
        node = hint if hint else env["dst"]
        if node is None or node == SOL_ANCHOR:
            return False
        try:
            ip = node_to_ip(node)
        except GatewayError:
            return False
        self.tx_sock.sendto(bytes(payload), (ip, UDP_PORT))
        with self.lock:
            self.stats["reverse_sent"] += 1
        return True

    def bridge_loop(self, reader_sock):
        reader = BridgeReader(reader_sock)
        while self.running:
            try:
                item = reader.read_frame()
            except (OSError, GatewayError):
                break
            if item is None:
                break
            self.handle_bridge_frame(*item)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sol_lattice_udp_gateway")
    ap.add_argument("--bind-host", default="0.0.0.0")
    ap.add_argument("--bind-port", type=int, default=UDP_PORT)
    ap.add_argument("--bridge", default="sink")
    ap.add_argument("--baud", type=int, default=4000000)
    ap.add_argument("--no-loopback", action="store_true")
    ap.add_argument("--aead-key-hex", default=None)
    ap.add_argument("--replay-protect", action="store_true")
    ap.add_argument("--rate-limit", action="store_true")
    args = ap.parse_args(argv)
    bridge = open_bridge(args.bridge, args.baud)
    aead_key = None
    if args.aead_key_hex is not None:
        try:
            aead_key = bytes.fromhex(args.aead_key_hex)
        except ValueError:
            sys.stdout.write("sol_lattice_udp_gateway --aead-key-hex must be hex\n")
            return 2
        if len(aead_key) != 32:
            sys.stdout.write("sol_lattice_udp_gateway --aead-key-hex must name 32 bytes\n")
            return 2
    gw = Gateway(args.bind_host, args.bind_port, bridge, not args.no_loopback, aead_key=aead_key, replay_protect=args.replay_protect, rate_limit=args.rate_limit)
    port = gw.open()
    sys.stdout.write("sol_lattice_udp_gateway listening on " + args.bind_host + ":" + str(port) + " bridge " + args.bridge + "\n")
    sys.stdout.flush()
    try:
        if isinstance(bridge, StreamBridge):
            t = threading.Thread(target=gw.bridge_loop, args=(bridge.sock,), daemon=True)
            t.start()
        gw.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        gw.close()
        bridge.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
