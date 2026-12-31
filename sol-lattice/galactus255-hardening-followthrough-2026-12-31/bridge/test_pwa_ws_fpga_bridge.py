import ast
import base64
import json
import os
import re
import signal
import socket
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
BRIDGE_PY = HERE / "pwa_ws_fpga_bridge.py"


def free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def http(method, url, body=None, origin=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if origin is not None:
        req.add_header("Origin", origin)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers), exc.read()


def recvn(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("socket closed")
        buf.extend(chunk)
    return bytes(buf)


def ws_connect(host, port, origin="https://briand79.github.io"):
    sock = socket.create_connection((host, port), timeout=30)
    key = base64.b64encode(os.urandom(16)).decode("ascii")
    req = (
        "GET /ws HTTP/1.1\r\n"
        "Host: " + host + ":" + str(port) + "\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        "Sec-WebSocket-Key: " + key + "\r\n"
        "Sec-WebSocket-Version: 13\r\n"
        "Origin: " + origin + "\r\n"
        "\r\n"
    )
    sock.sendall(req.encode("ascii"))
    header = b""
    while b"\r\n\r\n" not in header:
        chunk = sock.recv(4096)
        if not chunk:
            raise ConnectionError("websocket handshake closed")
        header += chunk
    text = header.split(b"\r\n\r\n", 1)[0].decode("iso-8859-1")
    assert "101" in text.split("\r\n", 1)[0]
    return sock


def ws_send_text(sock, text):
    data = text.encode("utf-8")
    mask = os.urandom(4)
    header = bytearray([0x81])
    n = len(data)
    if n < 126:
        header.append(0x80 | n)
    elif n < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack(">H", n))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack(">Q", n))
    header.extend(mask)
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
    sock.sendall(bytes(header) + masked)


def ws_recv_text(sock, timeout=30):
    sock.settimeout(timeout)
    hdr = recvn(sock, 2)
    opcode = hdr[0] & 0x0F
    n = hdr[1] & 0x7F
    if n == 126:
        n = struct.unpack(">H", recvn(sock, 2))[0]
    elif n == 127:
        n = struct.unpack(">Q", recvn(sock, 8))[0]
    data = recvn(sock, n) if n else b""
    if opcode == 1:
        return data.decode("utf-8")
    if opcode == 8:
        return None
    return ws_recv_text(sock, timeout)


def ws_json(sock, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        text = ws_recv_text(sock, timeout=max(1, deadline - time.monotonic()))
        if text is None:
            raise ConnectionError("websocket closed")
        obj = json.loads(text)
        if obj.get("type") == "telemetry":
            continue
        return obj
    raise TimeoutError("no websocket reply")


@pytest.fixture(scope="module")
def bridge(tmp_path_factory):
    http_port = free_port()
    log_path = HERE / "bridge_server_test.log"
    log = open(log_path, "w")
    proc = subprocess.Popen([sys.executable, str(BRIDGE_PY), "--http-port", str(http_port), "--udp-port", "0", "--build-dir", str(tmp_path_factory.mktemp("build"))], cwd=str(HERE), stdout=log, stderr=subprocess.STDOUT, text=True)
    base = "http://127.0.0.1:" + str(http_port)
    deadline = time.monotonic() + 600
    ready = None
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            break
        text = log_path.read_text()
        m = re.search(r"READY (http://\S+) ws=(\S+) udp=127.0.0.1:(\d+) vvp_pid=(\d+)", text)
        if m:
            ready = m
            break
        time.sleep(0.5)
    log.close()
    assert ready is not None, log_path.read_text()
    info = {"proc": proc, "base": base, "udp_port": int(ready.group(3)), "vvp_pid": int(ready.group(4)), "http_port": http_port, "ws": ready.group(2)}
    yield info
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=120)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=30)


def test_omega_clean_python_files():
    hash_ch = chr(35)
    dollar_ch = chr(36)
    files = sorted(HERE.glob("*.py"))
    assert files
    for path in files:
        text = path.read_text(encoding="utf-8")
        assert text.count(hash_ch) == 0, path.name
        assert text.count(dollar_ch) == 0, path.name
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                doc = ast.get_docstring(node)
                assert doc is None, path.name


def test_live_vvp_chip_process_is_running(bridge):
    os.kill(bridge["vvp_pid"], 0)
    cmdline = Path("/proc/" + str(bridge["vvp_pid"]) + "/cmdline").read_bytes().replace(b"\x00", b" ").decode()
    assert "vvp" in cmdline and "galactus255_board_cosim.vvp" in cmdline


def test_cors_allows_github_pages_and_localhost(bridge):
    code, headers, body = http("GET", bridge["base"] + "/api/status", origin="https://briand79.github.io")
    assert code == 200
    assert headers.get("Access-Control-Allow-Origin") == "https://briand79.github.io"
    code2, headers2, _ = http("OPTIONS", bridge["base"] + "/api/send", origin="http://localhost:8755")
    assert code2 == 204
    assert headers2.get("Access-Control-Allow-Origin") == "http://localhost:8755"
    code3, _, raw = http("GET", bridge["base"] + "/api/status", origin="https://example.com")
    assert code3 == 403
    assert b"origin refused" in raw
    code4, _, raw4 = http("GET", bridge["base"] + "/api/status", origin="http://localhost:8080")
    assert code4 == 403
    assert b"origin refused" in raw4
    code5, _, raw5 = http("GET", bridge["base"] + "/api/status")
    assert code5 == 403
    assert b"origin refused" in raw5


def test_http_fallback_status_and_telemetry(bridge):
    code, headers, body = http("GET", bridge["base"] + "/api/status", origin="https://briand79.github.io")
    assert code == 200
    status = json.loads(body)
    assert status["chip_id"] == "0x47323535"
    assert status["version"] == "0x00020000"
    assert status["node"] == 250
    assert status["key_store_sealed"] is True
    code, _, body = http("GET", bridge["base"] + "/api/telemetry", origin="https://briand79.github.io")
    assert code == 200
    tel = json.loads(body)
    assert tel["chip_id"] == "0x47323535"
    assert tel["version"] == "0x00020000"
    assert tel["node"] == 250
    assert "quorum" in tel
    assert tel["quorum"]["rule"] == "7-of-11"
    assert "all_stop_o" in tel
    assert "eight_laws_verdict" in tel


def test_websocket_connect_and_live_telemetry(bridge):
    sock = ws_connect("127.0.0.1", bridge["http_port"])
    try:
        text = ws_recv_text(sock, timeout=30)
        frame = json.loads(text)
        assert frame["chip_id"] == "0x47323535"
        assert frame["version"] == "0x00020000"
        assert frame["node"] == 250
        assert frame["key_store_sealed"] is True
        assert frame["all_stop_o"] in ("0", 0, False)
        ws_send_text(sock, json.dumps({"op": "telemetry"}))
        reply = ws_json(sock, timeout=30)
        assert reply["type"] == "reply"
        tel = reply["result"]
        assert tel["chip_id"] == "0x47323535"
        assert tel["node"] == 250
    finally:
        sock.close()


def test_node20_to_250_accepted(bridge):
    sock = ws_connect("127.0.0.1", bridge["http_port"], origin="http://127.0.0.1:8755")
    try:
        ws_recv_text(sock, timeout=30)
        ws_send_text(sock, json.dumps({"op": "send", "src": 20, "dst": 250, "seq": 1, "effects": 128, "all_stop": False, "aead": True}))
        reply = ws_json(sock, timeout=60)
        d = reply["result"]
        assert d["src_ip"] == "192.168.16.20"
        assert d["dst_ip"] == "10.246.0.250"
        assert d["body_len"] == 17
        assert d["envelope_hex"].startswith("4732353501")
        assert d["gateway"]["forwarded"] is True
        assert d["hardware"]["fed_to_live_chip"] is True
        assert d["hardware"]["accepted"] is True
        assert d["hardware"]["env_last_code"] == "0x00"
        assert d["hardware"]["env_last_src"] == 20
        assert d["hardware"]["env_last_dst"] == 250
        assert d["delta"] == {"ENV_ACC": 1, "ENV_REF": 0}
    finally:
        sock.close()


def test_node255_science_to_250_accepted(bridge):
    code, _, raw = http("POST", bridge["base"] + "/api/send", {"src": 255, "dst": 250, "seq": 1, "effects": 128, "all_stop": False, "aead": True}, origin="https://briand79.github.io")
    assert code == 200
    d = json.loads(raw)
    assert d["src_ip"] == "10.246.0.255"
    assert d["src_band"] == "science"
    assert d["gateway"]["forwarded"] is True
    assert d["hardware"]["accepted"] is True
    assert d["hardware"]["env_last_code"] == "0x00"
    assert d["hardware"]["env_last_src"] == 255
    assert d["delta"] == {"ENV_ACC": 1, "ENV_REF": 0}


def test_sol0_refused(bridge):
    code, _, raw = http("POST", bridge["base"] + "/api/send", {"src": 0, "dst": 250, "seq": 9, "effects": 128, "aead": True}, origin="https://briand79.github.io")
    assert code == 200
    d = json.loads(raw)
    assert d["codec_refusal"] == "src Sol 0 is refused"
    assert d["gateway"]["forwarded"] is True
    assert d["hardware"]["fed_to_live_chip"] is True
    assert d["hardware"]["accepted"] is False
    assert d["hardware"]["env_last_code"] == "0x15"
    assert d["delta"] == {"ENV_ACC": 0, "ENV_REF": 1}


def test_law1_plant_life_bit6_refused(bridge):
    code, _, raw = http("POST", bridge["base"] + "/api/send", {"src": 20, "dst": 250, "seq": 11, "effects": 192, "aead": True}, origin="https://briand79.github.io")
    assert code == 200
    d = json.loads(raw)
    assert d["request"]["effects"] == 192
    assert d["gateway"]["forwarded"] is True
    assert d["hardware"]["accepted"] is False
    assert d["hardware"]["env_last_code"] == "0x1D"
    assert d["hardware"]["law1_code"] == "0x02"
    assert d["hardware"]["eight_laws"]["code"] == "0x02"
    assert d["delta"]["ENV_REF"] == 1


def test_all_stop_sets_all_stop_o(bridge):
    code, _, raw = http("POST", bridge["base"] + "/api/all-stop", {"src": 30, "dst": 250}, origin="https://briand79.github.io")
    assert code == 200
    d = json.loads(raw)
    assert d["envelope_flags"] == "0x05"
    assert d["all_stop_flag_bit2"] is True
    assert d["hardware"]["accepted"] is True
    assert d["hardware"]["env_last_code"] == "0x01"
    assert d["hardware"]["all_stop_o"] == "1"
    code, _, body = http("GET", bridge["base"] + "/api/telemetry", origin="https://briand79.github.io")
    tel = json.loads(body)
    assert tel["all_stop_o"] == "1"
    assert tel["status_bits"]["all_stop"] is True


def test_console_and_client_are_served(bridge):
    code, headers, body = http("GET", bridge["base"] + "/")
    text = body.decode("utf-8")
    assert code == 200
    assert "Sol Lattice AI Omega Prime" in text
    assert "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok." in text
    assert "ws://127.0.0.1:8755/ws" in text
    code, headers, body = http("GET", bridge["base"] + "/pwa_live_bridge_client.js")
    js = body.decode("utf-8")
    assert code == 200
    assert "connectSolLatticeLiveBridge" in js
    assert "ws://127.0.0.1:8755/ws" in js
