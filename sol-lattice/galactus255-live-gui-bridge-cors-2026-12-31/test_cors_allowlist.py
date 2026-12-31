import importlib.util
import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRIDGE_PY = HERE / "sol_lattice_live_gui_bridge.py"


class StubBridge:
    def __init__(self):
        self.counters = {"http_requests": 0}

    def snapshot(self):
        return {"ok": True, "stub": True}


def load_bridge_module():
    spec = importlib.util.spec_from_file_location("live_gui_bridge_cors", BRIDGE_PY)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["live_gui_bridge_cors"] = mod
    spec.loader.exec_module(mod)
    return mod


def http(method, url, origin=None):
    req = urllib.request.Request(url, method=method)
    if origin is not None:
        req.add_header("Origin", origin)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers), exc.read()


def serve(mod):
    mod.BRIDGE = StubBridge()
    server = ThreadingHTTPServer(("127.0.0.1", 0), mod.Handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:" + str(server.server_address[1])
    return server, base


def test_github_pages_origin_is_echoed_not_star():
    mod = load_bridge_module()
    server, base = serve(mod)
    try:
        code, headers, body = http("GET", base + "/api/status", origin="https://briand79.github.io")
        assert code == 200
        assert headers.get("Access-Control-Allow-Origin") == "https://briand79.github.io"
        assert headers.get("Access-Control-Allow-Origin") != "*"
        assert headers.get("Vary") == "Origin"
        code2, headers2, _ = http("OPTIONS", base + "/api/envelope/send", origin="https://briand79.github.io")
        assert code2 == 204
        assert headers2.get("Access-Control-Allow-Origin") == "https://briand79.github.io"
        assert "POST" in headers2.get("Access-Control-Allow-Methods", "")
        assert headers2.get("Access-Control-Allow-Private-Network") == "true"
    finally:
        server.shutdown()
        server.server_close()


def test_unlisted_origin_gets_no_allow_origin():
    mod = load_bridge_module()
    server, base = serve(mod)
    try:
        code, headers, body = http("GET", base + "/api/status", origin="https://evil.example.com")
        assert code == 200
        assert headers.get("Access-Control-Allow-Origin") is None
        code2, headers2, _ = http("OPTIONS", base + "/api/envelope/send", origin="https://evil.example.com")
        assert code2 == 204
        assert headers2.get("Access-Control-Allow-Origin") is None
    finally:
        server.shutdown()
        server.server_close()


def test_missing_origin_gets_no_allow_origin():
    mod = load_bridge_module()
    server, base = serve(mod)
    try:
        code, headers, body = http("GET", base + "/api/status")
        assert code == 200
        assert headers.get("Access-Control-Allow-Origin") is None
        assert json.loads(body).get("ok") is True
    finally:
        server.shutdown()
        server.server_close()


def test_loopback_origins_are_echoed():
    mod = load_bridge_module()
    server, base = serve(mod)
    try:
        port = server.server_address[1]
        for origin in ("http://127.0.0.1:" + str(port), "http://localhost:" + str(port)):
            code, headers, body = http("GET", base + "/api/status", origin=origin)
            assert code == 200
            assert headers.get("Access-Control-Allow-Origin") == origin
        code, headers, body = http("GET", base + "/api/status", origin="http://127.0.0.1:9")
        assert code == 200
        assert headers.get("Access-Control-Allow-Origin") is None
    finally:
        server.shutdown()
        server.server_close()
