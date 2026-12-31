import socket
import struct
import threading
import time

import pytest

import sol_lattice_udp_gateway as g


def make_env(src, dst, flags=0, payload=b"", plen_override=None):
    body = struct.pack(">BBIIHI", src, dst, 7, 0xA1B2C3D4, 30, 100) + bytes([0x80]) + payload
    plen = len(body) if plen_override is None else plen_override
    return g.MAGIC + bytes([1, flags]) + struct.pack(">H", 0) + struct.pack(">I", plen) + body


def expected_ip(n):
    if 1 <= n <= 15:
        return "192.168.8." + str(n)
    if 16 <= n <= 95:
        return "192.168.16." + str(n)
    if 96 <= n <= 165:
        return "192.168.96." + str(n)
    if 166 <= n <= 215:
        return "10.168.0." + str(n)
    if 216 <= n <= 245:
        return "10.216.0." + str(n)
    return "10.246.0." + str(n)


@pytest.mark.parametrize("node", list(range(1, 256)))
def test_all_255_node_to_ip_mappings(node):
    ip = g.node_to_ip(node)
    assert ip == expected_ip(node)
    assert g.ip_to_node(ip) == node
    assert g.band_of(node) is not None


def test_band_boundaries():
    assert g.node_to_ip(1) == "192.168.8.1"
    assert g.node_to_ip(15) == "192.168.8.15"
    assert g.node_to_ip(16) == "192.168.16.16"
    assert g.node_to_ip(95) == "192.168.16.95"
    assert g.node_to_ip(96) == "192.168.96.96"
    assert g.node_to_ip(165) == "192.168.96.165"
    assert g.node_to_ip(166) == "10.168.0.166"
    assert g.node_to_ip(215) == "10.168.0.215"
    assert g.node_to_ip(216) == "10.216.0.216"
    assert g.node_to_ip(245) == "10.216.0.245"
    assert g.node_to_ip(246) == "10.246.0.246"
    assert g.node_to_ip(255) == "10.246.0.255"


@pytest.mark.parametrize("node", [0, 256, 300, -1])
def test_node_refusals(node):
    with pytest.raises(g.GatewayError):
        g.node_to_ip(node)


def test_sol0_ip_refusal():
    for ip in ["0.0.0.0", "192.168.8.0", "192.168.16.0", "10.168.0.0", "10.246.0.0"]:
        with pytest.raises(g.GatewayError):
            g.ip_to_node(ip)


@pytest.mark.parametrize("ip", [
    "192.168.8.50", "192.168.8.16", "192.168.16.15", "192.168.16.96", "192.168.96.95",
    "192.168.96.166", "10.168.0.165", "10.168.0.216", "10.216.0.215", "10.216.0.246",
    "10.246.0.245", "192.168.0.1", "192.168.0.50", "10.0.0.5", "8.8.8.8",
])
def test_wrong_band_ip_refusal(ip):
    with pytest.raises(g.GatewayError):
        g.ip_to_node(ip)


@pytest.mark.parametrize("ip", ["", "abc", "192.168.8", "192.168.8.1.1", "300.1.1.1", "::1"])
def test_malformed_ip_refusal(ip):
    with pytest.raises(g.GatewayError):
        g.ip_to_node(ip)


def test_node255_is_science():
    assert g.ip_to_node("10.246.0.255") == 255
    assert g.band_of(255) == "science"


def test_envelope_bounds_and_format():
    ok = make_env(1, 2, payload=b"abc")
    assert g.parse_envelope(ok)["src"] == 1
    with pytest.raises(g.GatewayError):
        g.parse_envelope(ok[:28])
    with pytest.raises(g.GatewayError):
        g.parse_envelope(make_env(1, 2, payload=bytes(1444)))
    assert len(make_env(1, 2, payload=bytes(1443))) == 1472
    assert g.parse_envelope(make_env(1, 2, payload=bytes(1443)))["length"] == 1472
    with pytest.raises(g.GatewayError):
        g.parse_envelope(b"XXXX" + ok[4:])
    with pytest.raises(g.GatewayError):
        g.parse_envelope(make_env(1, 2, plen_override=99))
    with pytest.raises(g.GatewayError):
        g.parse_envelope(make_env(0, 2))
    with pytest.raises(g.GatewayError):
        g.parse_envelope(make_env(1, 0))
    bad_flags = bytearray(ok)
    bad_flags[5] = 0x08
    with pytest.raises(g.GatewayError):
        g.parse_envelope(bytes(bad_flags))


def test_consistency_checks():
    env = make_env(3, 200 - 34)
    r = g.validate_inbound("192.168.8.3", "10.168.0.166", env)
    assert r["src_node"] == 3 and r["dst_node"] == 166
    with pytest.raises(g.GatewayError):
        g.validate_inbound("192.168.8.4", "10.168.0.166", env)
    with pytest.raises(g.GatewayError):
        g.validate_inbound("192.168.8.3", "10.168.0.167", env)
    with pytest.raises(g.GatewayError):
        g.validate_inbound("0.0.0.0", "10.168.0.166", env)
    with pytest.raises(g.GatewayError):
        g.validate_inbound("192.168.8.3", "0.0.0.0", env)
    with pytest.raises(g.GatewayError):
        g.validate_inbound("192.168.8.50", "10.168.0.166", env)
    aead = make_env(3, 166, flags=g.FLAG_AEAD)
    r = g.validate_inbound("192.168.8.9", "10.246.0.255", aead)
    assert r["envelope"]["aead"]


def test_node255_science_validation():
    env = make_env(1, 255)
    r = g.validate_inbound("192.168.8.1", "10.246.0.255", env)
    assert r["dst_node"] == 255 and r["envelope"]["dst"] == 255
    env2 = make_env(255, 1)
    r2 = g.validate_inbound("10.246.0.255", "192.168.8.1", env2)
    assert r2["src_node"] == 255


def test_all_stop_flag_bit2():
    env = make_env(1, 255, flags=g.FLAG_ALL_STOP)
    r = g.validate_inbound("192.168.8.1", "10.246.0.255", env)
    assert r["envelope"]["all_stop"] is True
    assert env[5] & 0x04 == 0x04
    assert g.parse_envelope(make_env(1, 255))["all_stop"] is False


class Harness:
    def __init__(self):
        self.sink = g.SinkBridge()
        self.gw = g.Gateway("127.0.0.1", 0, self.sink, True)
        self.port = self.gw.open()
        self.thread = threading.Thread(target=self.gw.serve_forever, daemon=True)
        self.thread.start()

    def send(self, data, host="127.0.0.1"):
        c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        c.sendto(data, (host, self.port))
        c.close()

    def wait_frames(self, n, timeout=3.0):
        end = time.time() + timeout
        while time.time() < end:
            with self.sink.lock:
                if len(self.sink.frames) >= n:
                    return list(self.sink.frames)
            time.sleep(0.01)
        with self.sink.lock:
            return list(self.sink.frames)

    def close(self):
        self.gw.close()
        self.thread.join(timeout=2)


def decode_bridge(frame):
    assert frame[0:4] == g.BRIDGE_MAGIC
    direction, hint, length = struct.unpack(">BBH", frame[4:8])
    payload = frame[8:]
    assert len(payload) == length
    return direction, hint, payload


def test_live_loopback_udp_forwarding():
    h = Harness()
    try:
        envs = []
        for node in range(1, 256):
            src = (node % 255) + 1
            envs.append((node, make_env(src, node, payload=bytes([node]))))
            h.send(envs[-1][1])
        frames = h.wait_frames(255)
        assert len(frames) == 255
        for (node, env), frame in zip(envs, frames):
            direction, hint, payload = decode_bridge(frame)
            assert direction == g.BRIDGE_TO_BOARD
            assert hint == node
            assert payload == env
    finally:
        h.close()


def test_live_node255_science_and_all_stop():
    h = Harness()
    try:
        e1 = make_env(1, 255, payload=b"science")
        e2 = make_env(2, 255, flags=g.FLAG_ALL_STOP, payload=b"stop")
        e3 = make_env(255, 4, payload=b"from255")
        for e in (e1, e2, e3):
            h.send(e)
        frames = h.wait_frames(3)
        assert len(frames) == 3
        d, hint, p = decode_bridge(frames[0])
        assert hint == 255 and p == e1
        d, hint, p = decode_bridge(frames[1])
        assert hint == 255 and p == e2 and (p[5] & 0x04) == 0x04
        d, hint, p = decode_bridge(frames[2])
        assert p == e3 and p[12] == 255
        assert h.gw.stats["all_stop_forwarded"] == 1
        assert h.gw.stats["node255_forwarded"] == 3
    finally:
        h.close()


def test_live_rejects_malformed_and_sol0():
    h = Harness()
    try:
        bad = [b"", b"short", b"XXXX" + make_env(1, 2)[4:], make_env(1, 2)[:20], make_env(0, 2), make_env(1, 0), make_env(1, 2, payload=bytes(1444)), make_env(1, 2, plen_override=3)]
        for b in bad:
            h.send(b)
        good = make_env(5, 6, payload=b"ok")
        h.send(good)
        frames = h.wait_frames(1)
        time.sleep(0.2)
        frames = h.wait_frames(1)
        assert len(frames) == 1
        assert decode_bridge(frames[0])[2] == good
        assert h.gw.stats["dropped"] == len(bad)
        assert h.gw.stats["sol0_dropped"] == 2
    finally:
        h.close()


def test_live_tcp_bridge_transport():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    bport = srv.getsockname()[1]
    holder = {}

    def connector():
        holder["bridge"] = g.open_bridge("tcp:127.0.0.1:" + str(bport), 4000000)

    t = threading.Thread(target=connector)
    t.start()
    conn, _ = srv.accept()
    t.join(timeout=3)
    bridge = holder["bridge"]
    gw = g.Gateway("127.0.0.1", 0, bridge, True)
    port = gw.open()
    th = threading.Thread(target=gw.serve_forever, daemon=True)
    th.start()
    try:
        env = make_env(7, 255, flags=g.FLAG_ALL_STOP, payload=b"tcp")
        c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        c.sendto(env, ("127.0.0.1", port))
        c.close()
        conn.settimeout(3)
        reader = g.BridgeReader(conn)
        direction, hint, payload = reader.read_frame()
        assert direction == g.BRIDGE_TO_BOARD and hint == 255 and payload == env
    finally:
        gw.close()
        th.join(timeout=2)
        bridge.close()
        conn.close()
        srv.close()


def test_reverse_bridge_to_udp():
    sink = g.SinkBridge()
    gw = g.Gateway("127.0.0.1", 0, sink, True)
    gw.open()
    sent = []

    class Recorder:
        def sendto(self, data, addr):
            sent.append((data, addr))

    gw.tx_sock.close()
    gw.tx_sock = Recorder()
    try:
        env = make_env(1, 255, payload=b"rev")
        assert gw.handle_bridge_frame(g.BRIDGE_FROM_BOARD, 0, env) is True
        env2 = make_env(255, 216, flags=g.FLAG_ALL_STOP)
        assert gw.handle_bridge_frame(g.BRIDGE_FROM_BOARD, 0, env2) is True
        assert sent == [(env, ("10.246.0.255", g.UDP_PORT)), (env2, ("10.216.0.216", g.UDP_PORT))]
        assert sent[1][0][5] & 0x04 == 0x04
        assert gw.handle_bridge_frame(g.BRIDGE_FROM_BOARD, 0, make_env(1, 2)[:10]) is False
        assert gw.handle_bridge_frame(g.BRIDGE_TO_BOARD, 0, env) is False
        assert len(sent) == 2
    finally:
        gw.close()


def test_cli_bridge_spec_errors():
    with pytest.raises(g.GatewayError):
        g.open_bridge("carrier-pigeon", 115200)
    assert isinstance(g.open_bridge("sink", 115200), g.SinkBridge)
